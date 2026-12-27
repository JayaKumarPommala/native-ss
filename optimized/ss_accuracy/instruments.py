"""SS-only instrument reductions. Keep textual predictions separate from dated readings."""
import argparse
import json
from fractions import Fraction as Q
from pathlib import Path

from . import exact as e, obliquity_inverse as inv, planet_rules as planets
from . import source_rules as rules, ss_inference as inference, ss_only as ss
from .epoch_rules import KALI_DAYS

PROFILE = "SS_INSTRUMENTS_V1"
R = ss.R
STAFF = Q(12)
CYCLES = 60
UNIT = 1 / rules.water_clock(1)["elapsed_day_night"]  # cycles per sidereal day
PER_CYCLE = 1 / (UNIT * e.time_chain(1)["sidereal_day"])
WATER = Q(60)  # capacity in palas from the commentary on XIII.23


def clock_scale():
    if UNIT != CYCLES or PER_CYCLE != 360:
        raise ArithmeticError("XIII.23 and I.11–12 clock scales disagree")
    rows = []
    elapsed = 0
    for duration in ss.LANKA[:3]:
        elapsed += duration
        meridian = ss.madhyalagna(0, Q(elapsed)/PER_CYCLE)["longitude_deg"]
        rows.append({"duration_prana":duration, "cycles":str(duration/PER_CYCLE),
                     "whole_cycles":int(duration//PER_CYCLE),
                     "remainder_prana":int(duration % PER_CYCLE),
                     "meridian_from_equinox_deg":int(meridian)})
    return {"sidereal_cycles":CYCLES, "prana_per_cycle":int(PER_CYCLE),
            "globe_deg_per_cycle":360//CYCLES,
            "vessel":{"copper_pala":10, "height_angula":6, "mouth_angula":12,
                      "capacity_water_pala":int(WATER), "pin_angula":4, "pin_masha":"10/3"},
            "ideal_full_fill_pala_per_prana":str(WATER/PER_CYCLE),
            "ideal_full_fill_pala_per_sidereal_day":int(WATER*CYCLES),
            "first_quadrant":rows}


def lanka_band(w):
    """All amplitudes for a conditional nearest-five-prāṇa interpretation."""
    a, b, c = ss.LANKA[:3]
    margin = Q(5,2)
    intervals = []
    for lon, time in ((30,a),(60,5400-c)):
        low, high = [inference.roots(lon,time+d,w) for d in (margin,-margin)]
        if len(low) != 1 or len(high) != 1 or low[0] >= high[0]:
            raise ArithmeticError("outer timing solution is not a single interval")
        intervals.append((low[0],high[0]))
    lo, hi = max(x for x,y in intervals), min(y for x,y in intervals)
    if lo > hi:
        raise ArithmeticError("inconsistent outer durations")
    # On each piece, cumulative time is a monotone arc of a linear fraction.
    # Enclose the middle duration by subtracting endpoint intervals.
    cuts = {lo+(hi-lo)*i/16 for i in range(17)}
    for j in e.TABLES[ss.wkey(w)]:
        for x in (R,ss.jy(30,w),ss.jy(60,w)):
            if lo < R*j/x < hi:
                cuts.add(R*j/x)
    times = [inference.rising(j,w) for j in sorted(cuts)]
    for u,v in zip(times,times[1:]):
        lower = 5400-max(u[0],v[0])-max(u[2],v[2])
        upper = 5400-min(u[0],v[0])-min(u[2],v[2])
        if lower < b-margin or upper > b+margin:
            raise ArithmeticError("middle duration needs a finer feasibility test")
    return ss.arc(lo,w), ss.arc(hi,w)


def overlap(*intervals):
    lo = max(a for a,b in intervals)
    hi = min(b for a,b in intervals)
    return None if lo > hi else (lo,hi)


def shown(band):
    return None if band is None else list(map(float,band))


def shadow_for_angle(z, w):
    """Invert III.8, 13–17 with one jyā. Complement by the triangle."""
    j = ss.jy(z,w)
    if abs(z) >= 90 or abs(j) >= R:
        raise ValueError("no finite noon shadow")
    return STAFF*j/planets.root(R*R-j*j)


def solar_day_band(w):
    """Conservative II.47–51/59 limits for both solstices, in bowl cycles."""
    mean = e.mean_motion("SUN")["daily_motion_degrees"]*60
    table = e.TABLES[ss.wkey(w)]
    step = max(b-a for a,b in zip(table,table[1:]))
    limit = mean*Q(step,225)*max(planets.MP["SUN"])/360
    # Both adjacent signs at each solstice have the same Laṅkā time.
    rise, = {ss.LANKA[k] for k in (2,3,8,9)}
    return tuple(e.planet_day(v,rise)["planet_day_prana"]/PER_CYCLE
                 for v in (mean-limit,mean+limit))


def clock_tilt(day, night, error, q, w):
    """II.59–63. Use the measured day-night difference, in kapāla cycles."""
    if error < 0 or min(day,night) <= error:
        raise ValueError("day and night must be positive including uncertainty")
    # Day = P/2 + 2c, night = P/2 - 2c. c in prāṇas. P cancels.
    # The sum separately tests calibration against the permissible solar day.
    total = day+night
    feasible = overlap((total-2*error,total+2*error), solar_day_band(w))
    if feasible is None:
        return "SOLAR_DAY_CONFLICT", None
    # For fixed sum P, equal independent error bounds reduce the available
    # difference error by |P-total|. Choose the closest feasible sum.
    gap = max(Q(0),feasible[0]-total,total-feasible[1])
    a = PER_CYCLE*(day-night)/240
    width = PER_CYCLE*(2*error-gap)/240
    if abs(a)+width >= 90:
        raise ValueError("clock outside ordinary horizon domain")
    if q[0] <= 0 <= q[1]:
        if q == (0,0) and abs(a) > width:
            return "EQUATOR_CONFLICT", None
        return "NO_STABLE_LATITUDE_LEVERAGE", None
    values = [ss.jy(x,w)/(R*y) for x in (a-width,a+width) for y in q]
    return "BOUNDED", (inv.ratio_arc(min(values),w), inv.ratio_arc(max(values),w))


def shadow_band(equinox, north, south):
    """Eliminate the shared site latitude exactly from three zenith intervals."""
    e0,e1 = equinox
    n0,n1 = north
    s0,s1 = south
    return overlap((Q(0),Q(90)), (e0-n1,e1-n0), (s0-e1,s1-e0),
                   ((s0-n1)/2,(s1-n0)/2))


def resolution_test(shadows, asym, w):
    """Synthetic round trip. Keep the undated Laṅkā band out of this calculation."""
    z = [inv.shadow_z(s,STAFF,w) for s in shadows]
    by_shadow = shadow_band(*z)
    ratio = shadows[0]/STAFF
    # Choose the central permitted total for this synthetic resolution check.
    total = sum(solar_day_band(w))/2
    by_clock = []
    for tick in (PER_CYCLE, e.time_chain(6)["prana"], Q(1), Q(0)):
        status, span = clock_tilt((total+asym)/2, (total-asym)/2,
                                  tick/(2*PER_CYCLE), (ratio,ratio),w)
        by_clock.append({"tick_prana":int(tick),"status":status,"tilt_deg":shown(span)})
    return {"shadow_tilt_deg":shown(by_shadow),"clock_tilt":by_clock}


def predicted(eps, w):
    """Forward instrument scales only. No generated quantities count as observations."""
    angles = [ss.arc(ss.jy(x,w)*ss.jy(eps,w)/R,w) for x in (30,60,90)]
    hoops = ss.armillary(1,angles,w)["day_circles"]
    rings = [{"longitude_deg":lon, "axis_offset_per_radius":float(h["signed_axis_offset_angula"]),
              "day_radius_per_radius":float(h["circle_radius_angula"])}
             for lon,h in zip((30,60,90),hoops)]
    sites = []
    for place, lat in (("LANKA",Q(0)), ("XII_68_NORTH_BOUNDARY",Q(360,15))):
        shadows = [shadow_for_angle(lat-d,w) for d in (0,eps,-eps)]
        # Generate only the asymmetry. The unknown solar day cancels here.
        cara = ss.cara(eps,shadows[0],w)
        asym = 4*cara["cara_prana"]/PER_CYCLE
        sites.append({"site":place,"latitude_deg":float(lat),
                      "signed_shadows_angula":list(map(float,shadows)),
                      "north_day_minus_night_cycles":float(asym),
                      "south_day_minus_night_cycles":float(-asym),
                      "synthetic_recovery":resolution_test(shadows,asym,w)})
    return {"tilt_deg":float(eps), "hoops":rings,"sites":sites}


def torque_geometry(eps,w):
    """Opposed solstitial rays. Geometric multipliers for unknown polar pulls."""
    moon_limit = Q(planets.BETA["MOON"],60)
    sun = ss.jy(90-eps,w)/R
    rows = []
    for beta in (-moon_limit,Q(0),moon_limit):
        moon = ss.jy(90-(-eps+beta),w)/R
        rows.append({"lunar_latitude_deg":float(beta),"sun_multiplier":float(sun),
                     "moon_multiplier":float(moon),
                     "balance_moon_over_sun":float(sun/moon)})
    return rows


def reading(row, w, tilt_band):
    fields = {"citation","kali_day","equinox_shadow","north_shadow","south_shadow",
              "shadow_error","north_day_cycles","north_night_cycles",
              "south_day_cycles","south_night_cycles","cycle_error"}
    if (not isinstance(row,dict) or set(row) != fields or not isinstance(row["citation"],str)
            or not row["citation"].strip() or type(row["kali_day"]) is not int
            or not -KALI_DAYS <= row["kali_day"] <= inference.LAST):
        raise ValueError("one reference, a native campaign day and complete readings required")
    q = {k:ss.q(row[k]) for k in fields-{"citation","kali_day"}}
    err = q["shadow_error"]
    if err < 0:
        raise ValueError("negative shadow error")
    z = [inv.shadow_z(q[k+"_shadow"],STAFF,w,err) for k in ("equinox","north","south")]
    shadows = shadow_band(*z)
    eq = q["equinox_shadow"]
    ratio = ((eq-err)/STAFF,(eq+err)/STAFF)
    intervals = [shadows]
    clocks = {}
    for k in ("north","south"):
        status, band = clock_tilt(q[k+"_day_cycles"],q[k+"_night_cycles"],
                                  q["cycle_error"],ratio,w)
        if band is not None:
            if k == "south":
                band = (-band[1],-band[0])
            intervals.append(band)
        if status.endswith("_CONFLICT"):
            intervals.append(None)
        clocks[k] = {"status":status,"tilt_deg":shown(band)}
    # Clock and shadows share the equinox reading. Intersections are necessary
    # enclosures, not independent likelihoods or proof of joint realizability.
    common = None if None in intervals else overlap(*intervals)
    with_lanka = overlap(common,tilt_band) if common else None
    return {"citation":row["citation"],"kali_day":row["kali_day"],
            "status":"BOUNDED" if common else "INSTRUMENT_CONFLICT",
            "shadows_deg":shown(shadows),"clock":clocks,
            "instrument_enclosure_deg":shown(common),
            "overlap_with_undated_lanka_deg":shown(with_lanka)}, common


def evaluate(campaigns,w):
    band = lanka_band(w)
    estimates = [reading(row,w,band) for row in campaigns]
    times = [item["kali_day"] for item,_ in estimates]
    if times != sorted(set(times)):
        raise ValueError("campaigns require distinct increasing native days")
    changes = []
    for (a,x),(b,y) in zip(estimates,estimates[1:]):
        dt = b["kali_day"]-a["kali_day"]
        delta = (y[0]-x[1],y[1]-x[0]) if x and y else None
        changes.append({"from_day":a["kali_day"],"to_day":b["kali_day"],
                        "tilt_change_deg":shown(delta),
                        "secant_deg_per_day":shown([d/dt for d in delta]) if delta else None})
    reference = Q(360,15)  # XII.68, held out of both inversions
    return {"witness":w,"solstitial_solar_day_cycles":shown(solar_day_band(w)),
            "nearest_one_prana":inference.rounding_test(w)["status"],
            "conditional_nearest_five_tilt_deg":shown(band),
            "model_at_lower_bound":predicted(band[0],w),
            "model_at_upper_bound":predicted(band[1],w),
            "model_at_xii_68":predicted(reference,w),
            "opposed_polar_geometry_at_xii_68":torque_geometry(reference,w),
            "unverified_campaigns":[item for item,_ in estimates],
            "unverified_changes":changes}


def run(req):
    if (not isinstance(req,dict) or set(req)!={"mode","profile","campaigns"}
            or req["mode"]!="ss_instruments" or req["profile"]!=PROFILE
            or not isinstance(req["campaigns"],list) or len(req["campaigns"])>128):
        raise ValueError("invalid SS instruments request")
    return {"profile":PROFILE,"clock":clock_scale(),
            "results":[evaluate(req["campaigns"],w) for w in ss.WITNESSES],
            "authenticated_campaigns":0, "native_constants_changed":False,
            "physical":{"earth_gravity_magnitude":None,"solar_lunar_torque":None,
                        "time_dependent_obliquity":None,"status":"UNDERDETERMINED"},
            "scope":"SS and its commentaries. Calculated settings and user-supplied readings are not authenticated observations. Five-prāṇa rounding is conditional."}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input",type=Path)
    args = parser.parse_args()
    try:
        print(json.dumps(run(json.loads(args.input.read_text(encoding="utf-8"))),
                         indent=2,ensure_ascii=False,allow_nan=False))
    except ValueError as exc:
        parser.error(str(exc))
