#!/usr/bin/env python3
"""Source-rule lunar trace initialized by NASA's published March geometry.

NASA values are calculated predictions, not measurements. The ecliptic mapping
is approximate; no observer, external ephemeris or fitted SS constant is used.
"""
import argparse
import importlib.util
import json
import logging
import math
from fractions import Fraction
from pathlib import Path
from ss_accuracy import observational_intersections as obs, r94_workflows as r

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('nasa_2026', ROOT/'benchmarks/ss-nasa-eclipses-2026.py')
nasa = importlib.util.module_from_spec(spec)
spec.loader.exec_module(nasa)
LOG = logging.getLogger('ss.audit.nasa_node_branch')

# NASA geocentric equatorial right ascension in hours, declination in degrees,
# at its stated greatest eclipse. NASA values are published model predictions.
EVENTS = {
 'march': {'at':'2026-03-03T11:33:37', 'saros':133,
           'sun':(22+56/60+56/3600, -(6+43/60+6.3/3600)),
           'moon':(10+56/60+15/3600, 6+24/60+5.2/3600),
           'conjunction':'2026-03-03T11:37:48.1',
           'contacts':['2026-03-03T09:50:00','2026-03-03T13:17:10']},
 'august':{'at':'2026-08-28T04:12:49', 'saros':138,
           'sun':(10+26/60+57.9/3600,9+42/60+52.6/3600),
           'moon':(22+26/60+6.3/3600,-(9+18/60+3.5/3600)),
           'conjunction':'2026-08-28T04:18:26',
           'contacts':['2026-08-28T02:33:48','2026-08-28T05:51:55']},
}

def source_plane(ra_hours, dec_deg):
    """Reference mapping with SS II.28 jyā 1397, radius 3438, not a fit."""
    e=math.asin(1397/3438)
    a=math.radians(ra_hours*15);d=math.radians(dec_deg)
    x=math.cos(d)*math.cos(a)
    y=math.cos(d)*math.sin(a)*math.cos(e)+math.sin(d)*math.sin(e)
    z=math.sin(d)*math.cos(e)-math.cos(d)*math.sin(a)*math.sin(e)
    return math.degrees(math.atan2(y,x))%360, math.degrees(math.asin(z))

def reference_state(event):
    sun=source_plane(*event['sun']);moon=source_plane(*event['moon'])
    return {'elongation_deg':(moon[0]-sun[0]+180)%360-180,
            'relative_latitude_arcmin':(moon[1]+sun[1])*60,
            'solar_latitude_in_ss_plane_deg':sun[1],
            'node_branch':'DESCENDING' if event['saros']%2 else 'ASCENDING'}

def evaluate(core,at):
    t=nasa.julian(at)
    session=r.Session(str(t-1),str(t+1),'UNVE_R94_DECLARED',manda_witness='UNVE_R94_DECLARED')
    session.core=core
    events=session.events('FULL_MOON')['events']
    if len(events)!=1: raise ValueError('Expected exactly one full Moon in window')
    root=events[0]['jd']
    return {'source_opposition_nominal_ut':nasa.iso(root),
            'contacts':nasa.lunar_contacts(core,root),
            'source_at_nasa_greatest':nasa.point(core,t,'LUNAR')}

def run():
    march=EVENTS['march'];state=reference_state(march)
    anchor={'jd_nominal_ut':str(nasa.julian(march['at'])),
            'moon_minus_sun_deg':state['elongation_deg'],
            'moon_latitude_arcmin':state['relative_latitude_arcmin'],
            'latitude_direction':state['node_branch'],
            'source':'NASA 2026 March predicted geocentric coordinates; SS-plane relative-axis approximation',
            'input_kind':'EPHEMERIS_REFERENCE'}
    init=obs._initialize(anchor,'RANGANATHA_RECURRENCE',manda_witness='UNVE_R94_DECLARED')
    if init['status']!='INITIALIZED': raise RuntimeError(str(init))
    core=obs._AnchoredCore('UNVE_R94_DECLARED',init['moon_mean_phase_offset_deg'],init['lunar_node_phase_offset_deg'],manda_witness='UNVE_R94_DECLARED')
    LOG.info('March NASA relative latitude %.6f arcmin, branch %s; phase offset %.6f, node offset %.6f',state['relative_latitude_arcmin'],state['node_branch'],init['moon_mean_phase_offset_deg'],init['lunar_node_phase_offset_deg'])
    results={name:evaluate(core,event['at']) for name,event in EVENTS.items()}
    for name,entry in results.items():LOG.info('%s opposition=%s outer=%s inner=%s',name,entry['source_opposition_nominal_ut'],entry['contacts']['outer_umbral'],entry['contacts']['inner_totality'])
    return {'status':'REFERENCE_INITIALIZED_NOT_INDEPENDENT_CERTIFICATION',
            'method':'NASA predicted geocentric March state only; ecliptic longitude and relative shadow latitude mapped onto SS source plane. August is not used to initialize.',
            'limitations':['NASA coordinates and contacts are model predictions, not measured observations.',
             'SS plane and NASA equatorial frame are assumed compatible; beta_moon + beta_sun is a local shadow-axis proxy, not an observed absolute lunar ecliptic latitude.',
             'Source disks and planar contact geometry are retained; approximate phase and latitude mapping is not a complete 3D transformation.',
             'March is initialization, August is holdout; no constants altered or observer locations used.'],
            'references':['https://eclipse.gsfc.nasa.gov/LEplot/LEplot2001/LE2026Mar03T.pdf','https://eclipse.gsfc.nasa.gov/LEplot/LEplot2001/LE2026Aug28P.pdf','https://eclipse.gsfc.nasa.gov/SEsaros/SEsaros.html'],
            'reference_state_march':state,'reference_state_august_posthoc':reference_state(EVENTS['august']),
            'initialization_offsets_deg':{'moon':init['moon_mean_phase_offset_deg'],'node':init['lunar_node_phase_offset_deg']},
            'nasa_inputs':EVENTS,'source_results':results}

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--debug',action='store_true');args=parser.parse_args()
    logging.basicConfig(level=logging.INFO if args.debug else logging.WARNING)
    print(json.dumps(run(),indent=2))
