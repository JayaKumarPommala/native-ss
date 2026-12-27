"""SS XIII.23. Separate the gold gauge, bowl throughput and paired time ratios."""
import argparse
import json
from fractions import Fraction as Q
from pathlib import Path

from . import instruments as inst, obliquity_inverse as inv, ss_only as ss
from .planet_rules import BETA

PROFILE = "SS_KAPALA_V1"
R = ss.R


def cap_volume_factor(radius, depth):
    """Volume divided by the circle factor, for a hemispherical interior."""
    r, h = map(ss.q, (radius, depth))
    if r <= 0 or not 0 <= h <= r:
        raise ValueError("require a depth within the hemisphere")
    return h*h*(r-h/3)


def gauge():
    clock = inst.clock_scale()
    spec = clock["vessel"]
    t = Q(clock["prana_per_cycle"])
    mass, length = Q(spec["pin_masha"]), Q(spec["pin_angula"])
    water = Q(spec["capacity_water_pala"])
    r = Q(spec["mouth_angula"], 2)
    if r != spec["height_angula"]:
        raise ArithmeticError("hemisphere assumption inconsistent with proportions")
    volume = cap_volume_factor(r,r)
    flux = volume/t
    # U = māṣas per pala, S = gold to water density ratio. Both left open.
    # Return numerical multipliers of 1/(U S) and U S, never values for U or S.
    d2_factor = 4*volume*mass/(length*water)
    speed_factor = water*length/(t*mass)
    product = 4*flux
    if d2_factor*speed_factor != product:
        raise ArithmeticError("gauge and volume routes disagree")
    return {
        "commentary":spec, "period_prana":int(t),
        "pin_linear_weight_masha_per_angula":str(mass/length),
        "nominal_water_pala_per_prana":str(water/t),
        "conditional_hemisphere":{
            "radius_angula":int(r), "volume_over_circle_factor":str(volume),
            "volume_rate_over_circle_factor":str(flux),
            "water_at_half_depth_pala":str(water*cap_volume_factor(r,r/2)/volume),
            "diameter_squared_times_U_S":str(d2_factor),
            "mean_speed_over_U_S":str(speed_factor),
            "diameter_squared_times_mean_speed_angula3_per_prana":str(product),
            "diameter_angula":None, "mean_speed_angula_per_prana":None,
            "scaling_check":"For any positive k, replacing U S by k times U S divides diameter squared by k and multiplies mean speed by k."},
        "conditions":"Full fill with negligible reset time. Geometry additionally assumes an inner hemisphere and a cylindrical pin fitting a circular hole exactly."}


def flow_band(periods):
    """Propagate an inferred cycle duration into both conditional flow quantities."""
    spec = inst.clock_scale()["vessel"]
    r = Q(spec["mouth_angula"],2)
    volume = cap_volume_factor(r,r)
    rates = [Q(spec["capacity_water_pala"])/t for t in reversed(periods)]
    products = [4*volume/t for t in reversed(periods)]
    return {"mean_water_pala_per_prana":inst.shown(rates),
            "diameter_squared_times_mean_speed":inst.shown(products)}


def relative_time(day, night, error, equinox, shadow_error, w):
    """SS II.59–63. Eliminate a common unknown cycle duration within one pair."""
    d,n,b,s,h = map(ss.q,(day,night,error,equinox,shadow_error))
    if min(b,h) < 0 or min(d,n) <= b:
        raise ValueError("positive count intervals and nonnegative errors required")
    p0,p1 = (v*inst.PER_CYCLE for v in inst.solar_day_band(w))
    # Opposite corners bound the normalized asymmetry. Same-sign corners
    # bound the sum. These intervals are marginal, not independent data.
    ratios = ((d-n-2*b)/(d+n), (d-n+2*b)/(d+n))
    periods = (p0/(d+n+2*b), p1/(d+n-2*b))
    result = {"asymmetry":inst.shown(ratios),
              "implied_prana_per_cycle":inst.shown(periods),
              "conditional_full_fill":flow_band(periods),
              "nominal_period_possible":periods[0] <= inst.PER_CYCLE <= periods[1]}
    angles = [p*f/240 for p in (p0,p1) for f in ratios]
    lo,hi = min(angles),max(angles)
    if lo <= -90 or hi >= 90:
        raise ValueError("outside ordinary horizon model")
    q = ((s-h)/inst.STAFF, (s+h)/inst.STAFF)
    if q[0] <= 0 <= q[1]:
        conflict = q == (0,0) and not lo <= 0 <= hi
        result["status"] = "EQUATOR_CONFLICT" if conflict else "NO_LATITUDE_LEVERAGE"
        return result,None
    ratios = [ss.jy(a,w)/(R*v) for a in (lo,hi) for v in q]
    band = inv.ratio_arc(min(ratios),w), inv.ratio_arc(max(ratios),w)
    result["status"] = "BOUNDED"
    return result,band


