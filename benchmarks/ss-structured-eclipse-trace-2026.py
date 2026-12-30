#!/usr/bin/env python3
"""Trace native and reference-initialized 2026 SS eclipse diagnostics.

Logs contain derived event times and angles. NASA fixtures are published model
predictions, not measurements. A new log is required; existing files are never
truncated. No observer, external ephemeris library, or SS constant is changed.
"""
import argparse
import importlib.util
import json
import logging
from pathlib import Path
from ss_accuracy import diagnostics as diag

ROOT=Path(__file__).resolve().parents[1]

def load(name,path):
    spec=importlib.util.spec_from_file_location(name,ROOT/path)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    return module

nasa=load('nasa_eclipse','benchmarks/ss-nasa-eclipses-2026.py')
branch=load('nasa_branch','benchmarks/ss-nasa-node-branch-2026.py')


def run(log_path):
    fixture=json.loads(nasa.FIXTURES.read_text(encoding='utf8'))
    with diag.json_log(log_path,detail=True):
        with diag.trace('audit',scenario='native_kali',reference='NASA_PREDICTION',stage='calculation') as info:
            native=nasa.run(fixture['events'],'UNVE_R94_DECLARED')
            info.update(event_count=len(native),stage='complete')
        with diag.trace('audit',scenario='reference_initialized_march',reference='NASA_PREDICTION',stage='calculation') as info:
            anchored=branch.run()
            for name in ('march','august'):
                row=anchored['source_results'][name];p=row['source_at_nasa_greatest'];contacts=row['contacts']
                diag.event('nasa.reference_initialized_comparison',logging.DEBUG,event_id=name,
                    nasa_reference='PREDICTION_NOT_MEASUREMENT',source_planar_stage=p['source_planar_stage'],
                    source_longitude_offset_arcmin=p['source_longitudinal_offset_arcmin'],
                    source_latitude_arcmin=p['source_lunar_latitude_arcmin'],
                    source_moon_diameter_arcmin=p['source_moon_diameter_arcmin'],
                    source_umbra_diameter_arcmin=p['source_umbra_diameter_arcmin'],
                    outer_contacts=len(contacts['outer_umbral']),inner_contacts=len(contacts['inner_totality']))
            info.update(event_count=2,stage='complete')
    return {'status':'TRACE_COMPLETED','log_path':str(log_path),
        'native_source_events':len(native),
        'native_august_inner_contacts':len(next(e for e in native if e['id']=='2026-08-28-lunar')['source_lunar_contacts']['inner_totality']),
        'reference_initialized_august_inner_contacts':len(anchored['source_results']['august']['contacts']['inner_totality']),
        'reference_initialized_august_opposition_nominal_ut':anchored['source_results']['august']['source_opposition_nominal_ut'],
        'reference_initialized_august_outer_contacts':anchored['source_results']['august']['contacts']['outer_umbral'],
        'qualification':'Native source and separately March-initialized source are different scenarios. NASA is a model prediction; no independent accuracy certification.'}

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--log',required=True,help='New JSONL log path; file must not exist')
    args=parser.parse_args()
    print(json.dumps(run(args.log),indent=2))
