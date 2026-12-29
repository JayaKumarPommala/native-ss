#!/usr/bin/env python3
"""Compare reported lunar eclipse stages with SS planar shadow intersections.

Contact roots are computed MODEL results, not measured contact times.
"""
import json
from datetime import datetime, timedelta
from scipy.optimize import brentq
from ss_accuracy import observational_intersections as obs, r94_workflows

BASE = datetime(2026, 8, 28)
JANUARY_REFERENCE = dict(
    jd_nominal_ut='2461045.5', moon_minus_sun_deg=-158.46998144550827,
    moon_latitude_arcmin=171.94339546415767, latitude_direction='DESCENDING',
    source='Swiss Ephemeris computed reference, 2026-01-05; not a measurement',
    input_kind='EPHEMERIS_REFERENCE')


def jd(hour):
    return str(BASE.toordinal() + 1721424.5 + hour / 24)


def at(hour, anchor):
    row = obs.lunar_shadow_series([jd(hour)], r94_workflows.AXIS, anchor=anchor)['instants'][0]
    margin = row['planar_center_separation_arcmin'] - (row['lunar_diameter_arcmin'] + row['umbra_diameter_arcmin']) / 2
    return row, margin


def evaluate(anchor):
    # Fixed 5-minute sampling brackets only; does not prove absence of tangencies.
    samples = [i / 12 for i in range(97)]
    margins = [at(t, anchor)[1] for t in samples]
    roots = []
    for lo, hi, a, b in zip(samples, samples[1:], margins, margins[1:]):
        if a * b < 0:
            root = brentq(lambda x: at(x, anchor)[1], lo, hi, xtol=1e-7)
            roots.append(dict(utc=(BASE + timedelta(hours=root)).isoformat(timespec='seconds'),
                              kind='INGRESS' if a > 0 else 'EGRESS'))
    rows = []
    for hour in (2 + 37/60, 4 + 40/60):
        row, margin = at(hour, anchor)
        rows.append(dict(utc=(BASE + timedelta(hours=hour)).isoformat(timespec='minutes'),
                         observed_stage='PARTIAL', model_stage=row['intersection_status'],
                         model_contact_margin_arcmin=margin,
                         matches=row['intersection_status'] == 'PARTIAL_OR_CONTAINED_OVERLAP'))
    return dict(computed_model_contacts_utc=roots, observed_photo_checks=rows)


def main():
    print(json.dumps(dict(
        source='https://www.pvamu.edu/pvso/cosmic-corner/total-lunar-eclipse-1/',
        qualification='Reported photo times and stages are qualitative. Contact roots are model calculations; no clock accuracy, optical contact uncertainty, or measured geocentric state is supplied.',
        sampling='Five-minute root brackets over 00:00–08:00 UT; tangencies may be missed.',
        no_observer_locations=True,
        kali_source=evaluate(None), january_ephemeris_reference=evaluate(JANUARY_REFERENCE)), indent=2))

if __name__ == '__main__':
    main()
