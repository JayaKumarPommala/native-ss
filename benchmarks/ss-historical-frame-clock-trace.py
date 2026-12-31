#!/usr/bin/env python3
"""Source-anchored frame/clock and four-opposition component trace.

No modern reference values initialize the SS state. JPL and NASA are model
comparators. Historical equivalence of their frame and source clock is open.
"""
import argparse
import importlib.util
import json
import logging
import math
from fractions import Fraction as Q
from pathlib import Path
from ss_accuracy import diagnostics as diag, epoch_rules, r94_workflows as r

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('prior_common',ROOT/'benchmarks/ss-common-frame-phase-audit.py')
common=importlib.util.module_from_spec(spec);spec.loader.exec_module(common)
geo=common.geo

def wrap(a):return (a+180)%360-180

def source_snapshot(t,core):
    d=t-epoch_rules.AXES['R94_NOMINAL_JD']
    means=core.reduced(t)
    sun=core.corrected(t,'Sun');moon=core.corrected(t,'Moon')
    u=wrap(moon['longitude_deg']-means['Rahu'])
    mean_opp=wrap(means['Moon']-means['Sun']-180)
    phase=wrap(moon['longitude_deg']-sun['longitude_deg']-180)
    parts=wrap(mean_opp+moon['manda_deg']-sun['manda_deg'])
    if abs(wrap(parts-phase))>1e-8:raise ArithmeticError('phase component identity failed')
    ayana=core.ayana(t)
    # A common in-plane zero shift is a coordinate identity, not evidence
    # about the physical alignment of the SS and J2000 ecliptic planes.
    nd=wrap(means['Rahu']-sun['longitude_deg'])
    shift_tests={str(sign):wrap((means['Rahu']+sign*ayana)-(sun['longitude_deg']+sign*ayana)) for sign in (-1,1)}
    if any(abs(wrap(value-nd))>1e-8 for value in shift_tests.values()):raise ArithmeticError('relative frame identity failed')
    rate=r.RATES['Rahu']; unreduced=Q(180)+d*rate
    if abs(wrap(float(unreduced%360)-means['Rahu']))>1e-8:raise ArithmeticError('Kali node forward trace failed')
    return {'elapsed_kali_days':float(d),'pata_deg':means['Rahu'],
            'pata_unwrapped_kali_deg':float(unreduced),'pata_completed_floor_turns':unreduced//360,
            'mandocca_deg':means['Moon.apsis'],'moon_true_minus_pata_deg':u,
            'sun_mean_deg':means['Sun'],'moon_mean_deg':means['Moon'],
            'sun_manda_deg':sun['manda_deg'],'moon_manda_deg':moon['manda_deg'],
            'sun_true_deg':sun['longitude_deg'],'moon_true_deg':moon['longitude_deg'],
            'mean_minus_180_deg':mean_opp,'true_phase_minus_180_deg':phase,
            'source_node_minus_sun_deg':nd,'source_ayana_deg':ayana,
            'same_zero_shift_node_minus_sun_deg':shift_tests}

def clock_check():
    epoch=epoch_rules.AXES['R94_NOMINAL_JD']; longitude=Q(75*60+46,60)
    midnight=epoch+1811945
    # 2400410.5 is 1860-01-01 00:00 proleptic Gregorian JD; this replay
    # checks the printed 1811945-day anchor, not a dated sky observation.
    utc_midnight=Q(4800821,2)
    expected=utc_midnight-longitude/360
    if midnight!=expected:raise ArithmeticError('1860 reference clock mismatch')
    return {'burgess_day':1811945,'local_date':'1860-01-01T00:00:00',
            'nominal_ut_like_date':'1859-12-31T18:56:56',
            'meridian_deg':str(longitude),'local_minus_nominal_ut_seconds':int(longitude*240),
            'clock_identity_exact':midnight==expected,
            'qualification':'Burgess worked mean-state count checked against model arithmetic; neither a measured event nor proof of modern UT equivalence.'}

def run(log):
    source=json.loads(geo.FIXTURE.read_text()); core=r.Core(common.old.W,manda_witness=common.old.W)
    rows=[]
    with diag.json_log(log,detail=True):
      with diag.trace('lunar.historical_frame_clock.trace',stage='four_oppositions'):
        clock=clock_check()
        diag.event('lunar.clock.1860_anchor',logging.DEBUG,clock=clock)
        for row in source['rows']:
            date=row['id'];t=geo.prior.julian(common.old.EVENTS[date][0])
            p=source_snapshot(t,core)
            roots=r.Session(t-2,t+2,common.old.W,manda_witness=common.old.W).events('FULL_MOON')
            if roots['status']!='COMPUTED' or len(roots['events'])!=1:raise ValueError('expected one opposition')
            root=roots['events'][0]['jd'];actual=float(root-t)*1440
            rate=core.speed(t,'Moon')-core.speed(t,'Sun')
            if rate<=0:raise ValueError('nonpositive relative speed')
            linear=-p['true_phase_minus_180_deg']/rate*1440
            ref=geo.event(row,core)
            item={'id':date,'nasa_opposition_ut':common.old.EVENTS[date][0]+'Z',
                  'source_at_nasa_opposition_nominal_ut_like':p,
                  'source_opposition_nominal_ut_like':geo.prior.iso(root),
                  'source_minus_nasa_opposition_minutes':actual,
                  'source_local_linear_phase_estimate_minutes':linear,
                  'source_minus_reference_node_sun_deg_at_nasa_greatest':ref['source_minus_reference_node_relative_sun_deg'],
                  'reference_node_definition':'geometric instantaneous osculating J2000 plane',
                  'qualification':'NASA phase and JPL vectors are modeled reference; nodal and phase rows have explicitly different reference times.'}
            diag.event('lunar.historical_frame_clock.event',logging.DEBUG,comparison=item)
            rows.append(item)
    return {'status':'SOURCE_INTERNAL_CLOCK_AND_RELATIVE_FRAME_CHECKED_PHYSICAL_MAPPING_UNVERIFIED',
            'source_witness':common.old.W,'source_constants_changed':False,'baseline_changed':False,
            'observer_location_used':False,'clock_check':clock,
            'source_frame':'SS III.9–12 ayana and II.57 lunar latitude; same angular zero shift cancels in relative angles',
            'limitations':['SS does not identify its ecliptic with JPL J2000 or define a modern UT absolute epoch.',
              'Ranganatha II.57 leaves lunar pata as calculated; no source-proven conversion to instantaneous node is applied.',
              'NASA eclipse phases and DE441 vectors are separate predicted reference products; no star identification.',
              'Burgess arithmetic example is not a historical sky observation or calibration.',
              'Phase components describe source state and do not independently assign cause to individual SS terms.'],
            'events':rows}

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--log',required=True)
    print(json.dumps(run(p.parse_args().log),indent=2))
