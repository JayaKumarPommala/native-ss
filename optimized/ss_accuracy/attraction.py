"""Opt-in Siddhāntic direction, motion and dated obliquity diagnostics."""
import argparse
import json
import logging
from fractions import Fraction as Q
from itertools import combinations
from pathlib import Path

from . import exact as e, ss_only as ss, obliquity_inverse as inv
from .epoch_rules import BODIES, INNER, KALI_DAYS
from .geometry_rules import PARAMAKRANTI_JYA
from .obliquity_history import YEAR, CREATION, KALPA

PROFILE = "SS_ATTRACTION_V1"
LOG = logging.getLogger(__name__)
LAST_DAY = (KALPA - CREATION) * YEAR - KALI_DAYS


def radial(position):
    """Homogeneous direction, with an arbitrary positive scale left unspecified."""
    if not isinstance(position, list) or len(position) != 3:
        raise ValueError("a three-component Earth-centred position is required")
    x, y, z = map(ss.q, position)
    scale = max(abs(x), abs(y), abs(z))
    if not scale:
        raise ValueError("down is undefined at the centre")
    a, b, c = (-u/scale for u in (x, y, z))
    moment = (y*c-z*b, z*a-x*c, x*b-y*a)
    return {"toward_centre_ratios": list(map(str, (a, b, c))),
            "moment_per_scale_about_centre": list(map(str, moment)),
            "magnitude": None,
            "scope": "Ideal radial direction at the supplied point. No external solar or lunar force inferred."}


def graha(day, body, w, radius, ayana):
    trace = ss.planet_state(day, body, w, motion_radius=radius)
    orbit = e.orbit_length(body)
    circumference = orbit["source_orbit_yojana"]
    speed = e.angular_motion(circumference)
    rate = speed["motion_arcminutes_day"]
    expected = e.mean_motion(orbit["rotor"])["daily_motion_degrees"] * 60
    if rate != expected:
        raise ArithmeticError(f"SS XII.83 circle rate mismatch for {body}")
    stages = trace["stages"]
    manda = stages.get("single_manda") or stages["third_manda"]
    sighra = stages.get("fourth_sighra")
    v = trace["traditional_manda_motion_arcmin_day"]
    h = factor = None
    if sighra:
        h = sighra["hypotenuse_approx"]
        factor = (h - trace["motion_radius_jya"]) / h
        ref = body+"_SIGHROCCA" if body in INNER else "SUN"
        v += (e.mean_motion(ref)["daily_motion_degrees"]*60 - v) * factor
    if v != trace["traditional_motion_arcmin_day"]:
        raise ArithmeticError(f"SS II.50–51 rate mismatch for {body}")
    lon, beta = trace["true_longitude_deg"], trace["latitude_arcmin"]
    decl = ss.declination(lon, ayana, beta, w)
    return {"circle": orbit["rotor"], "role": orbit["circle_role"],
            "circumference_yojana": float(circumference),
            "circle_arcmin_day_exact": str(rate),
            "common_speed_yojana_day_exact": str(speed["common_source_linear_speed_yojana_day"]),
            "longitude_deg": float(lon), "manda_deg": float(manda["equation_deg"]),
            "sighra_deg": float(sighra["equation_deg"]) if sighra else None,
            "karna_jya": float(h) if sighra else None,
            "speed_correction_factor": float(factor) if sighra else None,
            "motion_arcmin_day": float(v), "motion_direction": trace["motion_direction"],
            "node_deg": float(trace["corrected_node_deg"]) if body != "SUN" else None,
            "viksepa_arcmin": float(beta),
            "native_declination_deg": float(decl["source_true_declination_deg"])}


def slope_bounds(samples):
    """Exact elimination of the intercept from lo_i <= a + b*x_i <= hi_i."""
    lower = upper = None
    low_pair = high_pair = None
    for (x, lo, hi, i), (y, l, h, j) in combinations(sorted(samples), 2):
        if x == y:
            if lo > h or l > hi:
                return {"status": "INCONSISTENT", "conflict": [i, j]}
            continue
        left, right = (l-hi)/(y-x), (h-lo)/(y-x)
        if lower is None or left > lower:
            lower, low_pair = left, [i, j]
        if upper is None or right < upper:
            upper, high_pair = right, [i, j]
    if lower is None:
        return {"status": "INSUFFICIENT_VARIATION"}
    pairs = {"lower_pair": low_pair, "upper_pair": high_pair}
    if lower > upper:
        return {"status": "INCONSISTENT", **pairs}
    return {"status": "COMPATIBLE", **pairs, "slope": inv.interval(lower, upper),
            "zero_allowed": lower <= 0 <= upper}


