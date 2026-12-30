#!/usr/bin/env python3
"""Trace source mean, manda, true motion and node vs NASA SKYCAL.

March is NASA-reference initialized. A separate frame sensitivity rotates the
reference coordinates, never the SS constants or prediction. No observer or
external ephemeris package is used.
"""
import argparse
import importlib.util
import json
import logging
import math
from fractions import Fraction
from pathlib import Path
from scipy.optimize import brentq
from ss_accuracy import r94_workflows as r, exact, source_rules
from ss_recovered import ss_source_eclipse_rules as iv

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('contact_trace',ROOT/'benchmarks/ss-nasa-contact-trace-2026.py')
contact=importlib.util.module_from_spec(spec);spec.loader.exec_module(contact)
node=contact.node
LOG=logging.getLogger('ss.audit.phase_node_2026')
FIXTURE=ROOT/'research/ss-accuracy/NASA_SKYCAL_MAR_AUG_2026.json'


def wrap(x):return (x+180)%360-180


def conditional_ii46_phase(core,t,target):
    """Conditional source-time reading; not an established UTC conversion."""
    p=core.reduced(t);sun=core.corrected(t,'Sun');moon=core.corrected(t,'Moon')
    jy=exact.sine_sample(str(p['Sun']-p['Sun.apsis']),core.manda_witness)['jya']
    bahu=-jy*(14-abs(jy)/exact.RADIUS/3)/360
    s=source_rules.bhujantara(str(sun['longitude_deg']),str(core.speed(t,'Sun')*60),str(bahu))
    m=source_rules.bhujantara(str(moon['longitude_deg']),str(core.speed(t,'Moon')*60),str(bahu))
    return wrap(float(m['longitude_deg'])-float(s['longitude_deg'])-target)


def phase_row(core,when,kind):
    t=node.nasa.julian(when)
    session=r.Session(str(t-1),str(t+1),'UNVE_R94_DECLARED',manda_witness='UNVE_R94_DECLARED')
    session.core=core
    found=session.events(kind)['events']
    if len(found)!=1:raise RuntimeError('expected exactly one source phase root near '+when)
    root=found[0]['jd'];pos=core.reduced(t)
    target=0 if kind=='NEW_MOON' else 180
    conditional_hours=brentq(lambda h:conditional_ii46_phase(core,root+Fraction(str(h/24)),target),-2,2,xtol=1e-8)
    sun=core.corrected(t,'Sun');moon=core.corrected(t,'Moon')
    ra=core.corrected(t,'Rahu')['longitude_deg']
    beta=iv.lunar_latitude_for_core(core,moon['longitude_deg'],ra)
    row={'nasa_utc_minute':when+'Z','kind':kind,'source_nominal_ut':node.nasa.iso(root),
         'source_minus_nasa_minutes':float(root-t)*1440,
         'conditional_ii46_root_shift_minutes':conditional_hours*60,
         'at_nasa_time':{'sun_mean_deg':pos['Sun'],'moon_mean_deg':pos['Moon'],
           'sun_mandocca_deg':pos['Sun.apsis'],'moon_mandocca_deg':pos['Moon.apsis'],
           'sun_manda_deg':sun['manda_deg'],'moon_manda_deg':moon['manda_deg'],
           'sun_true_deg':sun['longitude_deg'],'moon_true_deg':moon['longitude_deg'],
           'moon_node_deg':ra,'moon_minus_node_deg':wrap(moon['longitude_deg']-ra),
           'moon_latitude_arcmin':beta,
           'sun_true_daily_deg':core.speed(t,'Sun'),'moon_true_daily_deg':core.speed(t,'Moon'),
           'mean_relative_daily_deg':float(r.RATES['Moon']-r.RATES['Sun'])}}
    LOG.info('phase %s %s source_minus_nasa=%+.2f min latitude=%+.3f arcmin',when,kind,row['source_minus_nasa_minutes'],beta)
    return row


def latitude(core,t):
    moon=core.corrected(t,'Moon')['longitude_deg'];node_lon=core.corrected(t,'Rahu')['longitude_deg']
    return iv.lunar_latitude_for_core(core,moon,node_lon)


def node_row(core,when,direction):
    t=node.nasa.julian(when)
    def f(hours):return latitude(core,t+Fraction(str(hours/24)))
    grid=list(range(-48,49,2))
    roots=[]
    for lo,hi in zip(grid,grid[1:]):
        if f(lo)*f(hi)<0:roots.append(brentq(f,lo,hi,xtol=1e-7))
    if len(roots)!=1:raise RuntimeError('unexpected node roots near '+when)
    hours=roots[0];derivative=f(hours+.01)-f(hours-.01)
    computed='ASCENDING' if derivative>0 else 'DESCENDING'
    if computed!=direction:raise RuntimeError('incompatible node branch near '+when)
    row={'nasa_utc_minute':when+'Z','direction':direction,
         'source_nominal_ut':node.nasa.iso(t+Fraction(str(hours/24))),
         'source_minus_nasa_hours':hours,'source_latitude_at_nasa_time_arcmin':f(0)}
    LOG.info('node %s %s source_minus_nasa=%+.2f h',when,direction,hours)
    return row


def rotate_reference(ra_hours,dec_deg,tilt_deg):
    a=math.radians(ra_hours*15);d=math.radians(dec_deg);e=math.radians(tilt_deg)
    x=math.cos(d)*math.cos(a)
    y=math.cos(d)*math.sin(a)*math.cos(e)+math.sin(d)*math.sin(e)
    z=math.sin(d)*math.cos(e)-math.cos(d)*math.sin(a)*math.sin(e)
    return math.degrees(math.atan2(y,x))%360,math.degrees(math.asin(z))


def frame_sensitivity():
    tilt=math.degrees(math.asin(1397/3438));rows=[]
    for delta in (-1,0,1):
        entries=[]
        for name in ('march','august'):
            ev=node.EVENTS[name];sun=rotate_reference(*ev['sun'],tilt+delta);moon=rotate_reference(*ev['moon'],tilt+delta)
            entries.append({'event':name,'reference_relative_longitude_deg':wrap(moon[0]-sun[0]),
                            'reference_relative_latitude_arcmin':(moon[1]+sun[1])*60})
        rows.append({'reference_plane_tilt_offset_deg':delta,'events':entries,
                     'change_march_to_august_arcmin':wrap(entries[1]['reference_relative_longitude_deg']-entries[0]['reference_relative_longitude_deg'])*60})
    return rows


def run(fixture):
    core=contact.initial_core()
    phases=[phase_row(core,*event) for event in fixture['phase_events']]
    nodes=[node_row(core,*event) for event in fixture['node_events']]
    return {'status':'TRACE_WITH_UNRESOLVED_DISCREPANCIES','reference':fixture['source'],
            'qualification':'NASA predicted values rounded to minutes; March NASA model state initialization; SS nominal time labels assumed comparable to UTC. No observer locations, external ephemeris, or changed SS constants.',
            'phase_rows':phases,'node_rows':nodes,'reference_frame_sensitivity':frame_sensitivity(),
            'limitations':['NASA ecliptic-of-date and SS plane need not match; node crossing times include both longitude and node differences.',
                           'A ±1 degree reference-only rotation is a sensitivity test, not a replacement SS constant or a complete uncertainty bound.',
                           'The March initialized reference model is not a Kali-epoch validation, and NASA inputs are calculated predictions rather than measured observations.']}

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--debug',action='store_true');args=p.parse_args()
    logging.basicConfig(level=logging.INFO if args.debug else logging.WARNING)
    print(json.dumps(run(json.loads(FIXTURE.read_text(encoding='utf8'))),indent=2))