def balance_range(tilt,w):
    """Opposed polar rays only. Bound the ratio over every native table segment."""
    lo,hi = tilt
    limit = Q(BETA["MOON"],60)
    if lo < 0 or hi+limit >= 90:
        return None
    # K(epsilon)/K(epsilon-beta), |beta| <= lunar limit.
    # K decreases with absolute angle, so use both endpoints and include
    # beta=epsilon when reachable. The ratio is linear-fractional per piece.
    values = []
    for b in (-limit,limit,None):
        a,z = lo, hi if b is not None else min(hi,limit)
        if a > z:
            continue
        cuts = {a,z}
        for k in range(-24,25):
            for x in (k*inv.STEP,k*inv.STEP+(b or 0)):
                if a < x < z:
                    cuts.add(x)
        for x in cuts:
            denom = R if b is None else ss.jy(90-x+b,w)
            values.append(ss.jy(90-x,w)/denom)
    return inst.shown((min(values),max(values)))


def campaign(row,w,lanka):
    # Reuse the fixed-clock path for input validation, bounds and a control.
    nominal,_ = inst.reading(row,w,lanka)
    out = {"citation":row["citation"],"kali_day":row["kali_day"],
           "nominal_clock_control":nominal["status"]}
    clocks = []
    for side in ("north","south"):
        pair,band = relative_time(row[side+"_day_cycles"],row[side+"_night_cycles"],
                                  row["cycle_error"],row["equinox_shadow"],row["shadow_error"],w)
        if side == "south" and band:
            band = -band[1],-band[0]
        pair["tilt_deg"] = inst.shown(band)
        out[side] = pair
        if band or pair["status"] == "EQUATOR_CONFLICT":
            clocks.append(band)
    # Keep the clock-only result separate from the shadow cross-check.
    interval = (Q(0),Q(90))
    timed = inst.overlap(interval,*clocks) if clocks and None not in clocks else None
    err = ss.q(row["shadow_error"])
    z = [inv.shadow_z(ss.q(row[k+"_shadow"]),inst.STAFF,w,err)
         for k in ("equinox","north","south")]
    shadows = inst.shadow_band(*z)
    common = shadows if not clocks else inst.overlap(shadows,timed) if shadows and timed else None
    out.update(status="CONFLICT" if not common else "SHADOW_ONLY" if not clocks else "BOUNDED",
               paired_clock_tilt_deg=inst.shown(timed), shadow_tilt_deg=inst.shown(shadows),
               joint_enclosure_deg=inst.shown(common),
               conditional_balance_ratio=balance_range(common,w) if common else None)
    return out,common


def demonstration(w):
    """SS XII.68 synthetic check. Generate an observation, then hide the duration."""
    eps = Q(360,15)
    shadow = inst.shadow_for_angle(eps,w)
    total = sum(inst.solar_day_band(w))/2
    diff = 4*ss.cara(eps,shadow,w)["cara_prana"]/inst.PER_CYCLE
    d,n = (total+diff)/2, (total-diff)/2
    pair, recovered = relative_time(d,n,0,shadow,0,w)
    # A change in count units cancels exactly in the relative inversion.
    scaled, doubled = relative_time(2*d,2*n,0,shadow,0,w)
    if recovered != doubled or not recovered[0] <= eps <= recovered[1]:
        raise ArithmeticError("synthetic clock-scale check failed")
    return {"source":"SYNTHETIC_XII_68", "day_cycles":float(d), "night_cycles":float(n),
            "clock_tilt_deg":inst.shown(recovered),
            "implied_prana_per_cycle":pair["implied_prana_per_cycle"],
            "conditional_full_fill":pair["conditional_full_fill"],
            "doubling_both_counts_preserves_tilt":True,
            "doubled_count_flow":scaled["conditional_full_fill"],
            "conditional_balance_ratio":balance_range(recovered,w)}


def evaluate(rows,w):
    lanka = inst.lanka_band(w)
    samples = [campaign(row,w,lanka) for row in rows]
    days = [record["kali_day"] for record,_ in samples]
    if days != sorted(set(days)):
        raise ValueError("campaigns require distinct increasing native days")
    changes = []
    for (first,x),(last,y) in zip(samples,samples[1:]):
        a,b = first["kali_day"],last["kali_day"]
        delta = (y[0]-x[1],y[1]-x[0]) if x and y else None
        changes.append({"from_day":a,"to_day":b,"tilt_change_deg":inst.shown(delta),
                        "deg_per_native_day":inst.shown([v/(b-a) for v in delta]) if delta else None})
    return {"witness":w,"synthetic_check":demonstration(w),
            "unverified_campaigns":[r for r,_ in samples], "unverified_changes":changes}


def run(req):
    if (not isinstance(req,dict) or set(req)!={"mode","profile","campaigns"}
            or req["mode"]!="ss_kapala" or req["profile"]!=PROFILE
            or not isinstance(req["campaigns"],list) or len(req["campaigns"])>128):
        raise ValueError("invalid SS kapāla request")
    return {"profile":PROFILE, "gauge":gauge(),
            "results":[evaluate(req["campaigns"],w) for w in ss.WITNESSES],
            "physical":{"earth_gravity_magnitude":None,"solar_lunar_torque":None,
                        "time_dependent_obliquity":None,"status":"UNDERDETERMINED"},
            "native_constants_changed":False, "authenticated_campaigns":0,
            "scope":"SS and its commentaries. Each day/night pair assumes a common cycle duration. Calibration checks do not certify observations or measure forces."}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input",type=Path)
    args = parser.parse_args()
    try:
        print(json.dumps(run(json.loads(args.input.read_text(encoding="utf-8"))),
                         indent=2,ensure_ascii=False,allow_nan=False))
    except ValueError as exc:
        parser.error(str(exc))