def campaign(day, observations, w, sign):
    if not isinstance(observations, list) or not 1 <= len(observations) <= 64:
        raise ValueError("each campaign needs 1–64 independent readings")
    if any(not isinstance(r, dict) or "elapsed_days" not in r for r in observations):
        raise ValueError("each reading needs elapsed_days relative to the epoch")
    try:
        rows = [inv.normalize(r, w) for r in observations]
    except (KeyError, TypeError) as exc:
        raise ValueError(f"invalid or missing observation field {exc}") from exc
    if len({r["id"] for r in rows}) != len(rows):
        raise ValueError("duplicate reading ID")
    if any(not -KALI_DAYS <= day+r["elapsed_days"] <= LAST_DAY for r in rows):
        raise ValueError("reading outside the current post-creation kalpa")
    phase = (360*day/inv.PERIOD) % 360
    result = inv.solve(rows, sign, w, phase)
    if not result["feasible_cells"]:
        LOG.warning("No positive tilt at day %s, conflicts %s", day,
                    result["first_rejecting_observation_counts"])
        return {"status": result["status"], "conflicts": result["first_rejecting_observation_counts"]}
    cell = result["feasible_cells"][0]
    return {"status": result["status"], "tilt_deg": cell["obliquity_deg"],
            "maximum_jya": cell["maximum_jya"]}


def plumb_pair(pair, day, w):
    """North-positive shadow convention. A common angular zero error cancels."""
    keys = {"north", "south", "site", "meridian_solar_centre", "turning_points_confirmed"}
    if (not isinstance(pair, dict) or set(pair) != keys or not isinstance(pair["site"], str)
            or not pair["site"].strip() or pair["meridian_solar_centre"] is not True
            or pair["turning_points_confirmed"] is not True):
        raise ValueError("confirm site, turning points and meridian solar centre")
    readings = []
    for name in ("north", "south"):
        r = pair[name]
        if not isinstance(r, dict) or set(r) != {"kali_day", "signed_z_deg", "error_deg"}:
            raise ValueError("each extremum requires dated, signed zenith distance and error")
        t = ss.q(r["kali_day"])
        if not -KALI_DAYS <= t <= LAST_DAY:
            raise ValueError("solstice outside post-creation kalpa")
        readings.append((t, *inv.angle_bounds(r["signed_z_deg"], r["error_deg"])))
    (tn, nl, nh), (ts, sl, sh) = readings
    if tn == ts or (tn+ts)/2 != day:
        raise ValueError("use two distinct dates and their exact midpoint as the reference day")
    lo, hi = (sl-nh)/2, (sh-nl)/2
    if not 0 < lo <= hi < 90:
        raise ValueError("inconsistent or indeterminate solstice pair")
    return {"status": "PAIRED_ZENITH_DISTANCES", "site": pair["site"],
            "tilt_deg": inv.interval(lo, hi),
            "maximum_jya": inv.interval(ss.jy(lo, w), ss.jy(hi, w)),
            "latitude_plus_zero_error_deg": inv.interval((sl+nl)/2, (sh+nh)/2)}


def hypotheses(points):
    """Screen one explanatory quantity at a time. No coefficients enter SS."""
    if not points:
        return {"status": "NO_OBSERVATIONS"}
    invalid = [p["id"] for p in points if "tilt_deg" not in p["measurement"]]
    if invalid:
        return {"status": "INVALID_CAMPAIGNS", "ids": invalid}
    trials = {}
    for key in points[0]["arguments"]:
        samples = [(Q(p["arguments"][key]), *(Q(v)*3600 for v in p["measurement"]["tilt_deg"]["exact"]),
                    p["id"]) for p in points]
        test = slope_bounds(samples)
        # Reserve interior epochs to test a time trend from just the endpoints.
        if key == "ss_centuries" and len(samples) >= 3:
            (x, lo, hi, _), (y, l, h, _) = samples[0], samples[-1]
            checks = []
            for t, a, b, label in samples[1:-1]:
                f = (t-x)/(y-x)
                low, high = lo+(l-lo)*f, hi+(h-hi)*f
                checks.append({"id": label, "predicted_arcsec": inv.interval(low, high),
                               "overlaps": max(low, a) <= min(high, b)})
            test["interior_checks"] = checks
        trials[key] = test
    return {"status": "DIAGNOSTIC_ONLY", "cases": len(points),
            "native_constant_compatible": all(
                Q(p["measurement"]["maximum_jya"]["exact"][0]) <= PARAMAKRANTI_JYA <=
                Q(p["measurement"]["maximum_jya"]["exact"][1]) for p in points),
            "slope_units": "arcseconds per argument unit", "tests": trials}


