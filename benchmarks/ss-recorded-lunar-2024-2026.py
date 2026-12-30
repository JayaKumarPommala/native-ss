#!/usr/bin/env python3
"""Check photographed lunar events with the unchanged source-only workflow.

NASA predictions select a two-day search window and serve as comparison only;
photos are qualitative evidence, not measured contacts or ephemeris inputs.
The documented March 2024 penumbral event is context, not a validated
penumbral prediction: this source module has no penumbra implementation.
"""
import argparse
import importlib.util
import json
import logging
from datetime import datetime
from pathlib import Path
from ss_accuracy import diagnostics as diag, r94_workflows as r

ROOT=Path(__file__).resolve().parents[1]
FIXTURE=ROOT/'research/ss-accuracy/RECORDED_LUNAR_ECLIPSES_2024_2026_INPUT.json'
spec=importlib.util.spec_from_file_location('prior_lunar',ROOT/'benchmarks/ss-nasa-eclipses-2026.py')
prior=importlib.util.module_from_spec(spec);spec.loader.exec_module(prior)
W='UNVE_R94_DECLARED'


def stage_name(stage):
    return {'NO_UMBRAL_OVERLAP':'NO_UMBRAL_OVERLAP','TOTAL_UMBRAL_OVERLAP':'TOTAL',
            'PARTIAL_OR_CONTAINED_OVERLAP':'PARTIAL_OR_CONTAINED',
            'EXTERNAL_TANGENCY':'EXTERNAL_TANGENCY'}.get(stage,'UNKNOWN')


def source_mode(t,traditional):
    options=dict(kind='lunar',latitude_witness=W,manda_witness=W)
    if traditional:options.update(lunar_motion_mode='SS_II_47_49',lunar_latitude_mode='SS_IV_FIXED_MOTION')
    result=r.eclipse_pipeline(str(t-2),str(t+2),r.AXIS,**options)['source_result']['source_streams']['lunar']
    events=result['events'];no=result['no_overlap_at_syzygy'];unresolved=result.get('unresolved',[])
    if len(events)+len(no)+len(unresolved)!=1:raise RuntimeError('expected one accounted source opposition')
    if events:
        x=events[0]
        return {'status':result['status'],'classification_at_opposition':x['classification'].upper(),
                'opposition_latitude_arcmin':x['middle_latitude_arcmin'],
                'moon_diameter_arcmin':x['moon_diameter_arcmin'],'umbra_diameter_arcmin':x['shadow']['diameter_arcmin'],
                'contacts_nominal_ut_like':{k:prior.iso(v) if v is not None else None for k,v in x['contacts'].items() if k in ('external_first','internal_first','internal_last','external_last')}}
    if no:
        return {'status':result['status'],'classification_at_opposition':'NO_UMBRAL_OVERLAP',
                'opposition_latitude_arcmin':no[0]['latitude_arcmin'],
                'qualification':'No overlap at opposition is not by itself a global exclusion.'}
    return {'status':result['status'],'classification_at_opposition':'UNRESOLVED',
            'qualification':'Source pipeline could not resolve the selected event.'}


