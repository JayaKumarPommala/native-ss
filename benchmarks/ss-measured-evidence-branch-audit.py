#!/usr/bin/env python3
"""Measured crater evidence and independently sourced branch audit.

Crater events are never converted into lunar-limb contacts or geocentric
latitude. NASA's 2023 Saros branch and geometry are model-reference evidence.
"""
import argparse
import importlib.util
import json
from datetime import date,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('existing_pilot',ROOT/'benchmarks/ss-observation-four-holdout.py')
pilot=importlib.util.module_from_spec(spec);spec.loader.exec_module(pilot)
MEASURED=ROOT/'research/ss-accuracy/MEASURED_CRATER_2022_TESKE.json'
BRANCH_URL='https://eclipse.gsfc.nasa.gov/LEsaros/LEsaros146.html'

def validate_craters(x):
    if x['evidence_type']!='DIRECT_OBSERVED_CRATER_SHADOW_TIMINGS':raise ValueError('crater evidence type required')
    date.fromisoformat(x['event_date'])
    if date.fromisoformat(x['event_date'])>=date(2024,9,18):raise ValueError('observation must precede all four events')
    for group in ('measured_entries','measured_exits'):
        seen=set()
        for row in x[group]:
            if set(row)!={'feature','time_ut'} or not row['feature'] or row['feature'] in seen:raise ValueError('invalid crater entry')
            seen.add(row['feature']);time.fromisoformat(row['time_ut'])
    return {'entries':len(x['measured_entries']),'exits':len(x['measured_exits']),
            'usable_as_initializer':False,
            'reason':'Lunar crater shadow crossings do not supply whole-limb contacts or signed geocentric latitude, Sun–Moon longitude and direction.'}

def run(log):
    x=json.loads(MEASURED.read_text(encoding='utf8'))
    evidence=validate_craters(x)
    ref=pilot.plain(pilot.run(log))
    if not ref['anchor_precedes_all_holdouts'] or ref['anchor_type']!='EPHEMERIS_REFERENCE_NOT_A_MEASUREMENT':raise ValueError('reference pilot provenance changed')
    cases={z['branch']:z for z in ref['cases']}
    if set(cases)!={'ASCENDING','DESCENDING'}:raise ValueError('branch controls missing')
    # NASA 2023 eclipse sheet reports series 146; NASA Saros catalog says all
    # 146 members are ascending. This is a reference-model identification,
    # selected without inspecting holdout outcomes, not a measured SS branch.
    selected=cases['ASCENDING']
    differences=[y['source_opposition_minus_nasa_minutes_conditional'] for y in selected['results']]
    spread=max(differences)-min(differences)
    return {'status':'MEASURED_CRATERS_RETRIEVED_INITIALIZATION_INSUFFICIENT_TIMING_UNRESOLVED',
       'measured_evidence':{'source':x['source'],'event_date':x['event_date'],'type':x['evidence_type'],
          'counts':evidence,'register':str(MEASURED.relative_to(ROOT)),
          'uncertainty':x['uncertainty'],'time_scale':x['time_scale'],'used_to_initialize':False},
       'reference_branch':{'branch':'ASCENDING','source':BRANCH_URL,'event_saros_number':146,
          'basis':'NASA 2023 sheet and NASA Saros 146 catalog identify the reference branch without using holdout classifications; this cross-check was not preregistered and the pilot outcomes were already known.',
          'qualification':'Reference-model branch only; physical SS-to-reference frame and observational branch are not independently certified.'},
       'reference_input_kind':ref['anchor_type'],'conditional_selected_results':selected['results'],
       'conditional_classification_agreements':selected['classification_agreements'],
       'alternative_descending_agreements':cases['DESCENDING']['classification_agreements'],
       'timing':{'signed_source_minus_nasa_minutes':differences,
          'spread_minutes':spread,'minimum_possible_maximum_error_for_one_uniform_label_shift_minutes':spread/2,
          'qualification':'Algebraic bound on a single uniform shift of existing timestamps; not a correction, a fit, or a bound on more general clock or model changes.'},
       'constants_changed':False,'baseline_changed':False,
       'limitations':['The independent crater report is measured, but does not provide an admissible geocentric anchor.',
          'NASA 2023 and NASA 2024–2026 eclipse sheets are modeled and not independent measurements.',
          'Four windows were selected around NASA events; this is not a blind search.',
          'Reference physical plane and nominal SS-to-UT mapping remain unverified.',
          'No constants, baseline, bījas, or event-specific fitting were used.']}

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--log',required=True)
    print(json.dumps(run(p.parse_args().log),indent=2))
