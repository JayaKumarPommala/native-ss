"""Conditional inversion of SS II.28, II.56–58 and III.9–24 near a node.

All observed longitudes are tropical. No ephemeris, fitting or phase updates.
The observation must identify the ascending or descending half of the orbit.
"""
import math

import numpy as np
from scipy.optimize import brentq, minimize_scalar

from native_model import RATE, SP, wrap
from . import diagnostics, epoch_rules, planet_rules, ss_only
from .birth_workflow import WitnessNative, num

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


def _phases(model, body, sun, ap, observed):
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
    if abs(target) > 90:
        return []
    for x in turns:
        if abs(elong(x)-target) <= TOL:
            return [x]
    if (elong(lo)-target)*(elong(hi)-target) > 0:
        return []
    return [brentq(residual, lo, hi, xtol=1e-11),
            brentq(residual, hi, lo+360, xtol=1e-11) % 360]


def _motion(model, body, day, sun, phase):
    """Signed change in planet minus Sun over a centered civil day."""
    def separation(dt):
        mean = sun + dt*RATE["Sun"]
        solar = mean + model.mcor(model.ap(day+dt, "Sun")-mean, "Sun")
        c = phase + dt*RATE[body+"S"]
        return model.planet_from_phases(body, mean, model.ap(day+dt, body), c) - solar
    return float(wrap(separation(.5)-separation(-.5)))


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
            motion = _motion(model, body, day, sun, phase)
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


def recover_pata(*, body, witness, ayana_sign, site, time, longitude_deg, reading,
                 direction, sun_longitude_deg=None, elongation_change_deg=None):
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
    beta, detail = _latitude(model, lon, site, reading)
    result = dict(body=body, direction=direction, witness=witness, jd_ut=jd,
                  ayana_sign=ayana_sign, ayana_deg=ayana, latitude_deg=beta, **detail)

    def finish(status, choices=()):
        diagnostics.event("pata_inverse", body=body, status=status, candidates=len(choices))
        return dict(result, status=status, candidates=list(choices))

    if beta is None:
        return finish("BELOW_HORIZON")
    phases = [observed] if body == "Moon" else _phases(
        model, body, sun, model.ap(day, body), observed)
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
