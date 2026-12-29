#!/usr/bin/env python3
"""Qualitative photographed-stage holdouts; no viewing location is used."""
import json
from datetime import datetime
from pathlib import Path

from ss_accuracy import observational_intersections as obs, r94_workflows

LEDGER = Path(__file__).resolve().parents[1] / 'research/ss-accuracy/2026_lunar_photographic_observations.json'
JANUARY_REFERENCE = dict(
    jd_nominal_ut='2461045.5', moon_minus_sun_deg=-158.46998144550827,
    moon_latitude_arcmin=171.94339546415767, latitude_direction='DESCENDING',
    source='Swiss Ephemeris computed reference, 2026-01-05; not a measurement',
    input_kind='EPHEMERIS_REFERENCE')


def julian_day(instant):
    d = datetime.fromisoformat(instant)
    seconds = d.hour*3600 + d.minute*60 + d.second + d.microsecond/1e6
    return str(d.toordinal() + 1721424.5 + seconds/86400)


def main():
    ledger = json.loads(LEDGER.read_text(encoding='utf-8'))
    rows = []
    for evidence in ledger['observations']:
        if evidence['id'] == 'MARCH_STARLING_TOTAL':
            times = [evidence['reported_time_utc_start'], evidence['reported_time_utc_end']]
        else:
            # The source says around 04:00. This range is an illustrative
            # sensitivity check, not an uncertainty supplied by the observer.
            times = ['2026-08-28T03:55:00', evidence['reported_time_utc'], '2026-08-28T04:05:00']
        cases = {}
        expected = ('TOTAL_UMBRAL_OVERLAP' if evidence['reported_stage'] == 'TOTAL'
                    else 'PARTIAL_OR_CONTAINED_OVERLAP')
        for name, anchor in (('kali_source', None), ('january_ephemeris_reference', JANUARY_REFERENCE)):
            model = obs.lunar_shadow_series([julian_day(t) for t in times], r94_workflows.AXIS, anchor=anchor)
            cases[name] = [dict(utc=time, separation_arcmin=row['planar_center_separation_arcmin'],
                                intersection=row['intersection_status'],
                                agrees_with_reported_stage=(row['intersection_status'] == expected))
                           for time, row in zip(times, model['instants'])]
        rows.append(dict(id=evidence['id'], source=evidence['source'], reported_stage=evidence['reported_stage'],
                         timing_limit=evidence['limitations'], reference_inputs_are_measurements=False,
                         locations_used=False, calculations=cases))
    print(json.dumps(dict(status='QUALITATIVE_HOLDOUT_ONLY', rows=rows), indent=2))


if __name__ == '__main__':
    main()
