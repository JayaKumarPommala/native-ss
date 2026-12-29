#!/usr/bin/env python3
"""Trace timing and source-rule contact thresholds against NASA predictions.

Diagnostic only: NASA state initializes March; no SS constant is modified.
NASA disk values enter a separate IV.12–13 arithmetic comparison, not the
source model, its input state, or the calculated contacts.
"""
import argparse
import importlib.util
import json
import logging
import math
from datetime import datetime
from fractions import Fraction
from pathlib import Path
from ss_accuracy import r94_workflows as r
from ss_recovered import ss_source_eclipse_rules as iv

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('node_trace',ROOT/'benchmarks/ss-nasa-node-branch-2026.py')
node=importlib.util.module_from_spec(spec);spec.loader.exec_module(node)
LOG=logging.getLogger('ss.audit.nasa_contact_trace')


def minute_difference(left,right):
    return (datetime.fromisoformat(left.replace('Z',''))-datetime.fromisoformat(right.replace('Z',''))).total_seconds()/60


def chord_duration(beta,inner,relative_speed_arcmin_per_day):
    """SS IV.12–13 constant-state totality duration, minutes; None if absent."""
    if relative_speed_arcmin_per_day<=0 or beta<0 or inner<0:
        raise ValueError('expected nonnegative geometry and positive speed')
    if inner<beta:return None
    return 2*math.sqrt(inner*inner-beta*beta)*1440/relative_speed_arcmin_per_day


def initial_core():
    event=node.EVENTS['march']; state=node.reference_state(event)
    anchor={'jd_nominal_ut':str(node.nasa.julian(event['at'])),
            'moon_minus_sun_deg':state['elongation_deg'],
            'moon_latitude_arcmin':state['relative_latitude_arcmin'],
            'latitude_direction':state['node_branch'],
            'source':'NASA March predicted geocentric coordinates; SS-plane approximation',
            'input_kind':'EPHEMERIS_REFERENCE'}
    init=node.obs._initialize(anchor,'RANGANATHA_RECURRENCE',manda_witness='UNVE_R94_DECLARED')
    if init['status']!='INITIALIZED':raise RuntimeError(str(init))
    return node.obs._AnchoredCore('UNVE_R94_DECLARED',init['moon_mean_phase_offset_deg'],
              init['lunar_node_phase_offset_deg'],manda_witness='UNVE_R94_DECLARED')


def phase_state(core,event):
    t=node.nasa.julian(event['at']); p=core.reduced(t)
    moon=core.corrected(t,'Moon');sun=core.corrected(t,'Sun')
    reference=node.reference_state(event)['elongation_deg']
    relative=(moon['longitude_deg']-sun['longitude_deg']+180)%360-180
    residual=(relative-reference+180)%360-180
    return {'relative_mean_deg':(p['Moon']-p['Sun']+180)%360-180,
            'relative_manda_deg':moon['manda_deg']-sun['manda_deg'],
            'source_elongation_deg':relative,'nasa_plane_elongation_deg':reference,
            'source_minus_nasa_arcmin':residual*60,
            'source_relative_speed_deg_per_day':core.speed(t,'Moon')-core.speed(t,'Sun')}


