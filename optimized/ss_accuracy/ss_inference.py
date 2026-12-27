"""SS and its commentaries only. Invert rising times and test shared planetary geometry."""
import argparse
import json
from collections import Counter
from fractions import Fraction as Q
from pathlib import Path

from . import exact as e, planet_rules as p, source_rules as sr, ss_only as ss
from .epoch_rules import INNER, KALI_DAYS, PLANETS
from .gati import classify  # Kamalākara on SS II.13 only
from .geometry_rules import PARAMAKRANTI_JYA

PROFILE = "SS_INFERENCE_V1"
R = ss.R
LAST = (e.yuga_structure()["kalpa_years"]-e.elapsed_creation()["creation_years"])*Q(e.CIVIL,e.MY)-KALI_DAYS


def day_radius(j, w):
    """II.60. Complementary table entry at the inverse arc."""
    return ss.jy(90-ss.arc(j,w),w)


def rising(j, w):
    """III.42–44. Forward first quadrant for a free maximum jyā j."""
    c = day_radius(j,w)
    times = []
    for lon in (30,60):
        x = ss.jy(lon,w)
        times.append(60*ss.arc(x*c/day_radius(j*x/R,w),w))
    a, b = times
    return a, b-a, 5400-b


def roots(lon, prana, w):
    """All point solutions on [0,R] at a nonterminal sign boundary."""
    if lon not in (30,60) or not 0 <= prana <= 5400:
        raise ValueError("require an interior sign boundary and first-quadrant time")
    x, y = ss.jy(lon,w), ss.jy(Q(prana)/60,w)
    table = e.TABLES[ss.wkey(w)]
    knots = sorted(set(map(Q,table)) | {R*t/x for t in table if t <= x})
    def residual(j):
        return x*day_radius(j,w)-y*day_radius(j*x/R,w)
    found = set()
    a, fa = knots[0], residual(knots[0])
    for b in knots[1:]:
        fb = residual(b)
        if fa == fb == 0:
            raise ArithmeticError("non-unique interval at this boundary")
        if fa != fb and fa*fb <= 0:
            found.add(a-(b-a)*fa/(fb-fa))
        a, fa = b, fb
    return sorted(found)


def lanka_inverse(w):
    """The stated II.28 value is withheld from this computation."""
    first, middle, last = ss.LANKA[:3]
    if first+middle+last != 5400:
        raise ArithmeticError("inconsistent Laṅkā quadrant")
    rows = []
    for lon, time in ((30,first),(60,5400-last)):
        solutions = roots(lon,time,w)
        rows.append({"longitude_deg":lon, "cumulative_prana":time,
                     "roots":[{"jya_exact":str(j),"tilt_deg":float(ss.arc(j,w))} for j in solutions]})
    return {"witness":w, "boundary_inverses":rows,
            "half_prana_test":rounding_test(w)}


def rounding_test(w):
    """Enclose *all* continuous amplitudes consistent with the outer two durations."""
    first, middle, last = ss.LANKA[:3]
    half = Q(1,2)
    intervals = []
    for lon, t in ((30,first),(60,5400-last)):
        # Each threshold has one root in these tables. Combined with opposite
        # endpoint signs this proves there is exactly one feasible interval.
        low, high = (roots(lon,t+d,w) for d in (half,-half))
        if len(low) != 1 or len(high) != 1 or low[0] >= high[0]:
            raise ArithmeticError("unexpected threshold topology")
        intervals.append((low[0],high[0]))
    left, right = max(x for x,y in intervals), min(y for x,y in intervals)
    report = {"outer_jya_intervals":[[float(a),float(b)] for a,b in intervals]}
    if left > right:
        return dict(report, status="OUTER_INTERVALS_DISJOINT")
    # Each cumulative time is monotone within each cell. Subdivide to
    # bound the middle by interval subtraction without assuming its slope.
    cuts = {left+(right-left)*k/8 for k in range(9)}
    for j in e.TABLES[ss.wkey(w)]:
        for x in (R,ss.jy(30,w),ss.jy(60,w)):
            if left < R*j/x < right:
                cuts.add(R*j/x)
    samples = [rising(j,w) for j in sorted(cuts)]
    lower = min(5400-max(a[2],b[2])-max(a[0],b[0]) for a,b in zip(samples,samples[1:]))
    return dict(report, middle_lower_bound_prana=float(lower),
                status="MIDDLE_TOO_LONG" if lower > middle+half else "INCONCLUSIVE")


def lanka_check(w):
    report = lanka_inverse(w)
    times = rising(Q(PARAMAKRANTI_JYA),w)
    report["ii_28_forward_prana"] = list(map(float,times))
    report["residual_prana"] = [float(a-b) for a,b in zip(times,ss.LANKA[:3])]
    report["within_half_of_five_prana"] = all(abs(a-b) <= Q(5,2) for a,b in zip(times,ss.LANKA[:3]))
    return report


