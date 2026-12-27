"""Siddhāntic inputs only. Geometric consequences and limits of dynamical inference."""
import argparse
import json
from decimal import Decimal, localcontext
from fractions import Fraction as Q
from pathlib import Path

from . import exact as e, ss_only as ss
from .attraction import LAST_DAY
from .epoch_rules import KALI_DAYS
from .geometry_rules import PARAMAKRANTI_JYA
from .obliquity_history import CREATION, KALI, YEAR, epoch_boundaries

PROFILE = "SS_DYNAMICS_V1"
BODIES = ("SUN", "MOON")
EARTH = e.earth_circumference_symbolic()
A = EARTH["exact_coefficient"] / 2
R = Q(e.RADIUS)


def decimal(x):
    return Decimal(x.numerator) / Decimal(x.denominator)


def radius_factor(body):
    """SS I.59, XII.81–84. Geocentric radius = returned coefficient × √10."""
    if body not in BODIES:
        raise ValueError("only Sun and Moon supported")
    return e.orbit_length(body)["source_orbit_yojana"] / (2 * EARTH["radicand"])


def root_length(factor):
    with localcontext() as ctx:
        ctx.prec = 50
        return float(decimal(factor)*Decimal(EARTH["radicand"]).sqrt())


def bending(body, h, w):
    """Three geometric evaluations of the centred second difference on a mean circle."""
    h = ss.q(h)
    if not 0 < h <= 1:
        raise ValueError("step must be in (0,1] native civil days")
    r = radius_factor(body)
    angle = h*e.mean_motion(body)["daily_motion_degrees"]
    v = 1 - ss.jy(90-angle, w)/R
    half = ss.jy(angle/2, w)/R
    # The factor √10 in both results is retained outside the rational operations.
    by_complement = 2*r*v/(h*h)
    by_chord = 4*r*half*half/(h*h)
    # III.8 triangle applied to the same interpolated sine. Rationalize
    # 1 - sqrt(1-u²) so arbitrarily short steps do not lose the signal.
    u = ss.jy(angle, w)/R
    with localcontext() as ctx:
        ctx.prec = 50
        triangle = (decimal(2*r*(u/h)**2)*Decimal(EARTH["radicand"]).sqrt()
                    / (1+(1-decimal(u*u)).sqrt()))
    return {"step_days": str(h), "angle_deg_exact": str(angle),
            "complement_sqrt10_factor": str(by_complement),
            "half_chord_sqrt10_factor": str(by_chord),
            "complement_yojana_day2": root_length(by_complement),
            "half_chord_yojana_day2": root_length(by_chord),
            "triangle_yojana_day2": float(triangle),
            "ratio_exact": str(by_complement/by_chord)}


def short_step(body, w):
    """First native segment J(x) = slope*x. The half-chord and triangle agree in the limit."""
    step = Q(15, 4)
    rate = e.mean_motion(body)["daily_motion_degrees"]
    slope = ss.jy(step, w)/step
    factor = radius_factor(body)*(slope*rate/R)**2
    return {"sqrt10_factor": str(factor), "yojana_day2": root_length(factor),
            "half_chord_plateau_through_days_exact": str(2*step/rate),
            "complement_interpolation_limit": "DIVERGES_AS_INVERSE_STEP"}


def reflected_pair(body, along, across):
    """Matched points (x, ±y) about the Earth-to-body axis in one meridian.
    Express the cross products with the unnormalized rays in units of √10.
    """
    x, y = map(ss.q, (along, across))
    if x*x+y*y > A*A:
        raise ValueError("pair must lie inside or on the source Earth")
    r = radius_factor(body)
    # (x,y) × (r√10-x,-y) = -y*r√10. The two rays have equal length.
    return (-y*r, y*r)


def levers(body, declination, w):
    """Perpendicular distances to hypothetical pole-to-body lines, in yojanas."""
    d = ss.q(declination)
    if abs(d) > 90:
        raise ValueError("declination must lie in [-90,90]")
    with localcontext() as ctx:
        ctx.prec = 50
        a = decimal(A)
        distance = decimal(radius_factor(body))*Decimal(EARTH["radicand"]).sqrt()
        s = decimal(ss.jy(d, w)/R)
        # Complete one triangle from one signed projection. Two separately
        # interpolated table entries need not satisfy the circle identity.
        transverse = distance*(1-s*s).sqrt()
        z = distance*s
        def arm(offset):
            return float(a*transverse/(transverse**2+(z-offset)**2).sqrt())
        return {"north_arm_yojana": arm(a), "south_arm_yojana": arm(-a),
                "north_pull": None, "south_pull": None, "physical_torque": None}


def envelope(day, first, w):
    """Maximize the native declination law over longitude at fixed ayana phase."""
    shift = ss.ayanamsa(day, first_correction=first)["ayanamsa_deg"]
    arcs = []
    for target in (90, 270):
        lon = (target-shift) % 360
        delta = ss.declination(lon, shift, 0, w)["source_true_declination_deg"]
        arcs.append((lon, delta))
    tilt = (arcs[0][1]-arcs[1][1])/2
    if tilt != Q(360, 15):
        raise ArithmeticError("SS II.28 and XII.68 disagree")
    return {"ayana_deg_exact": str(shift),
            "north_solstice_native_longitude_deg": float(arcs[0][0]),
            "south_solstice_native_longitude_deg": float(arcs[1][0]),
            "maximum_declination_deg_exact": str(tilt)}