def run(req):
    required = {"mode", "profile", "witness", "motion_radius", "first_correction",
                "position_xyz", "epochs"}
    evidence = {"evidence_kind", "provenance", "independent_inputs", "constant_tilt_per_campaign"}
    if (not isinstance(req, dict) or not required <= req.keys() or set(req)-required-evidence
            or req["mode"] != "ss_attraction" or req["profile"] != PROFILE):
        raise ValueError("invalid SS attraction request")
    w, first, radius = req["witness"], req["first_correction"], req["motion_radius"]
    if not isinstance(w, str) or first not in ("ADD", "SUBTRACT"):
        raise ValueError("specify witness and first ayana correction")
    ss.wkey(w)
    direction = radial(req["position_xyz"])
    epochs = req["epochs"]
    if not isinstance(epochs, list) or not 1 <= len(epochs) <= 64:
        raise ValueError("1–64 epochs required")
    seen, dates, points = set(), set(), []
    for row in epochs:
        if (not isinstance(row, dict) or set(row)-{"id", "kali_day", "observations", "plumb_pair"}
                or not isinstance(row.get("id"), str) or not row["id"].strip()
                or "kali_day" not in row):
            raise ValueError("each epoch needs id and kali_day")
        day = ss.q(row["kali_day"])
        if day in dates or row["id"] in seen or not -KALI_DAYS <= day <= LAST_DAY:
            raise ValueError("duplicate ID/day or epoch outside the current post-creation kalpa")
        seen.add(row["id"])
        dates.add(day)
        aya = ss.ayanamsa(day, first_correction=first)["ayanamsa_deg"]
        phases = ss.phase_state(day)["phases_deg"]
        # Phase proxies sampled at the declared reference day. No force model.
        args = {"ss_centuries": day/(100*YEAR),
                "solar_anomaly_jya_ratio": ss.jy(phases["SUN_APSIS"]-phases["SUN"], w)/inv.R,
                "lunar_node_jya_ratio": ss.jy(phases["MOON_NODE"], w)/inv.R,
                "lunar_anomaly_jya_ratio": ss.jy(phases["MOON_APOGEE"]-phases["MOON"], w)/inv.R}
        point = {"id": row["id"], "kali_day": str(day), "ayana_deg": float(aya),
                 "arguments": {k: str(v) for k, v in args.items()},
                 "bodies": {b: graha(day, b, w, radius, aya) for b in BODIES}}
        if "observations" in row and "plumb_pair" in row:
            raise ValueError("choose one campaign format per epoch")
        if "observations" in row or "plumb_pair" in row:
            if (req.get("evidence_kind") not in ("SYNTHETIC", "CALLER_REPORTED")
                    or not isinstance(req.get("provenance"), str) or not req["provenance"].strip()
                    or req.get("independent_inputs") is not True
                    or req.get("constant_tilt_per_campaign") is not True):
                raise ValueError("observations require provenance, independence and campaign assumptions")
            if "plumb_pair" in row:
                point["measurement"] = plumb_pair(row["plumb_pair"], day, w)
            else:
                point["measurement"] = campaign(day, row["observations"], w, 1 if first == "ADD" else -1)
        points.append(point)
    points.sort(key=lambda p: Q(p["kali_day"]))
    measured = [p for p in points if "measurement" in p]
    if not measured and evidence.intersection(req):
        raise ValueError("evidence metadata supplied without observations")
    result = hypotheses(measured)
    LOG.info("SS_ATTRACTION epochs=%d campaigns=%d status=%s", len(points), len(measured), result["status"])
    return {"profile": PROFILE, "witness": w, "first_correction": first, "motion_radius": radius,
            "evidence_kind": req.get("evidence_kind"), "provenance": req.get("provenance"),
            "radial": direction, "epochs": points, "obliquity_tests": result,
            "native_maximum_jya": PARAMAKRANTI_JYA, "authenticated": False,
            "native_constants_changed": False, "physical_time_law": None,
            "solar_lunar_torque": None, "force_distance_law": None,
            "qualification": "SS circle and correction geometry. New conditional interval tests cannot establish causation or a physical tilt law."}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO)
    try:
        data = run(json.loads(args.input.read_text(encoding="utf-8")))
    except (KeyError, ValueError, ArithmeticError) as exc:
        parser.error(str(exc))
    print(json.dumps(data, indent=2, ensure_ascii=False, allow_nan=False))


if __name__ == "__main__":
    main()