def event(e):
    t=prior.julian(e['nasa_greatest_ut'])
    sess=r.Session(str(t-2),str(t+2),W,manda_witness=W)
    roots=sess.events('FULL_MOON')['events']
    if len(roots)!=1:raise RuntimeError('expected one source opposition')
    syzygy=roots[0]['jd'];core=sess.core
    opposition=prior.point(core,syzygy,'LUNAR')
    contacts=prior.lunar_contacts(core,syzygy)
    minimum_time=prior.julian(contacts['minimum_source_center_separation_utc_nominal'])
    minimum=prior.point(core,minimum_time,'LUNAR')
    for point,instant in ((opposition,syzygy),(minimum,minimum_time)):
        solar=core.corrected(instant,'Sun')
        point['source_sun_mandocca_deg']=solar['apsis_deg']
        point['source_sun_manda_deg']=solar['manda_deg']
        point['source_true_elongation_deg']=(point['source_moon_true_longitude_deg']-point['source_sun_true_longitude_deg'])%360
    outer=(minimum['source_moon_diameter_arcmin']+minimum['source_umbra_diameter_arcmin'])/2
    inner=(minimum['source_umbra_diameter_arcmin']-minimum['source_moon_diameter_arcmin'])/2
    stage=stage_name(minimum['source_planar_stage'])
    if e['reference_type']=='PENUMBRAL':comparison='PENUMBRAL_NOT_IMPLEMENTED'
    elif stage=='UNKNOWN' or stage=='EXTERNAL_TANGENCY':comparison='UNRESOLVED'
    elif (stage=='TOTAL' and e['reference_type']=='TOTAL') or (stage=='PARTIAL_OR_CONTAINED' and e['reference_type']=='PARTIAL'):
        comparison='CLASSIFICATION_MATCH'
    else:comparison='CLASSIFICATION_DISAGREEMENT'
    ref=datetime.fromisoformat(e['nasa_greatest_ut'])
    src=datetime.fromisoformat(contacts['minimum_source_center_separation_utc_nominal'].removesuffix('Z'))
    row={'id':e['id'],'evidence_status':e['evidence_status'],'observed_record':e['observed_record'],
         'reference_classification':e['reference_type'],'nasa_predicted_greatest_ut':e['nasa_greatest_ut']+'Z',
         'source_opposition_nominal_ut_like':prior.iso(syzygy),
         'source_minimum_nominal_ut_like':contacts['minimum_source_center_separation_utc_nominal'],
         'source_minimum_minus_nasa_greatest_minutes':(src-ref).total_seconds()/60,
         'source_at_opposition':opposition,'source_at_minimum':minimum,
         'source_minimum_outer_margin_arcmin':minimum['source_center_separation_arcmin']-outer,
         'source_minimum_inner_margin_arcmin':minimum['source_center_separation_arcmin']-inner,
         'source_minimum_bounded_classification':stage,'source_contacts':contacts,
         'source_classical_modes':{'derivative_recomputed':source_mode(t,False),
                                   'ss_ii_47_49_iv_14_15':source_mode(t,True)},
         'comparison':comparison,
         'qualification':'Source ±4h contacts and ±3h minimum search are bounded and can miss tangencies. Source nominal labels are compared with NASA UT by convention; NASA greatest times are predictions. Photo evidence does not independently time contacts.'}
    diag.event('recorded_lunar.event',logging.DEBUG,event_id=e['id'],reference=e['reference_type'],
               source=stage,comparison=comparison,source_moon_deg=opposition['source_moon_true_longitude_deg'],
               source_node_deg=opposition['source_lunar_node_deg'],
               source_moon_minus_node_deg=opposition['source_moon_minus_node_deg'],
               source_mandocca_deg=opposition['source_moon_mandocca_deg'],
               source_manda_deg=opposition['source_moon_manda_deg'],
               source_sun_mandocca_deg=opposition['source_sun_mandocca_deg'],
               source_sun_manda_deg=opposition['source_sun_manda_deg'],
               source_true_elongation_deg=opposition['source_true_elongation_deg'],
               latitude_arcmin=opposition['source_lunar_latitude_arcmin'],
               outer_margin_arcmin=row['source_minimum_outer_margin_arcmin'],inner_margin_arcmin=row['source_minimum_inner_margin_arcmin'])
    return row


def run(path):
    fixture=json.loads(FIXTURE.read_text(encoding='utf8'))
    with diag.json_log(path,detail=True):
        with diag.trace('recorded_lunar.audit',stage='2024_2026'):
            rows=[event(x) for x in fixture['events']]
    return {'status':'DISCREPANCIES_UNRESOLVED','source_witness':W,'source_text':fixture['source_text'],
            'events':rows,'source_fixture':str(FIXTURE.relative_to(ROOT)),
            'qualifications':['Five photographic records support event classification; their exposed pages do not provide independently measured contact times.',
               'March 2024 is catalog-only context and penumbral behavior is not implemented; no invented source rule is added.',
               'NASA predictions only select event windows and provide reference times; they do not initialize source positions or adjust constants.',
               'Nominal source timestamps are not independently certified UT; frames and umbral conventions differ.',
               'No Swiss data, observer site, source epoch, baseline or SS constant is changed.']}

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--log',required=True)
    print(json.dumps(run(p.parse_args().log),indent=2))
