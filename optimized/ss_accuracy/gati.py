"""Opt-in comparisons of motion, latitude and lunar declination in Siddhāntic texts."""
import argparse
import json
from fractions import Fraction as Q
from pathlib import Path

from . import dynamics, exact as e, planet_rules as p, ss_only as ss
from .attraction import LAST_DAY
from .epoch_rules import INNER, KALI_DAYS, PLANETS
from .geometry_rules import PARAMAKRANTI_JYA as D
from .obliquity_history import YEAR

PROFILE = "SS_GATI_V1"
ORDER = ("MOON", "MARS", "MERCURY", "JUPITER", "VENUS", "SATURN")
R = ss.R


def classify(before, now, after, mean):
    """Kamalākara on II.13. No speed tolerance or assumed rate at a turn."""
    a, v, b, m = map(ss.q, (before, now, after, mean))
    if m <= 0:
        raise ValueError("positive mean motion required")
    if v == 0:
        return ("VIKALĀ", "ZERO_AT_REVERSAL") if a*b < 0 else (None, "ZERO_WITHOUT_CONFIRMED_REVERSAL")
    if v == m:
        return "SAMĀ", "EQUAL_MEAN"
    if a*v <= 0 or b*v <= 0:
        return None, "DIRECTION_CHANGE_IN_WINDOW"
    if abs(a) < abs(v) < abs(b):
        growing = True
    elif abs(a) > abs(v) > abs(b):
        growing = False
    else:
        return None, "FLAT_OR_TURNING_SPEED"
    if v < 0:
        name = "ATIVAKRĀ" if growing else "VAKRĀ"
    elif v < m:
        name = "MANDĀ" if growing else "MANDATARĀ"
    else:
        name = "ŚĪGHRATARĀ" if growing else "ŚĪGHRĀ"
    return name, "GROWING_SPEED" if growing else "SHRINKING_SPEED"


def motion(day, body, h, w, radius):
    """Test the class at two resolutions. Decompose the full-window rate change."""
    mean = e.mean_motion(body+"_MEAN" if body in INNER else body)["daily_motion_degrees"]*60
    u = e.mean_motion(body+"_SIGHROCCA" if body in INNER else "SUN")["daily_motion_degrees"]*60
    states = [ss.planet_state(day+i*h/2, body, w, motion_radius=radius) for i in range(-2, 3)]
    v = [s["traditional_motion_arcmin_day"] for s in states]
    a, c, b = states[::2]
    full, reason = classify(v[0], v[2], v[4], mean)
    half, half_reason = classify(v[1], v[2], v[3], mean)
    def ratio(s):
        return s["motion_radius_jya"]/s["stages"]["fourth_sighra"]["hypotenuse_approx"]
    m1, m2 = (s["traditional_manda_motion_arcmin_day"] for s in (a, b))
    manda = (m2-m1)*ratio(a)
    projection = -(u-m2)*(ratio(b)-ratio(a))
    if manda+projection != v[-1]-v[0]:
        raise ArithmeticError("II.50 rate decomposition failed")
    # Cancel the signed node correction independently of latitude_from_stage.
    angle = (c["mean_state"]["sighrocca_deg"]+c["stages"]["third_manda"]["equation_deg"]
             if body in INNER else c["stages"]["manda_corrected_longitude_deg"])
    arg = (angle-c["mean_state"]["node_deg"]) % 360
    H = c["stages"]["fourth_sighra"]["hypotenuse_approx"]
    if arg != c["latitude_argument_deg"] or c["latitude_arcmin"]*H != p.BETA[body]*ss.jy(arg,w):
        raise ArithmeticError("II.56–57 node reduction failed")
    return {"body": body, "mean_arcmin_day": float(mean), "rates_arcmin_day": list(map(float,v)),
            "class": full if full == half else None,
            "full": [full, reason], "half": [half, half_reason],
            "commutation_rule": c["commutation"]["state"],
            "delta_rate_arcmin_day": float(v[-1]-v[0]), "manda_term": float(manda),
            "projection_term": float(projection), "rate_residual": 0,
            "latitude_argument_deg": float(arg), "latitude_arcmin": float(c["latitude_arcmin"]),
            "latitude_residual": 0}


def inclinations():
    """Keep the independent readings separate, even if two numbers coincide."""
    moon = Q(21600,80)
    ss_values = [moon]+[moon*n/9 for n in (3,4,2,4,4)]
    arya = [30*n for n in (9,3,4,2,4,4)]  # Gītikāpāda 8, in half degrees
    darpana = [15*n for n in (18,6,21,4,11,8)]
    nodes = [None,40,20,80,60,100]
    scales = [None,90,120,60,120,120]
    rows = []
    for k, body in enumerate(ORDER):
        if ss_values[k] != p.BETA[body]:
            raise ArithmeticError("I.68–70 coefficient mismatch")
        # A node marks a crossing. Its phase period is not a material orbit.
        rate = e.mean_motion(body+"_NODE")["daily_motion_degrees"]
        period = -360/rate
        if period <= 0 or ss.phase_state(period)["grahas"][body]["node_deg"] != ss.phase_state(0)["grahas"][body]["node_deg"]:
            raise ArithmeticError("native node return failed")
        row = {"body": body, "ss_node_period_years":str(period/YEAR),
               "ss_node_motion_deg_year":float(rate*YEAR), "ss_arcmin": int(ss_values[k]), "arya_arcmin": arya[k],
               "tantra_node_deg": nodes[k], "tantra_scale_arcmin": scales[k],
               "darpana_epicycle_arcmin": darpana[k]}
        if body in INNER:
            # Siddhāntadarpaṇa 9–10. Endpoints only, before any manda scaling.
            lo, hi = {"MERCURY": (29,31), "VENUS": (57,59)}[body]
            target = Q(80*scales[k],darpana[k])
            row["projection_test"] = {
                "parts_out_of_80": [lo,hi],
                "implied_inclination_arcmin": [str(Q(80*scales[k],x)) for x in (hi,lo)],
                "projected_darpana_arcmin": [str(Q(x*darpana[k],80)) for x in (lo,hi)],
                "required_parts_for_exact_match": str(target),
                "within_endpoints": lo <= target <= hi}
        rows.append(row)
    return rows


