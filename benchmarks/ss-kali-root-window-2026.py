#!/usr/bin/env python3
"""Trace source Kali epoch phases, true opposition roots, and IV shadow windows.

NASA values are reference predictions only. Source constants, epoch, original
workflow and observer-free scope are unchanged; no Swiss ephemeris is used.
"""
import argparse
import importlib.util
import json
import logging
from fractions import Fraction as Q
from pathlib import Path
from scipy.optimize import brentq
from ss_accuracy import diagnostics as diag, epoch_rules as ep, exact, r94_workflows as r
from ss_recovered import ss_source_eclipse_rules as iv, lunar_window

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('prior_workflow',ROOT/'benchmarks/ss-lunar-workflow-readings-2026.py')
prior=importlib.util.module_from_spec(spec);spec.loader.exec_module(prior)
node=prior.audit.node
W='UNVE_R94_DECLARED'
CORE=r.Core(W,manda_witness=W)


def wrap(x):return (x+180)%360-180


def source_state(jd):
    elapsed=jd-r.EPOCH; creation=ep.KALI_DAYS+elapsed
    phases={}
    for key,body in r.KEYS.items():
        rate=exact.mean_motion(body)['daily_motion_degrees']
        creation_value=(creation*rate)%360
        kali_value=(ep.KALI_DAYS*rate)%360
        reduced=(kali_value+elapsed*rate)%360
        if creation_value!=reduced:raise ArithmeticError('Kali and creation rational phases differ')
        phases[key]={'kali_phase_deg':float(kali_value),'elapsed_turns_floor':int((elapsed*rate)//360),
                     'current_mean_deg':float(reduced)}
    sun=CORE.corrected(jd,'Sun');moon=CORE.corrected(jd,'Moon')
    relative_mean=wrap(phases['Moon']['current_mean_deg']-phases['Sun']['current_mean_deg'])
    correction=moon['manda_deg']-sun['manda_deg']
    relative_true=wrap(moon['longitude_deg']-sun['longitude_deg'])
    if abs(wrap(relative_mean+correction-relative_true))>1e-8:raise ArithmeticError('phase decomposition mismatch')
    return {'jd_nominal':str(jd),'elapsed_civil_days_since_kali':str(elapsed),'phase_components':phases,
            'relative_mean_deg':relative_mean,'solar_manda_deg':sun['manda_deg'],
            'lunar_manda_deg':moon['manda_deg'],'relative_true_deg':relative_true,
            'identity_residual_deg':wrap(relative_mean+correction-relative_true)}


def row(name):
    event=node.EVENTS[name];reference=node.nasa.julian(event['at'])
    session=r.Session(str(reference-2),str(reference+2),W,manda_witness=W)
    roots=session.events('FULL_MOON')['events']
    if len(roots)!=1:raise RuntimeError('one source root required')
    root=roots[0]['jd']
    # Independently bracket wrapped true positions around the existing root.
    def residual(hours):
        t=root+Q(str(hours/24))
        return wrap(CORE.corrected(t,'Moon')['longitude_deg']-CORE.corrected(t,'Sun')['longitude_deg']-180)
    bracket_root=brentq(residual,-2,2,xtol=1e-10)
    if abs(bracket_root)>1e-5:raise ArithmeticError('source true-longitude root mismatch')
    window=r.lunar_window_audit(str(root),r.AXIS,latitude_witness=W,manda_witness=W,motion_mode='SS_II_47_49')
    result=window['window']
    def labels(offsets):return [node.nasa.iso(root+Q(str(h))/60) for h in offsets]
    contacts={'outer':labels(result['outer_contact_offsets_ghatika']),
              'inner_totality':labels(result['inner_totality_offsets_ghatika'])}
    nasa=node.EVENTS[name]
    out={'event':name,'source_opposition_nominal_ut':node.nasa.iso(root),
         'nasa_conjunction_ut':nasa['conjunction']+'Z',
         'source_minus_nasa_minutes':prior.audit.prior.contact.minute_difference(node.nasa.iso(root),nasa['conjunction']),
         'independent_root_minus_session_seconds':bracket_root*3600,
         'source_state_at_root':source_state(root),'shadow_window':window,
         'source_contact_labels_nominal_ut':contacts,
         'nasa_predicted_contacts_ut':prior.audit.prior.NASA_CONTACTS[name]}
    diag.event('audit.kali_phase_shadow',logging.DEBUG,audit=out)
    return out


def run(path):
    synthetic_lat=iv.linear_motion_latitude(168.22,0,13,.053)
    synthetic=lunar_window.search(32,78,720,synthetic_lat,half_window_ghatika=5)
    with diag.json_log(path,detail=True):
        with diag.trace('audit',stage='kali_phase_and_iv_shadow'):
            epoch=source_state(r.EPOCH)
            rows=[row(name) for name in ('march','august')]
    return {'status':'DISCREPANCIES_OPEN','kali_epoch':epoch,'events':rows,
        'synthetic_no_overlap_at_opposition':{
            'classification_at_opposition':iv.magnitude(32,78,synthetic_lat(0))['classification'],
            'legacy_fixed_point_first_status':iv.refine_durations(32,78,720,synthetic_lat)['external_first']['status'],
            'bounded_window':synthetic,
            'qualification':'Synthetic counterexample only, not evidence of a missed 2026 eclipse.'},
        'limitations':['NASA values are predicted rather than measured contacts.',
            'R94 nominal JD is compared to UT by convention, not independently validated.',
            'The bounded IV.20 search is sampled; off-grid tangencies and multiple minima can be missed.',
            'Source mean conjunction is not proof of a physical conjunction at the epoch.',
            'No observer, source constant, baseline file, NASA-initialized source state or Swiss ephemeris used.']}


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--log',required=True);args=p.parse_args()
    print(json.dumps(run(args.log),indent=2))
