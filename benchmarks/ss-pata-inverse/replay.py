"""Optional Swiss comparison. Only the comparator imports pyswisseph."""
import argparse
import json
from collections import Counter
from pathlib import Path

import numpy as np
from scipy.optimize import brentq
import swisseph as swe

from native_model import wrap
from ss_accuracy import exact
from ss_accuracy.birth_workflow import WitnessNative
from ss_accuracy.pata_inverse import EPOCH, BODIES, INNER, recover_pata

FLAGS = swe.FLG_SWIEPH | swe.FLG_TRUEPOS | swe.FLG_NONUT
SITE = (75+47/60, 23+10/60, 0)
CENTER = swe.julday(-1659, 1, 1, 0, swe.JUL_CAL)
DAYS = 2511 * exact.CIVIL / exact.LUNAR_MONTHS
WITNESS = "RANGANATHA_RECURRENCE"


def coordinates(jd, body, flags=0):
    pos, used = swe.calc_ut(jd, body, FLAGS | flags)
    if used & 7 != swe.FLG_SWIEPH:
        raise RuntimeError(f"Swiss file unavailable for body {body} at JD {jd}")
    return pos


def crossings(body):
    def latitude(t):
        return coordinates(t, body)[1]
    begin, end = CENTER-DAYS/2, CENTER+DAYS/2
    # Even the Moon takes more than ten days between successive crossings.
    times = np.r_[np.arange(begin, end, 1.), end]
    north = np.array([latitude(t) >= 0 for t in times])
    for i in np.flatnonzero(north[:-1] != north[1:]):
        t = brentq(latitude, times[i], times[i+1])
        if begin <= t < end:
            if latitude(t-1/86400)*latitude(t+1/86400) >= 0:
                raise ArithmeticError("unbracketed latitude crossing")
            yield t, bool(north[i+1])


def observation(body, t, ascending):
    name = BODIES[body-1]
    lon = coordinates(t, body)[0]
    eq = coordinates(t, body, swe.FLG_EQUATORIAL)
    az, alt, _ = swe.azalt(t, swe.EQU2HOR, SITE, 0., 0., eq[:3])
    args = dict(body=name, witness=WITNESS, time={"jd_ut": t},
                site=dict(latitude_deg=SITE[1], longitude_deg=SITE[0]),
                direction="ASCENDING" if ascending else "DESCENDING",
                longitude_deg=lon, reading=dict(altitude_deg=alt, azimuth_south_west_deg=az))
    if body != swe.MOON:
        args["sun_longitude_deg"] = coordinates(t, swe.SUN)[0]
    if name in INNER:
        def separation(jd):
            return coordinates(jd, body)[0]-coordinates(jd, swe.SUN)[0]
        args["elongation_change_deg"] = float(wrap(separation(t+.5)-separation(t-.5)))
    return args


def compare(body, sign, events):
    model = WitnessNative(WITNESS, sign)
    name = BODIES[body-1]
    counts = Counter()
    errors, transported = [], []
    center_node = model.mean_node(CENTER-EPOCH, name)
    for t, ascending, args in events:
        answer = recover_pata(ayana_sign=sign, **args)
        counts[answer["status"]] += 1
        if answer["status"] != "UNIQUE":
            continue
        candidate, = answer["candidates"]
        # Independent reference used only after the branch has been selected.
        origin = 0 if body == swe.MOON else swe.FLG_HELCTR
        reference = coordinates(t, body, origin)[0] - (0 if ascending else 180)
        errors.append(abs(wrap(candidate["node_tropical_deg"] - reference)))
        transported.append(wrap(candidate["node_sidereal_deg"] - model.mean_node(t-EPOCH, name)))
    if not errors:
        raise ArithmeticError("no usable events")
    estimate = (center_node + np.median(transported) + model.ayana(CENTER-EPOCH)) % 360
    return dict(statuses=dict(counts), crossing_mae_deg=round(float(np.mean(errors)), 6),
                central_tropical_median_deg=round(float(estimate), 6))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--ephe", required=True, type=Path)
    args = parser.parse_args()
    swe.set_ephe_path(str(args.ephe.resolve()))
    coordinates(CENTER, swe.MOON)
    results = {}
    for b, k in enumerate(BODIES, 1):
        events = [(t, up, observation(b, t, up)) for t, up in crossings(b)]
        results[k] = dict(crossings=len(events),
                          add=compare(b, 1, events), subtract=compare(b, -1, events))
    print(json.dumps(dict(swiss_version=swe.version, flags=FLAGS, center_jd_ut=CENTER,
                          days=DAYS, site_east_north_m=SITE, witness=WITNESS, bodies=results),
                     indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
