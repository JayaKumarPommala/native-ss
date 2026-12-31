#!/usr/bin/env python3
"""Pre-2024 NASA model-input pilot for opt-in SS holdout workflow.

Reference-plane preprocessing is an explicit modern vector operation on
NASA's reference coordinates, NOT a claimed SS text formula or a measured
observation. Both latitude branches are retained and no holdout result is
used to choose or change the anchor.
"""
import argparse
import importlib.util
import json
import logging
import math
from pathlib import Path
from fractions import Fraction
from ss_accuracy import diagnostics as diag, observation_holdout as holdout, r94_workflows as r
ROOT=Path(__file__).resolve().parents[1]
FIXTURE=ROOT/'research/ss-accuracy/NASA_2023_REFERENCE_INITIALIZATION.json'
spec=importlib.util.spec_from_file_location('nasa_time',ROOT/'benchmarks/ss-nasa-eclipses-2026.py')
prior=importlib.util.module_from_spec(spec);spec.loader.exec_module(prior)

def reference_plane(sun,moon):
    """Equatorial x-axis plus reference Sun define a trial plane.

    This fixes its normal but is ill-conditioned close to the equinox; it does
    not establish the historical SS frame. RA/dec data must use compatible axes.
    """
    def vec(x):
        a=math.radians(x['ra_deg']);d=math.radians(x['dec_deg'])
        return [math.cos(d)*math.cos(a),math.cos(d)*math.sin(a),math.sin(d)]
    s,m=vec(sun),vec(moon)
    if math.hypot(s[1],s[2])<1e-3:raise ValueError('trial plane indeterminate near axis')
    tilt=math.atan2(s[2],s[1])
    # A normal has no direction; choose the small positive convention.
    tilt=(tilt+math.pi/2)%math.pi-math.pi/2
    c,z=math.cos(tilt),math.sin(tilt)
    def trans(v):
        x,y,h=v;return [x,c*y+z*h,-z*y+c*h]
    a,b=trans(s),trans(m)
    sun_lon=math.degrees(math.atan2(a[1],a[0]));moon_lon=math.degrees(math.atan2(b[1],b[0]))
    wrap=lambda a:(a+180)%360-180
    return {'reference_plane_tilt_deg':math.degrees(tilt),'sun_latitude_arcmin':math.degrees(math.asin(a[2]))*60,
            'moon_latitude_arcmin':math.degrees(math.asin(b[2]))*60,
            'moon_minus_sun_deg':wrap(moon_lon-sun_lon),
            'qualification':'Reference-only geometric trial plane from equatorial x-axis and modeled Sun, not SS obliquity or an authenticated SS physical frame.'}

def run(log):
    f=json.loads(FIXTURE.read_text(encoding='utf8'))
    p=reference_plane(f['reference_sun'],f['reference_moon'])
    when=prior.julian(f['reference_time_ut'])
    # Prediction receives only ids and fixed windows, not the target type/time.
    windows=[]
    for item in f['holdouts']:
        t=prior.julian(item['window_center_ut'])
        windows.append({'id':item['id'],'start':str(t-2),'end':str(t+2)})
    baseline=json.loads((ROOT/'research/ss-accuracy/SS_FINAL_ECLIPSE_ACCEPTANCE.json').read_text())
    old={x['id']:x for x in baseline['events']}
    case=[]
    with diag.json_log(log,detail=True):
      for branch in ('ASCENDING','DESCENDING'):
        anchor={'jd_nominal_ut':str(when),'moon_minus_sun_deg':p['moon_minus_sun_deg'],
                'moon_latitude_arcmin':p['moon_latitude_arcmin'],'latitude_direction':branch,
                'source':f['source'],'input_kind':'EPHEMERIS_REFERENCE'}
        with diag.trace('observation_holdout.pilot',stage=branch):
          predicted=holdout.predict_lunar_holdouts(r.AXIS,anchor=anchor,metadata=f['metadata'],windows=windows)
        outputs=[]
        for row,target in zip(predicted['events'],f['holdouts']):
            if row['status']!='COMPUTED':raise ValueError('minimum not resolved')
            cls=row['classification_bounded_minimum']
            reference=target['nasa_reference_classification']
            mapping={'TOTAL_UMBRAL_OVERLAP':'TOTAL','PARTIAL_OR_CONTAINED_OVERLAP':'PARTIAL','NO_UMBRAL_OVERLAP':'NO_UMBRAL_OVERLAP'}
            # PARTIAL_OR_CONTAINED is a workflow category, not universally an
            # exact NASA partial classification for every possible geometry.
            mapped=mapping.get(cls,'UNRESOLVED')
            if cls=='PARTIAL_OR_CONTAINED_OVERLAP' and row['umbra_diameter_arcmin'] < row['moon_diameter_arcmin']:
                mapped='UNRESOLVED'
            phase=prior.julian(target['nasa_opposition_ut'])
            outputs.append({'id':row['id'],'source_opposition_nominal_ut_like':prior.iso(row['opposition_nominal_jd']),
                            'source_opposition_minus_nasa_minutes_conditional':float(row['opposition_nominal_jd']-phase)*1440,
                            'source_classification_bounded_minimum':cls,'nasa_classification':reference,
                            'classification_agrees_conditionally':mapped==reference,
                            'source_lunar_pata_deg':row['pata_deg'],'source_latitude_arcmin':row['latitude_at_opposition_arcmin'],
                            'baseline_classification_bounded_minimum':old[row['id']]['source_classification_bounded_minimum'],
                            'outer_margin_arcmin':row['outer_margin_arcmin'],'inner_margin_arcmin':row['inner_margin_arcmin']})
        case.append({'branch':branch,'initialization':predicted['initialization'],'results':outputs,
                     'classification_agreements':sum(x['classification_agrees_conditionally'] for x in outputs)})
    return {'status':'REFERENCE_INITIALIZED_PILOT_NOT_MEASURED_VALIDATION',
            'source_reference':f['source'],'anchor_precedes_all_holdouts':True,
            'anchor_type':'EPHEMERIS_REFERENCE_NOT_A_MEASUREMENT','projection':p,
            'constants_changed':False,'baseline_changed':False,'cases':case,
            'qualification':'NASA 2023 state and 2024–26 NASA outcomes are model predictions from related reference products, not independent measured observations. Both branches and trial frame are unresolved, source clock treated UT-like. No event used to choose an anchor or branch.'}

def plain(x):
    if isinstance(x,Fraction):return str(x)
    if isinstance(x,dict):return {k:plain(v) for k,v in x.items()}
    if isinstance(x,list):return [plain(v) for v in x]
    return x

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--log',required=True)
    print(json.dumps(plain(run(p.parse_args().log)),indent=2))
