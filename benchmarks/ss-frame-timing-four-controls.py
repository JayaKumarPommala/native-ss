#!/usr/bin/env python3
"""Four finite SS-source timing controls, conditioned on a guarded reference.

No NASA value modifies source constants or epoch. Source-state initialization
is a declared reference-model input, not an independent historical measurement.
"""
import argparse
import copy
import importlib.util
import json
import logging
from fractions import Fraction
from pathlib import Path
from ss_accuracy import diagnostics as diag, eclipse_intersections as ei, observation_frame_v2 as guard
from ss_accuracy import observational_intersections as obs, r94_workflows as r
ROOT=Path(__file__).resolve().parents[1]
s=importlib.util.spec_from_file_location('old',ROOT/'benchmarks/ss-frame-guard-four-eclipses.py')
old=importlib.util.module_from_spec(s);s.loader.exec_module(old)
W=(('RANGANATHA_RECURRENCE','UNVE_R94_DECLARED'),('GRETIL_NUMBER_WORDS','V4_DECLARED'))

def wrap(x):return (x+180)%360-180

def run(log_path):
    fixture=json.loads(old.prior.FIXTURE.read_text(encoding='utf8'))
    template=json.loads((ROOT/'examples/ss_reference_lunar_holdouts_v2.json').read_text())['arguments']
    choices=[('asc_ranganatha','ASCENDING',*W[0]),('desc_ranganatha','DESCENDING',*W[0]),('asc_gretil','ASCENDING',*W[1])]
    results={}
    with diag.json_log(log_path,detail=True):
      for label,branch,witness,manda in choices:
        args=copy.deepcopy(template);args['anchor']['latitude_direction']=branch;args['witness']=witness;args['manda_witness']=manda
        with diag.trace('eclipse.four_timing.controls',stage=label):
            guarded=guard.predict_lunar_holdouts(**args)
            if guarded['status']!='COMPUTED':raise ValueError('frame guard did not permit source test')
            out=guarded['result'];init=out['initialization']
            core=obs._AnchoredCore(ei.WITNESSES[witness],init['moon_mean_phase_offset_deg'],init['lunar_node_phase_offset_deg'],manda_witness=manda)
            rows=[]
            for event,ref in zip(out['events'],fixture['holdouts']):
                if event['status']!='COMPUTED':raise ValueError('bounded event not computed')
                t=old.prior.prior.julian(ref['nasa_opposition_ut'])
                state=core.reduced(t);sun=core.corrected(t,'Sun');moon=core.corrected(t,'Moon')
                mean=wrap(state['Moon']-state['Sun']-180)
                phase=wrap(moon['longitude_deg']-sun['longitude_deg']-180)
                reconstructed=wrap(mean+moon['manda_deg']-sun['manda_deg'])
                if abs(wrap(phase-reconstructed))>1e-8:raise ArithmeticError('source phase components inconsistent')
                ayana=core.ayana(t)
                if abs(wrap((moon['longitude_deg']+ayana)-(sun['longitude_deg']+ayana)-180-phase))>1e-8:
                    raise ArithmeticError('common reference origin did not cancel')
                dt={'2024-09-18':74,'2025-03-14':75,'2025-09-07':75,'2026-08-28':75}[event['id']]
                def phase_at(x):return wrap(core.corrected(x,'Moon')['longitude_deg']-core.corrected(x,'Sun')['longitude_deg']-180)
                phases=[abs(wrap(phase_at(t+Fraction(sign*dt,86400))-phase))*60 for sign in (-1,1)]
                item={'id':event['id'],'nasa_opposition_ut':ref['nasa_opposition_ut']+'Z',
                      'source_opposition_nominal_ut_like':old.prior.prior.iso(event['opposition_nominal_jd']),
                      'source_minus_nasa_minutes_conditional':float(event['opposition_nominal_jd']-t)*1440,
                      'source_mean_phase_minus_180_deg':mean,'source_lunar_manda_deg':moon['manda_deg'],
                      'source_solar_manda_deg':sun['manda_deg'],'source_true_phase_minus_180_deg':phase,
                      'source_ayana_deg':ayana,'source_pata_deg':state['Rahu'],
                      'max_source_phase_change_arcmin_under_plus_minus_sheet_delta_t':max(phases),
                      'sheet_delta_t_seconds':dt,'source_classification':event['classification_bounded_minimum']}
                diag.event('eclipse.four_timing.components',logging.DEBUG,case=label,comparison=item);rows.append(item)
            results[label]={'moon_mean_offset_deg':init['moon_mean_phase_offset_deg'],
                            'node_offset_deg':init['lunar_node_phase_offset_deg'],'events':rows}
    spread=[]
    for a,b,c in zip(results['asc_ranganatha']['events'],results['desc_ranganatha']['events'],results['asc_gretil']['events']):
        if a['id']!=b['id'] or a['id']!=c['id']:raise ValueError('event order mismatch')
        spread.append({'id':a['id'],
          'branch_timing_difference_seconds':(b['source_minus_nasa_minutes_conditional']-a['source_minus_nasa_minutes_conditional'])*60,
          'witness_timing_difference_seconds':(c['source_minus_nasa_minutes_conditional']-a['source_minus_nasa_minutes_conditional'])*60})
    return {'status':'TIMING_AND_HISTORICAL_FRAME_UNRESOLVED','source_constants_changed':False,'baseline_changed':False,
        'source_anchor':'NASA 2023 modeled Sun/Moon coordinates; source frame, branch and nominal clock conditional',
        'controls':'Two source-table witnesses and both node branches, independently initialized from the same reference anchor; NASA used only for comparison.',
        'reference_frame_rule':'A common additive ayana zero cancels in source Moon-minus-Sun angle; this does not verify physical plane alignment.',
        'sensitivity':'NASA sheet Delta T is used as a plus/minus source-time sensitivity interval, not as an SS-to-UT conversion.',
        'cases':results,'control_differences':spread,
        'limitations':['Reference input and NASA eclipse values are related model products, not independently measured observations.',
          'The 2023 trial plane is solar-aligned by construction and has not been authenticated as the SS plane.',
          'Different node branches need not describe the same physical sky, and exact state offsets do not certify an epoch.',
          'One caller-declared uncertainty and fixed source jyā witnesses do not account for observational or text uncertainties.',
          'Source comparison at NASA predicted opposition assumes frame and nominal clock compatibility; shared-source internal checks do not establish physical accuracy.']}

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--log',required=True)
    print(json.dumps(run(p.parse_args().log),indent=2))
