"""SS solstice clock. Keep II.59–63 and the geometric deduction side by side."""
import argparse
import json
from decimal import Decimal, localcontext
from fractions import Fraction as Q
from functools import lru_cache
from pathlib import Path

from . import epoch_rules, exact, instruments, obliquity_inverse, ss_only as ss

PROFILE = "SS_SOLAR_CLOCK_V1"
# The final interval is 90 / 2**56 degrees. These are numerical working
# precisions only, independent of observational precision and of the jyā table.
BITS = 56


def _decimal(x):
    return Decimal(x.numerator) / Decimal(x.denominator)


def _bisect(*, angle=None, ratio=None):
    """Unit-radius quadrant. Bisect the chord and project its midpoint to the circle."""
    if (angle is None) == (ratio is None):
        raise ValueError("supply one nonnegative arc or tangent")
    if (angle is not None and not 0 <= angle <= 90) or (ratio is not None and ratio < 0):
        raise ValueError("outside first quadrant")
    a, b = Decimal(0), Decimal(90)
    x, y, u, v = Decimal(1), Decimal(0), Decimal(0), Decimal(1)
    if angle == 0 or ratio == 0:
        return a, x, y
    if angle == 90:
        return b, u, v
    for _ in range(BITS):
        mid = (a+b)/2
        h, k = x+u, y+v
        length = (h*h+k*k).sqrt()
        h, k = h/length, k/length
        delta = angle-mid if angle is not None else ratio*h-k
        if delta == 0:
            break
        if delta > 0:
            a, x, y = mid, h, k
        else:
            b, u, v = mid, h, k
    return mid, h, k


@lru_cache(maxsize=128)
def geometric_shadow(latitude):
    """Signed noon shadow in aṅgulas on the III.16–17 staff."""
    latitude = ss.q(latitude)
    if abs(latitude) >= 90 or (latitude and abs(latitude) < Q(90,2**BITS)):
        raise ValueError("latitude outside the finite shadow or bisection domain")
    with localcontext() as ctx:
        ctx.prec = 50
        _, x, y = _bisect(angle=_decimal(abs(latitude)))
        return Q(_decimal(instruments.STAFF)*y/x) * (-1 if latitude < 0 else 1)


def geometric_declination(asymmetry, shadow):
    """Invert the horizon triangle, with one relative turn per measured cycle."""
    a, s = ss.q(asymmetry), ss.q(shadow)
    if abs(a) >= 1 or s == 0:
        raise ValueError("ordinary horizon and nonzero equinox shadow required")
    with localcontext() as ctx:
        ctx.prec = 50
        _, _, j = _bisect(angle=_decimal(90*abs(a)))
        arc, _, _ = _bisect(ratio=j*_decimal(instruments.STAFF/abs(s)))
        return Q(arc) * (-1 if a*s < 0 else 1)


def relative_orbit(kali_day, witness, bodies=epoch_rules.BODIES):
    """Geocentric elongation and relative motion, before any common frame rotation."""
    day = ss.q(kali_day)
    rows = {}
    for body in bodies:
        state = ss.planet_state(day, body, witness, motion_radius="TRIJYA")
        stages = state["stages"]
        manda = stages.get("single_manda") or stages["third_manda"]
        rows[body] = dict(longitude_deg=state["true_longitude_deg"],
                          latitude_arcmin=state["latitude_arcmin"],
                          manda_anomaly_deg=manda["argument_deg"],
                          sighra_anomaly_deg=stages.get("fourth_sighra",{}).get("argument_deg"),
                          rate_arcmin_day=state["traditional_motion_arcmin_day"])
    sun = rows["SUN"]
    for row in rows.values():
        row["elongation_from_sun_deg"] = (row["longitude_deg"]-sun["longitude_deg"]) % 360
        row["relative_rate_arcmin_day"] = row["rate_arcmin_day"]-sun["rate_arcmin_day"]
    # Both signs bordering each solstice have this same Laṅkā rising time.
    rise, = {ss.LANKA[i] for i in (2, 3, 8, 9)}
    period = exact.planet_day(sun["rate_arcmin_day"], rise)["planet_day_prana"]
    return rows, period


def table_arc(asymmetry, shadow, w, period=None):
    """Literal cara arc for a known period, or a fractional turn on the same table."""
    angle = 90*asymmetry if period is None else period*asymmetry/240
    if abs(angle) >= 90 or not shadow:
        raise ValueError("no ordinary table solution")
    ratio = ss.jy(angle,w)*instruments.STAFF/(ss.R*shadow)
    return obliquity_inverse.ratio_arc(ratio,w)


def reduce_pair(day, night, shadow, error=0, shadow_error=0):
    """Counts share a rate. Errors are absolute bounds per count and per shadow."""
    d,n,s,b,h = map(ss.q,(day,night,shadow,error,shadow_error))
    if min(b,h) < 0 or min(d,n) <= b:
        raise ValueError("positive day and night intervals required")
    a = (d-n)/(d+n)
    if abs(s) <= h:
        conflict = s == h == 0 and abs(d-n) > 2*b
        return {"status":"EQUATOR_CONFLICT" if conflict else "NO_LATITUDE_LEVERAGE",
                "declination_deg":None,"bounds_deg":None}
    value = geometric_declination(a,s)
    bounds = [geometric_declination(x,y) for x in {a-2*b/(d+n), a+2*b/(d+n)}
              for y in {s-h,s+h}]
    return {"status":"INFERRED","declination_deg":float(value),
            "bounds_deg":[float(min(bounds)),float(max(bounds))]}