def projection_test(body):
    """Conditional change of circle for II.7–8, 36–38. No coefficient is replaced."""
    if body not in INNER:
        raise ValueError("only Mercury and Venus use the śīghrocca latitude argument")
    scale = p.BETA[body]
    lo, hi = sorted(p.SP[body])
    values = [Q(360*scale,c) for c in (hi,lo)]
    return {"body":body, "native_scale_arcmin":scale, "sighra_endpoints_deg":[lo,hi],
            "equivalent_arcmin_exact":list(map(str,values)),
            "equivalent_deg":[float(v/60) for v in values],
            "physical_inclination":None}


def rates(body):
    mean = e.mean_motion(body+"_MEAN" if body in INNER else body)
    fast = e.mean_motion(body+"_SIGHROCCA" if body in INNER else "SUN")
    return mean["daily_motion_degrees"]*60, fast["daily_motion_degrees"]*60


def recover(v, m, u, r, arg, w):
    """Eliminate the final karṇa between II.50–51 and II.56–57."""
    if u == m or u == v or r <= 0:
        raise ValueError("motion cannot identify a positive final karṇa")
    h = ss.q(r)*(u-m)/(u-v)
    if h <= 0:
        raise ValueError("incompatible motion and radius")
    return h, ss.jy(arg,w)/h


def channels(s, w):
    body = s["body"]
    _, u = rates(body)
    v, m = s["traditional_motion_arcmin_day"], s["traditional_manda_motion_arcmin_day"]
    r = s["motion_radius_jya"]
    beta = s["latitude_arcmin"]
    angle = (s["mean_state"]["sighrocca_deg"]+s["stages"]["third_manda"]["equation_deg"]
             if body in INNER else s["stages"]["manda_corrected_longitude_deg"])
    arg = (angle-s["mean_state"]["node_deg"]) % 360
    h, factor = recover(v,m,u,r,arg,w)
    # VII.13–14, Raṅganātha's reading with R and the fourth karṇa.
    disk = sr.planet_diameters(body,s["stages"]["fourth_sighra"]["hypotenuse_approx"],
                               "RADIUS_PLUS_FOURTH")
    ratio = disk["corrected_arcmin"]/disk["mean_arcmin"]
    h_disk = R*(2/ratio-1)
    if h != h_disk or p.BETA[body]*factor != beta:
        raise ArithmeticError("inconsistent rate, latitude or disc")
    # At a node latitude gives no information about the longitudinal speed.
    v_lat = u-(u-m)*r*beta/(p.BETA[body]*ss.jy(arg,w)) if factor else None
    if v_lat is not None and v_lat != v:
        raise ArithmeticError("inconsistent latitude inverse")
    return {"v":v, "latitude_rate":v_lat, "latitude":beta, "h":h, "disc_ratio":ratio,
            "lon":s["true_longitude_deg"], "threshold":s["threshold_retrograde"]}


def label(samples, mean):
    if None in samples:
        return None
    full = classify(samples[0],samples[2],samples[4],mean)[0]
    half = classify(*samples[1:4],mean)[0]
    return full if full == half else None


def planet_scan(body, start, count, w, radius):
    """One-day and half-day windows. Keep sign changes distinct from exact zeros."""
    mean, _ = rates(body)
    bucket, disagreement = Counter(), Counter()
    first_example = {}
    changes = []
    matched, nodal, threshold = 0, 0, 0
    # Half-day offsets are integers in this rolling window.
    def sample(k):
        s = ss.planet_state(start+Q(k,2),body,w,motion_radius=radius)
        return channels(s,w)
    span = [sample(k) for k in range(-3,4)]
    for day in range(start,start+count):
        if day != start:
            k = 2*(day-start)
            span = span[2:]+[sample(k+2),sample(k+3)]
        mid = span[3]
        native = label([s["v"] for s in span[1:6]],mean)
        key = native or "UNRESOLVED"
        bucket[key] += 1
        inverse = [s["latitude_rate"] for s in span[1:6]]
        if None in inverse:
            nodal += 1
        elif label(inverse,mean) != native:
            raise ArithmeticError("latitude inverse changed the motion class")
        elif native:
            matched += 1
        # Different calculation from the same source model, no bhukti here.
        chords = [60*ss.wrap(span[i+2]["lon"]-span[i]["lon"]) for i in range(5)]
        secant = label(chords,mean)
        if native and secant:
            disagreement["same" if native == secant else "different"] += 1
        else:
            disagreement["unresolved"] += 1
        threshold += int(mid["threshold"] != (mid["v"] < 0))
        if key not in first_example:
            first_example[key] = {"day":day, "rate_arcmin_day":float(mid["v"]),
                                  "latitude_arcmin":float(mid["latitude"]),
                                  "disc_ratio":float(mid["disc_ratio"]),
                                  "secant_class":secant}
        if day > start and span[1]["v"]*mid["v"] < 0:
            changes.append({"kali_days":[day-1,day],
                            "latitude_change_arcmin":float(mid["latitude"]-span[1]["latitude"]),
                            "exact_station_certified":False})
    return {"body":body,"scale_arcmin":p.BETA[body],"classes":dict(bucket),
            "identified_classes_recovered_from_latitude":matched,
            "windows_at_node":nodal,"longitude_secant_comparison":dict(disagreement),
            "threshold_sign_disagreements":threshold,"reversal_brackets":changes,
            "examples":first_example}


