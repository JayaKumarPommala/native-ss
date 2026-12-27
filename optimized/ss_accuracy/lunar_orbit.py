"""SS lunar orbit trace and tithi crossings. No external ephemeris or fitted terms."""
import argparse
import json
from fractions import Fraction as Q
from functools import lru_cache
from pathlib import Path

from . import epoch_rules as ep, exact, planet_rules as rules, ss_only as ss

PROFILE = "SS_LUNAR_ORBIT_V1"
LUNAR_LIMIT = Q(21600,80)  # I.68
TITHI = Q(720,60)         # II.64, 66
ANGULAR_TOLERANCE = Q(1,10**10)  # degrees, numerical stopping criterion


def rate(key):
    return exact.mean_motion(key)["daily_motion_degrees"]


def periods():
    moon = rate("MOON")
    return {"anomalistic":360/(moon-rate("MOON_APOGEE")),
            "draconic":360/(moon-rate("MOON_NODE")),
            "synodic":360/(moon-rate("SUN"))}


@lru_cache(maxsize=2)
def limits(w):
    """Conservative phase-independent bounds on the literal longitude and bhukti."""
    table = exact.TABLES[ss.wkey(w)]
    slope = Q(max(y-x for x,y in zip(table,table[1:])),225)
    moon,sun = rate("MOON"),rate("SUN")
    m = Q(max(rules.MP["MOON"]),360)
    s = Q(max(rules.MP["SUN"]),360)
    amp = 60*slope*((moon-rate("MOON_APOGEE"))*m+sun*s)
    mean = 60*(moon-sun)
    return (ss.arc(ss.R*m,w),mean-amp,mean+amp)


@lru_cache(maxsize=2)
def advance_limits(w):
    """One-day motion bound for the actual piecewise interpolated longitude."""
    table = exact.TABLES[ss.wkey(w)]
    largest = max(b-a for a,b in zip(table,table[1:]))
    amplitude = Q(0)
    for body,apex in (("MOON","MOON_APOGEE"),("SUN","SUN_APSIS")):
        even,odd = rules.MP[body]
        if not even >= odd >= even/2:
            raise ArithmeticError("unexpected manda contraction")
        peak = ss.R*even/360
        smallest = min(b-a for a,b in zip(table,table[1:]) if a < peak)
        amplitude += 60*abs(rate(body)-rate(apex))*Q(largest,smallest)*even/360
    mean = 60*(rate("MOON")-rate("SUN"))
    return mean-amplitude,mean+amplitude


def chord_control(t):
    """Isolate interpolation by replaying II.38–39 and II.57 via half-chords."""
    from decimal import Decimal, localcontext
    from .solar_clock import _bisect, _decimal

    def sine(angle):
        x = ss.wrap(angle)
        return _bisect(angle=_decimal(min(abs(x),180-abs(x))))[2] * (-1 if x<0 else 1)

    with localcontext() as ctx:
        ctx.prec = 50
        day = ep.KALI_DAYS + ss.q(t)
        lon = []
        for body,apex in (("SUN","SUN_APSIS"),("MOON","MOON_APOGEE")):
            mean = ep.phase_from_creation(body,day)
            j = sine(ep.phase_from_creation(apex,day)-mean)
            even,odd = map(_decimal,rules.MP[body])
            x = j*(even+(odd-even)*abs(j))/360
            arc = _bisect(ratio=abs(x)/(Decimal(1)-x*x).sqrt())[0].copy_sign(x)
            lon.append((mean+Q(arc))%360)
        node = ep.phase_from_creation("MOON_NODE",day)
        return (lon[1]-lon[0])%360, LUNAR_LIMIT*Q(sine(lon[1]-node))


def _positions(t,w):
    """Fast replay of the two single manda stages for repeated time evaluations."""
    elapsed = ep.KALI_DAYS + ss.q(t)
    key = ss.wkey(w)
    longitudes = []
    for body,apsis in (("SUN","SUN_APSIS"),("MOON","MOON_APOGEE")):
        mean = ep.phase_from_creation(body,elapsed)
        apex = ep.phase_from_creation(apsis,elapsed)
        eq = rules.correction(body,"MANDA",mean,apex,key)["equation_deg"]
        longitudes.append((mean+eq)%360)
    return longitudes


def elongation(t,w):
    sun,moon = _positions(t,w)
    return (moon-sun)%360