def run():
    core=initial_core();march=node.EVENTS['march'];aug=node.EVENTS['august']
    m=phase_state(core,march);a=phase_state(core,aug)
    wrap=lambda x:(x+180)%360-180
    mean_change=wrap(a['relative_mean_deg']-m['relative_mean_deg'])
    manda_change=a['relative_manda_deg']-m['relative_manda_deg']
    ref_change=wrap(a['nasa_plane_elongation_deg']-m['nasa_plane_elongation_deg'])
    source_change=wrap(a['source_elongation_deg']-m['source_elongation_deg'])
    aug_result=node.evaluate(core,aug['at']);source_opp=aug_result['source_opposition_nominal_ut']
    nasa_opp=aug['conjunction']; contacts=aug_result['contacts']['outer_umbral']
    if len(contacts)!=2:raise RuntimeError('expected exactly two August outer contacts')
    phase_offset=minute_difference(source_opp,nasa_opp)
    comparisons=[]
    for name,source,ref in zip(('U1','U4'),contacts,aug['contacts']):
        raw=minute_difference(source,ref)
        comparisons.append({'contact':name,'ss_nominal_ut':source,'nasa_predicted_ut':ref,
             'raw_ss_minus_nasa_minutes':raw,'after_opposition_relative_comparison_minutes':raw-phase_offset})
    march_result=node.evaluate(core,march['at'])
    inner_contacts=march_result['contacts']['inner_totality']
    if len(inner_contacts)!=2:raise RuntimeError('expected exactly two March inner contacts')
    t=node.nasa.julian(march['at']);point=node.nasa.point(core,t,'LUNAR')
    umbra=point['source_umbra_diameter_arcmin']/2;moon=point['source_moon_diameter_arcmin']/2
    beta=abs(point['source_lunar_latitude_arcmin']);speed=(core.speed(t,'Moon')-core.speed(t,'Sun'))*60
    nasa_umbra=.6983*60;nasa_moon=15+37/60
    # Diagnostic sensitivity only; reference sizes are not used in the core.
    ss_chord=chord_duration(beta,umbra-moon,speed)
    nasa_sizes_chord=chord_duration(beta,nasa_umbra-nasa_moon,speed)
    sun_speed=core.speed(t,'Sun');moon_speed=core.speed(t,'Moon')
    corrected_sun=iv.corrected_diameter(iv.SUN_D,sun_speed,float(r.RATES['Sun']))
    shadow_check=iv.shadow_diameter(corrected_sun,moon_speed,float(r.RATES['Moon']))['diameter_arcmin']
    moon_check=iv.lunar_angular_diameter(iv.corrected_diameter(iv.MOON_D,moon_speed,float(r.RATES['Moon'])))
    motion_samples={str(h):{'sun':core.speed(t,'Sun',h),'moon':core.speed(t,'Moon',h)} for h in (Fraction(1,1000),Fraction(1,500),Fraction(1,250))}
    result={'status':'DIAGNOSTIC_UNRESOLVED',
      'qualification':'NASA predicted reference; March initialization, not an independent Kali epoch prediction. No SS constants or observer locations changed.',
      'phase_trace':{'march':m,'august':a,'elapsed_days':float(node.nasa.julian(aug['at'])-t),
        'source_mean_relative_change_modulo_360_deg':mean_change,'source_manda_relative_change_deg':manda_change,
        'source_total_relative_change_modulo_360_deg':source_change,'nasa_relative_change_modulo_360_deg':ref_change,
        'change_residual_arcmin':wrap(source_change-ref_change)*60,
        'caveat':'Only two NASA predicted instants; source mean and manda components cannot independently identify which physical or convention difference causes the residual.'},
      'august_opposition_comparison':{'source_minus_nasa_minutes':phase_offset,'contacts':comparisons,
        'caveat':'Relative-to-opposition comparison is arithmetic diagnosis, not a correction applied to the SS model.'},
      'march_totality':{'source_latitude_magnitude_arcmin':beta,
        'source_shadow_radius_arcmin':umbra,'source_moon_radius_arcmin':moon,
        'nasa_predicted_shadow_radius_arcmin':nasa_umbra,'nasa_predicted_moon_radius_arcmin':nasa_moon,
        'source_outer_threshold_arcmin':umbra+moon,'nasa_outer_threshold_arcmin':nasa_umbra+nasa_moon,
        'source_inner_threshold_arcmin':umbra-moon,'nasa_inner_threshold_arcmin':nasa_umbra-nasa_moon,
        'source_speed_arcmin_per_day':speed,'source_fixed_chord_totality_minutes':ss_chord,
        'reference_sizes_fixed_chord_totality_minutes':nasa_sizes_chord,
        'source_actual_iterated_contacts_minutes':minute_difference(inner_contacts[1],inner_contacts[0]),
        'nasa_predicted_totality_minutes':minute_difference('2026-03-03T12:02:45','2026-03-03T11:04:26'),
        'source_rule_recheck_shadow_diameter_arcmin':shadow_check,'source_rule_recheck_moon_diameter_arcmin':moon_check,
        'source_speed_step_samples':motion_samples,
        'caveat':'The single-epoch fixed-chord calculation uses a planar latitude proxy and constant speed; NASA reference sizes are diagnostic inputs to that arithmetic only, not fitted SS constants.'}}
    LOG.info('August source phase residual %.6f arcmin; opposition %.3f min; relative contacts %s',a['source_minus_nasa_arcmin'],phase_offset,comparisons)
    LOG.info('March inner threshold: source %.6f, NASA %.6f arcmin; fixed chord %.3f vs %.3f min',umbra-moon,nasa_umbra-nasa_moon,ss_chord,nasa_sizes_chord)
    return result

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--debug',action='store_true');args=p.parse_args()
    logging.basicConfig(level=logging.INFO if args.debug else logging.WARNING)
    print(json.dumps(run(),indent=2))