def cross(x,y):
    return tuple(x[i-2]*y[i-1]-x[i-1]*y[i-2] for i in range(3))


def pole_test(day, w, sign):
    """A necessary directional test for cancellation of two hypothetical polar moments."""
    shift = ss.ayanamsa(day,first_correction=sign)["ayanamsa_deg"]
    eps = ss.arc(PARAMAKRANTI_JYA,w)
    pole = (Q(0),ss.jy(eps,w)/R,ss.jy(90+eps,w)/R)
    def ray(body):
        # Neither luminary has a śīghra stage. Use the ecliptic frame for both.
        s = ss.planet_state(day,body,w,motion_radius="TRIJYA")
        x = s["true_longitude_deg"]+shift
        b = s["latitude_arcmin"]/60
        k = ss.jy(90+b,w)/R
        return k*ss.jy(90+x,w)/R, k*ss.jy(x,w)/R, ss.jy(b,w)/R
    sun, moon = ray("SUN"), ray("MOON")
    arms = cross(pole,sun), cross(pole,moon)
    determinant = sum(a*b for a,b in zip(pole,cross(sun,moon)))
    if cross(*arms) != tuple(determinant*x for x in pole):
        raise ArithmeticError("polar direction check failed")
    return {"kali_day":day,"signed_triple_product":float(determinant),
            "moment_directions_independent":bool(determinant),
            "moment_magnitudes":None}


def run(req):
    keys = {"mode","profile","witness","first_correction","motion_radius",
            "start_kali_day","days","pole_days"}
    if (not isinstance(req,dict) or set(req) != keys or req["mode"] != "ss_inference"
            or req["profile"] != PROFILE or not isinstance(req["witness"],str)):
        raise ValueError("invalid SS inference request")
    w, first, radius = req["witness"],req["first_correction"],req["motion_radius"]
    ss.wkey(w)
    if first not in ("ADD","SUBTRACT") or radius not in ("TRIJYA","COSINE_FINAL_SIGHRA"):
        raise ValueError("explicit source branches required")
    start, count, days = req["start_kali_day"], req["days"], req["pole_days"]
    if (type(start) is not int or type(count) is not int or not 1 <= count <= 366
            or start-Q(3,2) < -KALI_DAYS or start+count+Q(1,2) > LAST
            or not isinstance(days,list) or not 1 <= len(days) <= 128
            or any(type(t) is not int or not -KALI_DAYS <= t <= LAST for t in days)
            or len(set(days)) != len(days)):
        raise ValueError("invalid whole-day scan, sampling margin or pole dates")
    scans = [planet_scan(body,start,count,w,radius) for body in PLANETS]
    other = "COSINE_FINAL_SIGHRA" if radius == "TRIJYA" else "TRIJYA"
    alternate = [planet_scan(b,start,count,w,other) for b in PLANETS]
    return {"profile":PROFILE, "source_scope":"SURYA_SIDDHANTA_AND_SS_COMMENTARIES",
            "request":req.copy(), "planet_days":len(PLANETS)*count, "scans":scans,
            "alternate_motion_radius":other, "alternate_scans":alternate,
            "conditional_circle_projection":[projection_test(b) for b in INNER],
            "polar_geometry":[pole_test(d,w,first) for d in days],
            "lanka":[lanka_check(name) for name in ss.WITNESSES],
            "ss_tilt_deg":float(ss.arc(PARAMAKRANTI_JYA,w)),
            "physical":{"earth_force":None,"solar_lunar_torque":None,"tilt_law":None,
                        "status":"UNDERDETERMINED"},
            "native_constants_changed":False,
            "scope":"Native model arithmetic only. Disc and latitude inverses share a distance. Polar rays are conditional. Rising times have no observation dates."}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input",type=Path)
    args = parser.parse_args()
    try:
        print(json.dumps(run(json.loads(args.input.read_text(encoding="utf-8"))),
                         indent=2, ensure_ascii=False, allow_nan=False))
    except ValueError as exc:
        parser.error(str(exc))
