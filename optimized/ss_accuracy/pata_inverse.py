"""Conditional inversion of SS II.28, II.56–58 and III.9–24 near a node.

All observed longitudes are tropical. No ephemeris, fitting or phase updates.
The observation must identify the ascending or descending half of the orbit.
"""
import math

import numpy as np
from scipy.optimize import brentq, minimize_scalar

from native_model import RATE, SP, wrap
from . import diagnostics, epoch_rules, planet_rules, ss_only
from .birth_workflow import WitnessNative, bounds, num

EPOCH = float(epoch_rules.AXES["R94_NOMINAL_JD"])
INNER = ("Mercury", "Venus")
BODIES = ("Moon", *INNER, "Mars", "Jupiter", "Saturn")
TOL = 1e-8


def _angle(value, name):
    return num(value, name, 0, 360) % 360


def _latitude(model, longitude, site, reading):
    """III.13–16, III.22–24 and II.58. Work with base/hypotenuse at the horizon."""
    if not isinstance(reading, dict):
        raise ValueError("reading object required")
    base = float(model.inv(model.sine(longitude) * 1397 / 3438))
    details = {"ecliptic_declination_deg": base}
    if set(reading) == {"latitude_deg"}:
        return num(reading["latitude_deg"], "ecliptic latitude", -90, 90), details
    if set(reading) == {"declination_deg"}:
        dec = num(reading["declination_deg"], "declination", -90, 90)
    elif set(reading) == {"altitude_deg", "azimuth_south_west_deg"}:
        alt = num(reading["altitude_deg"], "true altitude", -90, 90)
        az = _angle(reading["azimuth_south_west_deg"], "azimuth")
        if alt <= 0:
            return None, details
        phi = num(site["latitude_deg"], "site latitude", -90, 90)
        if abs(phi) == 90:
            raise ValueError("equinoctial shadow undefined at the poles")
        j = float(model.sine(phi))
        if abs(j) >= 1:
            raise ValueError("site latitude rounds to the polar limit")
        c = math.sqrt(1 - j*j)
        details["equinoctial_shadow_angula"] = 12*j/c
        # Signed northward base of the projected shadow. Azimuth runs S,W,N,E.
        projection = model.sine(90-alt) * model.sine(90-az)
        dec = float(model.inv(j*model.sine(alt) - c*projection))
    else:
        raise ValueError("supply exactly one latitude, declination or horizon reading")
    details["declination_deg"] = dec
    return dec - base, details


def _mean_luminary(model, day, body, observed):
    ap = model.ap(day, body)
    return brentq(lambda x: x + model.mcor(ap-x, body) - observed,
                  observed-10, observed+10, xtol=1e-12)


def _phases(model, body, sun, ap, observed, trace):
    """Invert the existing forward stages, including turns at greatest elongation."""
    inner = body in INNER

    def residual(x):
        mean, conjunction = (sun, x) if inner else (x, sun)
        return wrap(model.planet_from_phases(body, mean, ap, conjunction) - observed)

    if not inner:
        return [brentq(residual, observed-88, observed+88, xtol=1e-11)]

    # Use signed elongation, which stays well inside +/-180 for the inner planets.
    # Refine both extrema before bracketing. Near a turn two solutions can
    # occur inside a single grid cell and a sign-change scan alone misses them.
    def elong(x):
        return wrap(model.planet_from_phases(body, sun, ap, x) - sun)

    grid = np.linspace(0, 360, 1441)
    values = elong(grid)
    turns = []
    for sign in (1, -1):
        center = float(grid[np.argmin(sign*values)])
        optimum = minimize_scalar(lambda dx: sign*elong(center+dx),
                                  bounds=(-0.5, 0.5), method="bounded",
                                  options={"xatol": 1e-11})
        if not optimum.success:
            raise ArithmeticError("elongation extremum did not converge")
        turns.append((center + optimum.x) % 360)
    lo, hi = sorted(turns)
    target = wrap(observed-sun)
    lower, upper = sorted(float(elong(x)) for x in turns)
    gap = float(max(0., lower-target, target-upper))
    trace.update(origin="SS_MEAN_SUN", minimum_deg=lower, maximum_deg=upper, target_deg=float(target),
                 outside_by_deg=gap)
    diagnostics.event("pata_elongation_limits", body=body, outside_by_deg=float(gap))
    if gap > TOL:
        trace["excluded_by_bounds"] = _exclude_longitude(model, body, residual)
        return []
    for x in turns:
        if abs(elong(x)-target) <= TOL:
            return [x]
    return [brentq(residual, lo, hi, xtol=1e-11),
            brentq(residual, hi, lo+360, xtol=1e-11) % 360]


