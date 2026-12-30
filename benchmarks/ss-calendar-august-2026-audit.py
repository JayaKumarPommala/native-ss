#!/usr/bin/env python3
"""Trace Burgess mean/true calendar boundaries and August 2026 SS rules.

NASA is a post-hoc predicted reference, never an initializer.  No constants,
source epoch, observer locations, or baseline are changed.
"""
import argparse
import importlib.util
import json
from pathlib import Path
from ss_accuracy import burgess_1860

ROOT=Path(__file__).resolve().parents[1]

def load(name,path):
    spec=importlib.util.spec_from_file_location(name,ROOT/path)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    return module

replay=load('burgess_replay_audit','benchmarks/ss-burgess-1860-nasa-2026.py')
node=load('node_phase_audit','benchmarks/ss-kali-node-phase-2026.py')
workflow=load('workflow_audit','benchmarks/ss-lunar-workflow-readings-2026.py')

def run(log_prefix):
    full=replay.run(str(log_prefix)+'-replay.jsonl')
    crossings=node.run(str(log_prefix)+'-node.jsonl')
    source=workflow.run()
    aug=next(row for row in full['nasa_2026_events'] if row['id']=='2026-08-28-lunar')
    p=aug['source_at_syzygy']
    threshold=(p['source_umbra_diameter_arcmin']-p['source_moon_diameter_arcmin'])/2
    return {'status':'CALENDAR_CAUSE_AND_FALSE_TOTALITY_UNRESOLVED',
       'calendar':full['burgess_strict']['calendar'],
       'washington_midnight_days_after_ujjain':float(burgess_1860.MERIDIAN_SIDEREAL_DAYS*burgess_1860.SIDEREAL_TO_CIVIL),
       'nasa_2026_reference':full['nasa_2026_reference'],'nasa_2026_events':full['nasa_2026_events'],
       'august_source_containment':{'inner_threshold_arcmin':threshold,
           'source_latitude_abs_arcmin':abs(p['source_lunar_latitude_arcmin']),
           'margin_at_source_opposition_arcmin':threshold-abs(p['source_lunar_latitude_arcmin']),
           'qualification':'Diagnostic at source opposition only; a hypothetical margin is not a source correction or a global no-totality certificate.'},
       'august_node_interval':crossings['august_interval'],
       'node_reference_provenance':crossings['reference_provenance'],
       'source_workflow_readings':source['scenarios'],
       'qualifications':['The true local tithi and mean-count calendar are distinct; the printed discrepancy is not automatically corrected.',
          'NASA and cached node entries are model predictions, not observations; source clock is nominal and reference planes are not certified identical.',
          'Selected source readings change speeds and contacts, not the source phase root. No Swiss data, fitted correction, NASA initialization or changed constant is used.']}

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--log-prefix',required=True)
    print(json.dumps(run(p.parse_args().log_prefix),indent=2))
