#!/usr/bin/env python3
"""Guard the 2023 reference projection and rerun four SS-source holdouts.

Reference vectors are model-predicted NASA quantities. The zero check is
necessary only; it does not authenticate a common historic SS reference plane.
"""
import argparse
import importlib.util
import json
import math
from fractions import Fraction
from pathlib import Path
from ss_accuracy import diagnostics as diag, exact, observation_frame_v2 as guard, r94_workflows as r
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('prior_observation',ROOT/'benchmarks/ss-observation-four-holdout.py')
prior=importlib.util.module_from_spec(spec);spec.loader.exec_module(prior)

def vector(row):
    a=math.radians(row['ra_deg']);d=math.radians(row['dec_deg'])
    return [math.cos(d)*math.cos(a),math.cos(d)*math.sin(a),math.sin(d)]
def project(v,tilt):
    x,y,z=v;a=math.radians(tilt)
    return [x,y*math.cos(a)+z*math.sin(a),-y*math.sin(a)+z*math.cos(a)]
def angular(v):return math.degrees(math.atan2(v[1],v[0]))%360,math.degrees(math.asin(v[2]))*60

def run(path):
    f=json.loads(prior.FIXTURE.read_text(encoding='utf8'))
    template=json.loads((ROOT/'examples/ss_reference_lunar_holdouts.json').read_text(encoding='utf8'))['arguments']
    trial=prior.reference_plane(f['reference_sun'],f['reference_moon'])
    sun,moon=vector(f['reference_sun']),vector(f['reference_moon'])
    # SS selected table's angle is used only to define the reference-side
    # sensitivity projection. No SS source constant or formula is changed.
    table_tilt=float(exact.inverse_sine_jya(1397,'UNVE_R94_DECLARED')['principal_arc_degrees'])
    s24=angular(project(sun,table_tilt));m24=angular(project(moon,table_tilt))
    phase24=(m24[0]-s24[0]+180)%360-180
    anti=[-x for x in sun]
    cross=[moon[1]*anti[2]-moon[2]*anti[1],moon[2]*anti[0]-moon[0]*anti[2],moon[0]*anti[1]-moon[1]*anti[0]]
    separation=math.degrees(math.atan2(math.sqrt(sum(x*x for x in cross)),sum(a*b for a,b in zip(moon,anti))))*60
    def request(label,phase,beta,sunbeta):
        anchor=dict(template['anchor']);anchor.update(moon_minus_sun_deg=phase,moon_latitude_arcmin=beta,latitude_direction='ASCENDING')
        metadata=dict(template['metadata']);metadata['frame_convention']=label
        frame={'jd_nominal_ut':anchor['jd_nominal_ut'],'coordinate_frame':label,
               'sun_latitude_arcmin':sunbeta,'sun_latitude_uncertainty_arcmin':0.05,
               'source':f['source'],'input_kind':'EPHEMERIS_REFERENCE'}
        return dict(axis=r.AXIS,anchor=anchor,metadata=metadata,windows=template['windows'],reference_frame=frame)
    # 0.05 arcminute is an explicitly assumed engineering demonstration bound,
    # not a measured uncertainty or source constant.
    with diag.json_log(path,detail=True):
        with diag.trace('eclipse.frame_guard.audit',stage='trial_sun_aligned_plane'):
            a=guard.predict_lunar_holdouts(**request('REFERENCE_SUN_ALIGNED_ASSUMED_SS_PLANE',trial['moon_minus_sun_deg'],trial['moon_latitude_arcmin'],trial['sun_latitude_arcmin']))
        with diag.trace('eclipse.frame_guard.audit',stage='table_tilt_reference_plane'):
            b=guard.predict_lunar_holdouts(**request('REFERENCE_24_DEGREE_UNMATCHED_PLANE',phase24,m24[1],s24[1]))
    if a['status']!='COMPUTED' or b['status']!='FRAME_INCONSISTENT':raise ArithmeticError('frame checks unexpected')
    rows=[]
    for ev,target in zip(a['result']['events'],f['holdouts']):
        if ev['status']!='COMPUTED':raise ValueError('bounded eclipse minimum unresolved')
        cls=ev['classification_bounded_minimum']
        mapped={'TOTAL_UMBRAL_OVERLAP':'TOTAL','PARTIAL_OR_CONTAINED_OVERLAP':'PARTIAL','NO_UMBRAL_OVERLAP':'NO_UMBRAL_OVERLAP'}.get(cls,'UNRESOLVED')
        if cls=='PARTIAL_OR_CONTAINED_OVERLAP' and ev['umbra_diameter_arcmin']<ev['moon_diameter_arcmin']:mapped='UNRESOLVED'
        ref=prior.prior.julian(target['nasa_opposition_ut'])
        rows.append({'id':ev['id'],'nasa_type':target['nasa_reference_classification'],
                     'source_classification':cls,'conditional_category_match':mapped==target['nasa_reference_classification'],
                     'source_opposition_nominal_ut_like':prior.prior.iso(ev['opposition_nominal_jd']),
                     'source_minus_nasa_opposition_minutes':float(ev['opposition_nominal_jd']-ref)*1440,
                     'source_pata_deg':ev['pata_deg'],'source_latitude_arcmin':ev['latitude_at_opposition_arcmin']})
    return {'status':'INCONSISTENT_FRAME_REJECTED_COMPATIBLE_TRIAL_CONDITIONAL',
            'guard_profile':guard.PROFILE,'reference_input_kind':'NASA_MODEL_NOT_MEASUREMENT',
            'reference_epoch':f['reference_time_ut']+'Z','branch':'ASCENDING_NASA_SAROS_REFERENCE',
            'assumed_uncertainty_arcmin':0.05,'source_constants_changed':False,'baseline_changed':False,
            'guarded_reference_projection':trial,'guarded_solar_check':a['frame_check'],
            'ss_table_tilt_reference_projection':{'tilt_deg':table_tilt,'sun_latitude_arcmin':s24[1],
                 'moon_latitude_arcmin':m24[1],'moon_minus_sun_deg':phase24,'sun_plus_moon_latitude_arcmin':s24[1]+m24[1]},
            'ss_table_tilt_result':b,'physical_reference_moon_antisun_separation_arcmin':separation,
            'four_eclipses':rows,'classification_matches':sum(x['conditional_category_match'] for x in rows),
            'limitations':['Solar beta is zero by construction in the chosen trial plane; it does not prove that this plane is the SS ecliptic.',
               '0.05 arcminute is an assumed engineering bound, not a measured or propagated uncertainty.',
               'NASA 2023 reference coordinates and four NASA test outcomes are computed related products, not independent observations.',
               'The four event windows were selected around NASA events; this is not an unbiased search.',
               'Nominal source clock assumed UT-like; NASA reference epoch and branch do not certify source physical frame.',
               'V1 legacy API remains callable but explicitly reports its frame check was not performed.']}

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--log',required=True)
    print(json.dumps(run(p.parse_args().log),indent=2))