def trace(day,w):
    t = ss.q(day)
    a,m = (ss.planet_state(t,b,w,motion_radius="TRIJYA") for b in ("SUN","MOON"))
    stage = m["stages"]["single_manda"]
    mean,apex,node = (m["mean_state"][k] for k in ("mean_longitude_deg","apsis_deg","node_deg"))
    sun,moon = a["true_longitude_deg"],m["true_longitude_deg"]
    sun_rate,moon_rate = a["traditional_motion_arcmin_day"],m["traditional_motion_arcmin_day"]
    relative = moon_rate-sun_rate
    phase = (moon-sun)%360
    F = (moon-node)%360
    step = exact.sine_sample(stage["argument_deg"],ss.wkey(w))["segment_index"]
    table = exact.TABLES[ss.wkey(w)]
    diff = table[step+1]-table[step]
    anomalistic = 60*(rate("MOON")-rate("MOON_APOGEE"))
    correction = anomalistic*diff/225*stage["epicycle_deg"]/360
    if not 90 <= stage["argument_deg"] < 270:
        correction = -correction
    max_eq,lo,hi = limits(w)
    if (stage["argument_deg"] != (apex-mean)%360 or m["corrected_node_deg"] != node
            or m["latitude_arcmin"] != LUNAR_LIMIT*ss.jy(F,w)/ss.R
            or moon_rate != 60*rate("MOON")+correction or not lo <= relative <= hi
            or abs(stage["equation_deg"]) > max_eq):
        raise ArithmeticError("lunar identity failed")
    return dict(sun_deg=sun,moon_deg=moon,mean_moon_deg=mean,mandocca_deg=apex,
                pata_deg=node,manda_anomaly_deg=stage["argument_deg"],
                manda_equation_deg=stage["equation_deg"],epicycle_deg=stage["epicycle_deg"],
                mandocca_from_sun_deg=(apex-sun)%360,pata_from_sun_deg=(node-sun)%360,
                latitude_argument_deg=F,viksepa_arcmin=m["latitude_arcmin"],
                sun_rate_arcmin_day=sun_rate,moon_rate_arcmin_day=moon_rate,
                anomalistic_rate_arcmin_day=anomalistic,jya_difference=diff,
                motion_correction_arcmin_day=correction,elongation_deg=phase,
                relative_bhukti_arcmin_day=relative,
                following_day_advance_arcmin=60*ss.wrap(elongation(t+1,w)-phase))


def next_tithi(day,w,*,state=None):
    """II.66 estimate, then re-evaluate the same boundary with advancing phases."""
    t = ss.q(day)
    r = trace(t,w) if state is None else state
    phase = r["elongation_deg"]
    target = (phase//TITHI+1)*TITHI
    guess = 60*(target-phase)/r["relative_bhukti_arcmin_day"]
    x = guess
    first = ss.wrap(elongation(t+x,w)-target)
    # Repeating the correction is our numerical extension. Retain the linear answer.
    for i in range(1,17):
        err = ss.wrap(elongation(t+x,w)-target)
        if abs(err) <= ANGULAR_TOLERANCE:
            break
        x = (x-60*err/r["relative_bhukti_arcmin_day"]).limit_denominator(10**12)
    else:
        raise ArithmeticError("tithi crossing did not converge")
    if not 0 < x < 2:
        raise ArithmeticError("wrong tithi branch")
    sun,moon = _positions(t+x,w)
    node = ep.phase_from_creation("MOON_NODE",ep.KALI_DAYS+t+x)
    beta = rules.latitude_from_stage("MOON",moon,node,ss.wkey(w))["latitude_arcmin"]
    return dict(tithi_ending=int(target/TITHI),target_deg=target%360,linear_days=guess,
                refined_days=x,linear_error_arcsec=first*3600,closure_arcsec=err*3600,
                evaluations=i,moon_deg=moon,sun_deg=sun,pata_deg=node,viksepa_arcmin=beta)


def run(req):
    if (not isinstance(req,dict) or set(req)!={"mode","profile","kali_day","witness"}
            or req["mode"]!="ss_lunar_orbit" or req["profile"]!=PROFILE
            or not isinstance(req["witness"],str)):
        raise ValueError("expected a named SS lunar witness and exact Kali day")
    w,t = req["witness"],ss.q(req["kali_day"])
    r = trace(t,w)
    bound,lo,hi = limits(w)
    d,beta = chord_control(t)
    def numbers(row):
        return {k:float(v) if isinstance(v,Q) else v for k,v in row.items()}
    return {"status":"COMPUTED","profile":PROFILE,"witness":w,"kali_day":str(t),
            "frame":"Native geocentric longitudes, elapsed Kali civil days",
            "mean_periods_days":numbers(periods()),"state":numbers(r),
            "next_tithi":numbers(next_tithi(t,w,state=r)),
            "chord_control":numbers(dict(elongation_deg=d,viksepa_arcmin=beta)),
            "limits":{"absolute_latitude_arcmin":float(LUNAR_LIMIT),
                      "one_day_advance_arcmin":list(map(float,advance_limits(w))),
                      "absolute_manda_equation_deg_upper":float(bound),
                      "relative_bhukti_arcmin_day":[float(lo),float(hi)]},
            "scope":"Native orbital phase closure only. No measured positions or external rate corrections."}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input",type=Path)
    args = parser.parse_args()
    try:
        print(json.dumps(run(json.loads(args.input.read_text(),parse_float=str)),indent=2,allow_nan=False))
    except (ValueError, TypeError) as exc:
        parser.error(str(exc))