def _exclude_longitude(model, body, residual):
    """Check the whole phase circle independently of the two optimized turns.

    The sum-of-absolute-rates bound includes the śīghrocca contribution.
    Holding all other inputs fixed and dividing by that input rate gives a
    conservative per-degree bound. Circular distance to a target obeys the
    same bound, including across 0°. A budget limit is inconclusive.
    """
    slope = bounds(model)[0][body] / RATE[body+"S"]
    width = .25
    centers = np.arange(width/2, 360, width)
    for _ in range(32):
        distance = np.abs(residual(centers))
        possible = centers[distance <= slope*width/2 + TOL]
        if not len(possible):
            return True
        if len(possible) > 32768 or np.min(distance) <= TOL:
            return False
        width /= 2
        centers = np.r_[possible-width/2, possible+width/2]
    return False


def _motion(model, body, day, sun, phase):
    """Signed change in planet minus Sun over a centered civil day."""
    def separation(dt):
        mean = sun + dt*RATE["Sun"]
        solar = mean + model.mcor(model.ap(day+dt, "Sun")-mean, "Sun")
        c = phase + dt*RATE[body+"S"]
        return model.planet_from_phases(body, mean, model.ap(day+dt, body), c) - solar
    return wrap(separation(.5)-separation(-.5))


def _candidate(model, body, day, sun, phase, beta, direction, ayana, observed):
    ratio = 1.
    manda = sighra = 0.
    motion = None
    if body == "Moon":
        argument = phase
        phase = _mean_luminary(model, day, body, observed)
        manda = observed-phase
    else:
        inner = body in INNER
        mean, c = (sun, phase) if inner else (phase, sun)
        st = model.planet_from_phases(body, mean, model.ap(day, body), c, trace=True)
        if abs(wrap(st["true"]-observed)) > TOL:
            raise ArithmeticError("phase does not reproduce observed longitude")
        manda, sighra = st["full_manda"], st["full_shighra"]
        argument = c + manda if inner else st["true"] - sighra
        if inner:
            motion = float(_motion(model, body, day, sun, phase))
        anomaly = c-st["after_manda"]
        p, q = SP[body]
        j = model.sine(anomaly)
        rho = (p+(q-p)*abs(j))/360
        ratio = math.hypot(rho*j, 1+rho*model.sine(anomaly+90))
    # II.57, with a normalized jyā and latitude in degrees.
    y = beta*60*ratio/planet_rules.BETA[body.upper()]
    if abs(y) > 1+1e-11:
        return None
    arc = float(model.inv(y))
    u = arc if direction == "ASCENDING" else 180-arc
    node = float((argument-u) % 360)
    return dict(node_sidereal_deg=node, node_tropical_deg=(node+ayana) % 360,
                latitude_argument_deg=u % 360, karna_over_radius=ratio,
                longitude_phase_deg=float(phase % 360), full_manda_deg=float(manda),
                final_sighra_deg=float(sighra), elongation_change_deg=motion)