def lunar_delta(x, node, w):
    """Both longitudes in the ayana-corrected frame, node frozen."""
    return ss.arc(D*ss.jy(x,w)/R,w) + p.BETA["MOON"]*ss.jy(x-node,w)/(60*R)


def lunar_envelope(node, w):
    """Extrema on all linear pieces, including breaks of the composed inverse jyā."""
    node = ss.q(node) % 360
    knots = {k*Q(15,4) for k in range(96)}
    knots.update({(x+node)%360 for x in knots})
    for j in e.TABLES[ss.wkey(w)]:
        if j > D:
            break
        x = ss.arc(R*j/D,w)
        knots.update((x,180-x,180+x,(360-x)%360))
    values = [(lunar_delta(x,node,w),x) for x in sorted(knots)]
    top, where = max(values, key=lambda t:t[0])
    if min(values)[0] != -top:
        raise ArithmeticError("antipodal symmetry failed")
    at90 = lunar_delta(90,node,w)
    paired = lunar_delta(90,node+180,w)
    if (at90+paired)/2 != ss.arc(D,w):
        raise ArithmeticError("opposite-node latitude did not cancel")
    return {"corrected_node_deg":float(node), "knots":len(knots),
            "peak_deg":float(top), "peak_exact_deg":str(top), "peak_at_deg":float(where),
            "at_90_deg":float(at90), "opposite_node_at_90_deg":float(paired),
            "paired_half_sum_deg":float((at90+paired)/2)}


def balance(body, delta, w):
    """Squared north/south pull ratio needed for two hypothetical pole moments to cancel."""
    a, r = dynamics.A, dynamics.radius_factor(body)
    r2 = r*r*dynamics.EARTH["radicand"]
    s = ss.jy(delta,w)/R
    # L_S / L_N = distance_N / distance_S.
    d = dynamics.root_length(2*a*r*s/(r2+a*a))
    return {"declination_deg":float(delta), "balance_pull_ratio_squared":(1-d)/(1+d),
            "actual_pull_ratio":None, "torque":None}


def epoch(day, h, w, first, radius):
    shift = ss.ayanamsa(day,first_correction=first)["ayanamsa_deg"]
    node = ss.phase_state(day)["grahas"]["MOON"]["node_deg"]
    poles = {}
    for body in ("SUN","MOON"):
        state = ss.planet_state(day,body,w,motion_radius=radius)
        delta = ss.declination(state["true_longitude_deg"],shift,state["latitude_arcmin"],w)["source_true_declination_deg"]
        if body == "MOON" and delta != lunar_delta(state["true_longitude_deg"]+shift,node+shift,w):
            raise ArithmeticError("lunar frame mismatch")
        poles[body] = balance(body,delta,w)
    return {"kali_day": str(day), "ayana_deg":float(shift), "moon_node_deg":float(node),
            "lunar_envelope": lunar_envelope(node+shift,w), "polar_samples":poles,
            "planets":[motion(day,b,h,w,radius) for b in PLANETS]}


def run(req):
    keys = {"mode","profile","witness","first_correction","motion_radius","kali_days","step_days"}
    if (not isinstance(req,dict) or set(req)!=keys or req["mode"]!="ss_gati"
            or req["profile"]!=PROFILE or not isinstance(req["witness"],str)):
        raise ValueError("invalid SS gati request")
    w, first, radius = req["witness"], req["first_correction"], req["motion_radius"]
    ss.wkey(w)
    if first not in ("ADD","SUBTRACT") or radius not in ("TRIJYA","COSINE_FINAL_SIGHRA"):
        raise ValueError("specify the ayana and motion-radius readings")
    h = ss.q(req["step_days"])
    if not 0 < h <= 1 or not isinstance(req["kali_days"],list) or not 1 <= len(req["kali_days"]) <= 128:
        raise ValueError("require 0 < step <= 1 and 1–128 Kali days")
    days = list(map(ss.q,req["kali_days"]))
    if len(set(days)) != len(days) or any(d-h < -KALI_DAYS or d+h > LAST_DAY for d in days):
        raise ValueError("repeated day or sampling window outside the native span")
    return {"profile":PROFILE, "witness":w, "first_correction":first, "motion_radius":radius,
            "step_days":str(h), "sample_offsets_in_steps":["-1","-1/2","0","1/2","1"],
            "classification":"Kamalākara on SS II.13, requiring agreement at both sample steps",
            "inclinations":inclinations(),
            "node_sweep":[lunar_envelope(n,w) for n in range(0,181,45)],
            "epochs":[epoch(d,h,w,first,radius) for d in days],
            "native_obliquity_deg":float(ss.arc(D,w)), "native_constants_changed":False,
            "physical":{"earth_gravity_magnitude":None, "solar_lunar_torque":None,
                        "time_dependent_obliquity":None, "status":"UNDERDETERMINED"},
            "scope":"Computed geometry only. Node sweeps freeze the node and vary longitude. Balance ratios assume two polar samples. No observations or fitted parameters."}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input",type=Path)
    args = parser.parse_args()
    try:
        print(json.dumps(run(json.loads(args.input.read_text(encoding="utf-8"))),
                         indent=2, ensure_ascii=False, allow_nan=False))
    except ValueError as exc:
        parser.error(str(exc))