def audit_boundaries(w):
    """Audit all registered source boundaries, without assuming civil dates."""
    checked = skipped = 0
    for year, _ in epoch_boundaries():
        if year < CREATION:
            skipped += 1
            continue
        day = (year-KALI)*YEAR
        for first in ("ADD", "SUBTRACT"):
            envelope(day, first, w)
            checked += 1
    return {"pre_creation_excluded": skipped, "eligible": checked//2,
            "sign_checks": checked, "mismatches": 0}


def snapshot(day, first, w):
    row = {"kali_day": str(day), **envelope(day, first, w)}
    shift = Q(row["ayana_deg_exact"])
    for body in BODIES:
        # Sun and Moon use manda only. The II.50 radius branch has no effect.
        tr = ss.planet_state(day, body, w, motion_radius="TRIJYA")
        delta = ss.declination(tr["true_longitude_deg"], shift, tr["latitude_arcmin"], w)
        d = delta["source_true_declination_deg"]
        row[body] = {"declination_deg": float(d), **levers(body, d, w)}
    return row


def run(req):
    required = {"mode", "profile", "witness", "first_correction", "kali_days", "steps_days"}
    if (not isinstance(req, dict) or not required <= req.keys() or set(req)-required-{"all_boundaries"}
            or req["mode"] != "ss_dynamics" or req["profile"] != PROFILE):
        raise ValueError("invalid SS dynamics request")
    w, first = req["witness"], req["first_correction"]
    if not isinstance(w, str) or first not in ("ADD", "SUBTRACT"):
        raise ValueError("explicit witness and ayana branch required")
    ss.wkey(w)
    if type(req.get("all_boundaries", False)) is not bool:
        raise ValueError("all_boundaries must be boolean")
    def values(key, limit):
        items = req[key]
        if not isinstance(items, list) or not 1 <= len(items) <= limit:
            raise ValueError(f"{key} must have 1–{limit} entries")
        numbers = [ss.q(x) for x in items]
        if len(set(numbers)) != len(numbers):
            raise ValueError(f"duplicate {key}")
        return numbers
    days = values("kali_days", 128)
    steps = values("steps_days", 16)
    if any(not -KALI_DAYS <= d <= LAST_DAY for d in days):
        raise ValueError("day outside post-creation kalpa")
    circles = {}
    for body in BODIES:
        r = radius_factor(body)
        left, right = reflected_pair(body, 0, A)
        circles[body] = {"short_step_geometry": short_step(body, w),
                         "reflected_rays_cross_sqrt10_factors": [str(left), str(right)],
                         "radius_sqrt10_factor": str(r), "radius_yojana": root_length(r),
                         "centred_differences": [bending(body, h, w) for h in steps]}
    ratio = (Q(circles["MOON"]["short_step_geometry"]["sqrt10_factor"]) /
             Q(circles["SUN"]["short_step_geometry"]["sqrt10_factor"]))
    if ratio != radius_factor("SUN")/radius_factor("MOON"):
        raise ArithmeticError("mean-circle ratio identity failed")
    result = {
        "profile": PROFILE, "witness": w, "first_correction": first,
        "mean_circles": circles,
        "short_step_moon_to_sun_geometry_ratio": str(ratio),
        "epochs": [snapshot(d, first, w) for d in days],
        "native_envelope": {"maximum_jya": PARAMAKRANTI_JYA,
                            "inverse_jya_deg": str(ss.arc(PARAMAKRANTI_JYA, w)),
                            "solstice_fraction_deg": str(Q(360, 15)),
                            "polar_boundary_deg": str(90-Q(360, 15)),
                            "change_arcsec_per_ss_century": 0},
        "conditional_symmetry": {"net_moment_about_centre": 0,
            "requires": "Matched material around each Earth-to-body axis, equal pulls at reflected points directed toward that body."},
        "physical": {"earth_gravity_magnitude": None, "sun_torque": None, "moon_torque": None,
                     "combined_torque": None, "time_dependent_obliquity": None,
                     "status": "UNDERDETERMINED",
                     "missing": ["calibrated force or free-fall rule", "external coupling and terrestrial mass distribution",
                                 "spin and orbit pole response with initial state"]},
        "native_constants_changed": False, "authenticated_observations": 0,
        "qualification": "Mean-circle geometry and hypothetical lines of action only. Step-dependent differences are not force measurements. Native tilt is fixed."}
    if req.get("all_boundaries"):
        result["boundary_audit"] = audit_boundaries(w)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    args = parser.parse_args()
    try:
        result = run(json.loads(args.input.read_text(encoding="utf-8")))
    except ValueError as exc:
        parser.error(str(exc))
    print(json.dumps(result, indent=2, ensure_ascii=False, allow_nan=False))


if __name__ == "__main__":
    main()
