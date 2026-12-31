#!/usr/bin/env python3
"""Bounded acceptance gate: source worked example and four NASA comparisons.

NASA is an external model/reference only; no constants or source states are
initialized from it. Fail closed on missing events, unaccounted classifications,
and undocumented worked-example outcomes.
"""
import argparse
from collections import Counter
import importlib.util
import json
import logging
from pathlib import Path
from ss_accuracy import burgess_1860, diagnostics as diag, r94_workflows as r

ROOT=Path(__file__).resolve().parents[1]
def load(name,path):
    s=importlib.util.spec_from_file_location(name,ROOT/path)
    m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
recorded=load('recorded_acceptance','benchmarks/ss-recorded-lunar-2024-2026.py')
frame=load('frame_acceptance','benchmarks/ss-node-frame-time-audit.py')
W=recorded.W
DATES=('2024-09-18','2025-03-14','2025-09-07','2026-08-28')

def run(log):
    fixture=json.loads(recorded.FIXTURE.read_text(encoding='utf8'))
    by_id={x['id']:x for x in fixture['events']}
    if any(d not in by_id for d in DATES):raise ValueError('missing external reference event')
    rows=[]
    with diag.json_log(log,detail=True):
      with diag.trace('acceptance.worked_example',stage='burgess_strict_and_conditional'):
        strict=burgess_1860.replay()
        conditional=burgess_1860.replay(boundary='PRINTED_DAY')
        counts=dict(Counter(s['status'] for s in conditional['stages']))
        if strict['status']!='BLOCKED_CALENDAR_CONFLICT':raise ValueError('worked-example conflict changed; review required')
        disagree=[x for x in conditional['stages'] if x['status']=='DISAGREES']
        if {x['quantity'] for x in disagree}!={'internal_first_half_duration','internal_last_half_duration'}:
            raise ValueError('worked-example stage outcomes changed; review required')
        diag.event('acceptance.worked_example.result',logging.INFO,strict_status=strict['status'],conditional_status=conditional['status'],stage_status_counts=counts)
      with diag.trace('acceptance.four_eclipses',stage='source_nasa_classifications'):
        for day in DATES:
            obs=by_id[day]
            result=recorded.event(obs)
            if result['comparison'] not in ('CLASSIFICATION_MATCH','CLASSIFICATION_DISAGREEMENT'):
                raise ValueError('unresolved or unaccounted eclipse classification')
            nasa_phase=frame.EVENTS[day][0]
            t=recorded.prior.julian(nasa_phase)
            found=r.Session(t-2,t+2,W,manda_witness=W).events('FULL_MOON')
            if found['status']!='COMPUTED' or len(found['events'])!=1:raise ValueError('expected exactly one source opposition')
            offset=float(found['events'][0]['jd']-t)*1440
            o=result['source_at_opposition']; minimum=result['source_at_minimum']
            row={'id':day,'nasa_classification':result['reference_classification'],
                 'nasa_eclipse_sheet':frame.EVENTS[day][2],
                 'nasa_opposition_ut':nasa_phase+'Z',
                 'source_opposition_nominal_ut_like':result['source_opposition_nominal_ut_like'],
                 'source_opposition_minus_nasa_minutes_conditional':offset,
                 'source_pata_at_source_opposition_deg':o['source_lunar_node_deg'],
                 'source_mandocca_at_source_opposition_deg':o['source_moon_mandocca_deg'],
                 'source_moon_minus_pata_at_source_opposition_deg':o['source_moon_minus_node_deg'],
                 'source_latitude_at_source_opposition_arcmin':o['source_lunar_latitude_arcmin'],
                 'source_minimum_nominal_ut_like':result['source_minimum_nominal_ut_like'],
                 'source_minimum_center_separation_arcmin':minimum['source_center_separation_arcmin'],
                 'source_minimum_outer_margin_arcmin':result['source_minimum_outer_margin_arcmin'],
                 'source_minimum_inner_margin_arcmin':result['source_minimum_inner_margin_arcmin'],
                 'source_classification_bounded_minimum':result['source_minimum_bounded_classification'],
                 'source_classical_modes':result['source_classical_modes'],
                 'comparison':result['comparison'],
                 'source_contact_search':result['source_contacts'],
                 'qualification':result['qualification']}
            diag.event('acceptance.eclipse.result',logging.INFO,event_id=day,reference=row['nasa_classification'],source=row['source_classification_bounded_minimum'],comparison=row['comparison'],pata_deg=row['source_pata_at_source_opposition_deg'],latitude_arcmin=row['source_latitude_at_source_opposition_arcmin'],phase_difference_minutes=offset,inner_margin_arcmin=row['source_minimum_inner_margin_arcmin'],outer_margin_arcmin=row['source_minimum_outer_margin_arcmin'])
            rows.append(row)
    matches=sum(x['comparison']=='CLASSIFICATION_MATCH' for x in rows)
    return {'gate_status':'NOT_ACCEPTED_FOR_FOUR_ECLIPSE_ACCURACY',
            'scope':'Four specified mismatched lunar eclipses; NASA records are external reference, not initialization.',
            'source_witness':W,'constants_changed':False,'baseline_changed':False,
            'historical_example':{'strict':strict,'conditional':conditional,'stage_counts':counts,
               'evidence':'Existing transcription and prior visual examination of 1935 reprint, not fresh manuscript collation or independent observed sky.'},
            'events':rows,'classification_match_count':matches,'classification_disagreement_count':len(rows)-matches,
            'issue_dispositions':[
              {'issue':'Computed source pipeline consistency','status':'VERIFIED_WITH_LIMITS','result':'Worked-example stage replay and phase/node arithmetic checks are internal; they do not certify sky accuracy.'},
              {'issue':'Burgess calendar mismatch','status':'INSUFFICIENT_EVIDENCE','result':'Literal 14-tithi input yields 1811982 and printed day is 1811981; reason unproven.'},
              {'issue':'Burgess printed inner duration','status':'SOURCE_ARITHMETIC_DISCREPANCY','result':'Prior visual reading reports 724 for square of 27m55s; correct square is 779.3403. Source code already squares it; no implementation repair established.'},
              {'issue':'Four eclipse classifications','status':'MODEL_REFERENCE_DIFFERENCE','result':'Four bounded source classifications disagree with NASA categories; physical cause is not uniquely identified.'},
              {'issue':'Historical frame and nominal UT','status':'INSUFFICIENT_EVIDENCE','result':'Common-frame assumption and absolute source clock not independently authenticated.'},
              {'issue':'Source implementation fixes','status':'NO_NEW_VERIFIED_FIX','result':'No code correction established by this acceptance run; do not fit reference data.'}],
            'limitations':['Source clock UT comparison conditional; independent physical reference frame and node definitions not reconciled.',
             'NASA eclipse sheets are model predictions; photographs support type where recorded, not contact timing.',
             'The four source minima use bounded plus/minus three-hour searches and may miss off-window minima or tangencies.',
             'Worked-example conditional stages share selected jyā and source functions; checks are not independent physical certification.',
             'All four outcomes are comparisons of model results, not proof of individual root causes.']}

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--log',required=True)
    print(json.dumps(run(p.parse_args().log),indent=2))