def moving_declination(day, night, shadow, turn_after_rise_days, rise_span_days, rate_arcmin_day):
    """Conditional II.28 and II.60–63 inversion. Additional timing is mandatory.

    Freeze the SS longitude rate over one observed sunrise-to-sunrise span.
    Solve for the signed peak declination. The caller supplies the turn time. No external tilt or rate is used.
    """
    d,n,s,t,span,rate = map(ss.q,(day,night,shadow,turn_after_rise_days,
                                   rise_span_days,rate_arcmin_day))
    if min(d,n,span,rate) <= 0 or not s:
        raise ValueError("positive durations and solar rate, nonzero shadow required")
    times = (-t, span*d/(d+n)-t, span-t)
    if abs(t) > span or max(abs(x)*rate/60 for x in times) >= 90:
        raise ValueError("turning point must be within one span of the first sunrise")
    with localcontext() as ctx:
        ctx.prec = 50
        q = _decimal(s/instruments.STAFF)
        a = _decimal((d-n)/(d+n))
        # II.28 relative to the observed turning point. The maximum is unknown.
        factors = [_bisect(angle=_decimal(abs(x)*rate/60))[1] for x in times]
        target = 90*a
        for _ in range(12):
            if abs(target) >= 90:
                raise ValueError("polar limit")
            j = _bisect(angle=abs(target))[2].copy_sign(target)
            tangent = j/q
            peak = tangent/(1+tangent*tangent).sqrt()
            offsets = []
            for factor in factors:
                y = peak*factor
                sine = q*y/(1-y*y).sqrt()
                if abs(sine) >= 1:
                    raise ValueError("horizon crossing unavailable")
                arc = _bisect(ratio=abs(sine)/(1-sine*sine).sqrt())[0]
                offsets.append(arc.copy_sign(sine))
            rise,setting,following = offsets
            # The two phase lengths are 180 + rise + setting and
            # 180 - setting - following. Update the trial peak cara.
            residual = a*(360+rise-following)-(rise+2*setting+following)
            if abs(residual) < Decimal("1e-12"):
                return Q(_bisect(ratio=abs(tangent))[0].copy_sign(tangent))
            target += residual/4
    raise ArithmeticError("moving solar inverse did not converge")


def run(req):
    required = {"mode","profile","witness","kali_day","day_cycles","night_cycles",
                "cycle_error","shadow_error_angula"}
    if isinstance(req,dict) and "turn_after_rise_days" in req:
        required.update(("turn_after_rise_days","rise_span_days"))
    if (not isinstance(req,dict) or req.get("mode")!="ss_solar_clock" or
            req.get("profile")!=PROFILE or set(req)-required not in
            ({"latitude_deg"},{"equinox_shadow_angula"}) or not required <= set(req)):
        raise ValueError("supply one latitude or measured equinox shadow and all clock fields")
    w = req["witness"]
    if not isinstance(w,str):
        raise ValueError("named witness required")
    ss.wkey(w)
    d,n,b,h = (ss.q(req[k]) for k in ("day_cycles","night_cycles","cycle_error","shadow_error_angula"))
    measured = "equinox_shadow_angula" in req
    if measured:
        shadow = tab = ss.q(req["equinox_shadow_angula"])
    else:
        lat = ss.q(req["latitude_deg"])
        shadow = geometric_shadow(lat)
        tab = instruments.shadow_for_angle(lat,w)
    geom = reduce_pair(d,n,shadow,b,h)
    rows,period = relative_orbit(req["kali_day"],w)
    moving = None
    if "turn_after_rise_days" in req:
        if geom["status"] != "INFERRED":
            raise ValueError("moving solution needs a usable equinox shadow")
        moving = float(moving_declination(d,n,shadow,req["turn_after_rise_days"],
                                         req["rise_span_days"],rows["SUN"]["rate_arcmin_day"]))
    literal = None
    if abs(tab) > h and abs((d-n)/(d+n))*period < 21600:
        literal = float(table_arc((d-n)/(d+n),tab,w,period))
    return {"status":geom["status"],"profile":PROFILE,"witness":w,"kali_day":str(ss.q(req["kali_day"])),
            "frame":"Earth centre, native longitudes, TRIJYA motion branch",
            "bodies":{k:{key:float(v) if v is not None else None for key,v in row.items()}
                      for k,row in rows.items()},
            "solar_period_at_solstice_prana":float(period),
            "shadow_source":"supplied" if measured else "latitude",
            "table_shadow_angula":float(tab),"geometric_shadow_angula":float(shadow),
            "literal_central_declination_deg":literal,"relative_turn":geom,
            "moving_central_declination_deg":moving,
            "scope":"Assumes solstice and common clock rate. Tilt is the absolute declination only at a turning point. No secular law or force is inferred."}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input",type=Path)
    args = parser.parse_args()
    try:
        print(json.dumps(run(json.loads(args.input.read_text(),parse_float=str)),indent=2,allow_nan=False))
    except (TypeError, ValueError) as exc:
        parser.error(str(exc))