def _motion_roots(model, body, day, sun, change):
    """Numerical crossings of the centered one-day SS elongation change.

    A tabular knot can add extra roots. Keep all bracketed solutions, including
    the periodic seam. No assertion of uniqueness at unbracketed tangencies.
    """
    def residual(phase):
        return _motion(model, body, day, sun, phase) - change

    grid = np.linspace(0., 360., 14401)
    values = residual(grid)
    roots = []
    for i in np.flatnonzero((values[:-1] >= 0) != (values[1:] >= 0)):
        x = brentq(residual, grid[i], grid[i+1], xtol=1e-11) % 360
        if abs(residual(x)) <= TOL and all(abs(wrap(x-y)) > TOL for y in roots):
            roots.append(x)
    return roots


def _series(rows, body):
    if rows is None:
        return None
    if body not in INNER or not isinstance(rows, list) or not rows:
        raise ValueError("neighbor_longitudes requires a nonempty Mercury or Venus series")
    series = {}
    for row in rows:
        if not isinstance(row, dict) or set(row) != {"offset_days", "longitude_deg"}:
            raise ValueError("each neighbor needs offset_days and longitude_deg")
        offset = num(row["offset_days"], "offset_days", -1e8, 1e8)
        if offset == 0 or offset in series:
            raise ValueError("neighbor offsets must be distinct and nonzero")
        series[offset] = _angle(row["longitude_deg"], "neighbor longitude")
    return np.array(list(series.items())).T


def _recover_motion(model, body, day, sun, beta, direction, ayana, observed,
                    change, series, status, choices):
    """Use independent motion or neighboring measurements without changing the direct result."""
    direct = status == "AMBIGUOUS"
    ap = model.ap(day, body)
    pool = []
    if direct:
        pool.extend(choices)
    else:
        solar = sun + model.mcor(model.ap(day, "Sun")-sun, "Sun")
        side = wrap(observed-solar)
        if 0 < abs(side) < 90:
            for x in _motion_roots(model, body, day, sun, change):
                predicted = model.planet_from_phases(body, sun, ap, x)
                if side * wrap(predicted-solar) <= 0:
                    continue
                # Hold the inferred latitude fixed and report the longitude
                # mismatch explicitly. Never clamp the measured longitude.
                candidate = _candidate(model, body, day, sun, x, beta, direction, ayana, predicted)
                if candidate is not None:
                    pool.append(candidate)
    scored = []
    for candidate in pool:
        phase = candidate["longitude_phase_deg"]
        predicted = model.planet_from_phases(body, sun, ap, phase)
        row = dict(candidate, longitude_error_deg=float(wrap(predicted-observed)))
        if change is not None:
            row["motion_error_deg"] = candidate["elongation_change_deg"]-change
        if series is not None:
            dt, measured = series
            forecast = model.planet_from_phases(
                body, sun+dt*RATE["Sun"], model.ap(day+dt, body), phase+dt*RATE[body+"S"])
            row["neighbor_mae_deg"] = float(np.mean(abs(wrap(forecast+model.ayana(day+dt)-measured))))
        scored.append(row)

    key = "motion_error_deg" if direct else "longitude_error_deg"
    if series is not None:
        key = "neighbor_mae_deg"
    scored.sort(key=lambda row: abs(row[key]))
    selected = None
    if not scored:
        outcome = "NO_SOLUTION_FOUND"
    elif len(scored) > 1 and abs(scored[1][key])-abs(scored[0][key]) <= TOL:
        outcome = "TIED"
    elif direct and series is None and abs(scored[0][key]) > TOL:
        # A nearest daily rate alone can select the wrong branch.
        outcome = "NEEDS_NEIGHBORS"
    else:
        selected = 0
        outcome = "MOTION_ESTIMATE"
        if direct:
            outcome = "SERIES_RANKED" if series is not None else "MOTION_MATCH"
    diagnostics.event("pata_motion_recovery", body=body, outcome=outcome, candidates=len(scored),
                      ranked_by=key, residuals_deg=[row[key] for row in scored])
    return dict(status=outcome, selected_index=selected, ranked_by=key, candidates=scored)


