#!/usr/bin/env python3
"""Four-event SS source clock and phase audit in a declared comparison frame.

The shared plane and Sun zero are an explicit comparison convention, not an
assertion that the historic SS ecliptic equals JPL J2000. Node definitions
remain different. No reference quantity initializes the source model.
"""
import argparse
import importlib.util
import json
import logging
import math
from fractions import Fraction as Q
from pathlib import Path
from scipy.optimize import brentq
from ss_accuracy import diagnostics as diag, epoch_rules, exact, r94_workflows as r

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('prior_frame',ROOT/'benchmarks/ss-node-frame-time-audit.py')
old=importlib.util.module_from_spec(spec);spec.loader.exec_module(old)
geo=old.geo

# SS I.29–44, I.53–58 and the fixed Kali anchor: independent literal arithmetic
# for this cross-check, not inputs installed into the model.
CIVIL=1577917828
LITERAL={'Sun':(0,4320000,1),'Moon':(0,57753336,1),
         'Sun.apsis':(Q(7713,100),387,1000),
         'Moon.apsis':(90,488203,1),'Rahu':(180,-232238,1)}

def wrap(x):return (x+180)%360-180

def independent_mean(t,body):
    anchor,revolutions,kalpa_factor=LITERAL[body]
    days=Q(t)-epoch_rules.AXES['R94_NOMINAL_JD']
    return (anchor+days*Q(360*revolutions,CIVIL*kalpa_factor))%360

def independent_correction(mean,apsis,body):
    # Existing SS II.38–39 selected table, independently assembled here.
    anomaly=(mean-apsis)%360
    jy=exact.sine_sample(anomaly,old.W)['jya']
    epicycle=Q(14 if body=='Sun' else 32)-abs(jy)/exact.RADIUS/3
    correction=-exact.inverse_sine_jya(jy*epicycle/360,old.W)['principal_arc_degrees']
    return {'anomaly_deg':float(anomaly),'jya':float(jy),'epicycle_deg':float(epicycle),'correction_deg':float(correction)}

def independent_state(t):
    p={k:independent_mean(t,k) for k in LITERAL}
    sun=independent_correction(p['Sun'],p['Sun.apsis'],'Sun')
    moon=independent_correction(p['Moon'],p['Moon.apsis'],'Moon')
    return {'mean':{k:float(v) for k,v in p.items()},'sun_manda':sun,'moon_manda':moon,
            'sun_true_deg':(float(p['Sun'])+sun['correction_deg'])%360,
            'moon_true_deg':(float(p['Moon'])+moon['correction_deg'])%360}

def independent_phase(t):
    s=independent_state(t)
    return wrap(s['moon_true_deg']-s['sun_true_deg']-180)

def solar_frame(sun, vector):
    """J2000 ecliptic XY, projected reference Sun defines x; no tilt inference."""
    sx,sy=sun[:2]; length=math.hypot(sx,sy)
    if length==0:raise ValueError('undefined Sun longitude')
    x,y=vector[:2]
    return [ (x*sx+y*sy)/length, (-x*sy+y*sx)/length ]

def common_frame(row, state):
    sun=row['sun_position_km'];node=geo.orbital_node(row['moon_position_km'],row['moon_velocity_km_s'])
    angle=math.radians(node['ascending_deg'])
    ref_node=solar_frame(sun,[math.cos(angle),math.sin(angle),0])
    ref_angle=math.degrees(math.atan2(ref_node[1],ref_node[0]))
    ss_angle=wrap(state['mean']['Rahu']-state['sun_true_deg'])
    return {'plane':'JPL_ECLIPTIC_J2000_ASSUMED_SHARED','origin':'EACH_MODEL_TRUE_SUN_PROJECTED_TO_PLANE',
            'source_mean_pata_from_sun_deg':ss_angle,'reference_osculating_node_from_sun_deg':ref_angle,
            'source_minus_reference_deg':wrap(ss_angle-ref_angle),
            'limitation':'Assumed shared plane; reference instantaneous node is not a mean node; solar state error is shared.'}

def run(log_path):
    fixture=json.loads(geo.FIXTURE.read_text())
    core=r.Core(old.W,manda_witness=old.W)
    results=[]
    with diag.json_log(log_path,detail=True):
      with diag.trace('lunar.common_frame_phase.audit',stage='four_events'):
        for row in fixture['rows']:
            t=geo.prior.julian(row['time_ut']); source=independent_state(t); reduced=core.reduced(t)
            errors={k:wrap(source['mean'][k]-reduced[k]) for k in LITERAL}
            errors['sun_true']=wrap(source['sun_true_deg']-core.corrected(t,'Sun')['longitude_deg'])
            errors['moon_true']=wrap(source['moon_true_deg']-core.corrected(t,'Moon')['longitude_deg'])
            if max(map(abs,errors.values()))>1e-8:raise ArithmeticError('independent phase arithmetic disagrees')
            search=r.Session(t-2,t+2,old.W,manda_witness=old.W).events('FULL_MOON')
            if search['status']!='COMPUTED' or len(search['events'])!=1:raise ValueError('unexpected opposition count')
            root=search['events'][0]['jd']
            # Offset from the source root avoids absolute-JD solver tolerance loss.
            offset=brentq(lambda day:independent_phase(root+Q(str(day))),-.05,.05,xtol=1e-12)
            source_at_root=independent_state(root)
            opposition=old.EVENTS[row['id']][0]
            frame=common_frame(row,source)
            # Baseline records exact same instant; verify alternate coordinate construction.
            previous=geo.event(row,core)
            if abs(wrap(frame['source_minus_reference_deg']-previous['source_minus_reference_node_relative_sun_deg']))>1e-8:
                raise ArithmeticError('common frame disagrees with previous angular identity')
            item={'id':row['id'],'nasa_greatest_ut':row['time_ut']+'Z','frame':frame,
                  'ss_opposition_nominal_ut_like':geo.prior.iso(root),
                  'nasa_opposition_ut':opposition+'Z',
                  'ss_minus_nasa_opposition_minutes':float(root-geo.prior.julian(opposition))*1440,
                  'independent_root_minus_existing_seconds':offset*86400,
                  'direct_phase_residual_at_existing_root_arcsec':independent_phase(root)*3600,
                  'max_independent_state_difference_arcsec':max(map(abs,errors.values()))*3600,
                  'at_nasa_greatest':source,'at_ss_opposition':source_at_root}
            diag.event('lunar.common_frame_phase.result',logging.DEBUG,comparison=item)
            results.append(item)
    return {'status':'CONDITIONAL_FRAME_ESTABLISHED_PHYSICAL_MAPPING_AND_CLOCK_UNVERIFIED',
            'source_constants_changed':False,'baseline_changed':False,'observer_location_used':False,
            'clock':{'axis':'R94_NOMINAL_JD','epoch_exact':str(epoch_rules.AXES['R94_NOMINAL_JD']),
                     'nominal_zero_before_jd_588465_5_seconds':float(Q(75*60+46,60*360)*86400),
                     'alternate_birth_calendar_longitude_deg':'75.78',
                     'r94_longitude_deg':str(Q(75*60+46,60)),
                     'r94_epoch_minus_birth_calendar_seconds':3.2,
                     'qualification':'Longitude convention difference is arithmetic, not proof of either historical clock. Nominal JD to UT is unverified.'},
            'scope':'Reference vectors and NASA eclipse sheet phases are external model comparisons only; source constants, node and phase not fitted.',
            'events':results}

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--log',required=True)
    print(json.dumps(run(p.parse_args().log),indent=2))