def recover_pata(*, body, witness, ayana_sign, site, time, longitude_deg, reading,
                 direction, sun_longitude_deg=None, elongation_change_deg=None,
                 neighbor_longitudes=None):
    """Recover conditional node candidates. Do not select by baseline proximity."""
    if body not in BODIES or direction not in ("ASCENDING", "DESCENDING"):
        raise ValueError("six-body name and ASCENDING or DESCENDING required")
    if type(ayana_sign) is not int or ayana_sign not in (-1, 1):
        raise ValueError("explicit ayana_sign +1 or -1 required")
    if not isinstance(witness, str) or witness not in ss_only.WITNESSES:
        raise ValueError("explicit SS sine witness required")
    if not isinstance(site, dict) or set(site) != {"latitude_deg", "longitude_deg"}:
        raise ValueError("site latitude and east-positive longitude required")
    num(site["latitude_deg"], "site latitude", -90, 90)
    east = num(site["longitude_deg"], "site longitude", -180, 180)
    if not isinstance(time, dict) or set(time) not in ({"jd_ut"}, {"local_mean_jd"}):
        raise ValueError("supply jd_ut or local_mean_jd")
    key, stamp = next(iter(time.items()))
    jd = num(stamp, key, -1e8, 1e8) - (east/360 if key == "local_mean_jd" else 0)
    day = jd-EPOCH
    model = WitnessNative(witness, ayana_sign)
    ayana = float(model.ayana(day))
    lon = _angle(longitude_deg, "tropical longitude")
    observed = lon-ayana
    sun = None
    if body == "Moon" and sun_longitude_deg is not None:
        _angle(sun_longitude_deg, "Sun longitude")
    if body != "Moon":
        sun = _mean_luminary(model, day, "Sun", _angle(sun_longitude_deg, "Sun longitude")-ayana)
    if elongation_change_deg is not None:
        if body not in INNER:
            raise ValueError("elongation change only applies to Mercury and Venus")
        elongation_change_deg = num(elongation_change_deg, "elongation change", -180, 180)
    series = _series(neighbor_longitudes, body)
    beta, detail = _latitude(model, lon, site, reading)
    result = dict(body=body, direction=direction, witness=witness, jd_ut=jd,
                  ayana_sign=ayana_sign, ayana_deg=ayana, latitude_deg=beta, **detail)

    def finish(status, choices=()):
        # Never replace a failed direct inverse with a different observation.
        if body in INNER and status in ("AMBIGUOUS", "MOTION_CONFLICT", "LONGITUDE_OUT_OF_RANGE"):
            if elongation_change_deg is not None or (status == "AMBIGUOUS" and series is not None):
                result["recovery"] = _recover_motion(
                    model, body, day, sun, beta, direction, ayana, observed,
                    elongation_change_deg, series, status, choices)
            diagnostics.event("pata_rejected_or_ambiguous", body=body, status=status,
                              ayana_sign=ayana_sign, direct_candidates=len(choices),
                              bounds_exclude=result.get("elongation_range", {}).get("excluded_by_bounds"))

        diagnostics.event("pata_inverse", body=body, status=status, candidates=len(choices))
        return dict(result, status=status, candidates=list(choices))

    if beta is None:
        return finish("BELOW_HORIZON")
    trace = {}
    phases = [observed] if body == "Moon" else _phases(
        model, body, sun, model.ap(day, body), observed, trace)
    if trace:
        result["elongation_range"] = trace
    if not phases:
        return finish("LONGITUDE_OUT_OF_RANGE")
    candidates = [_candidate(model, body, day, sun, x, beta, direction, ayana, observed)
                  for x in phases]
    candidates = [x for x in candidates if x is not None]
    if not candidates:
        return finish("LATITUDE_OUT_OF_RANGE")
    if elongation_change_deg:
        matches = [x for x in candidates if x["elongation_change_deg"]*elongation_change_deg > 0]
        if not matches:
            return finish("MOTION_CONFLICT", candidates)
        candidates = matches
    return finish("UNIQUE" if len(candidates) == 1 else "AMBIGUOUS", candidates)
