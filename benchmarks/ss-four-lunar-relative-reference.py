#!/usr/bin/env python3
"""Four source Moon–node traces against NASA eclipse-sheet geometry.

The SS core remains Kali initialized; NASA is a separate model-prediction
reference, never a source state, constant, correction or observational node.
"""
import argparse
import importlib.util
import json
import logging
import math
from fractions import Fraction as Q
from pathlib import Path
from ss_accuracy import diagnostics as diag, exact as e, r94_workflows as r
from ss_recovered import ss_source_eclipse_rules as iv

ROOT=Path(__file__).resolve().parents[1]
FIXTURE=ROOT/'research/ss-accuracy/NASA_FOUR_LUNAR_GEOCENTRIC_INPUT.json'
spec=importlib.util.spec_from_file_location('existing_nasa_audit',ROOT/'benchmarks/ss-nasa-eclipses-2026.py')
prior=importlib.util.module_from_spec(spec);spec.loader.exec_module(prior)
W='UNVE_R94_DECLARED'
# II.28 declination jyā / radius, used solely for the reference-plane mapping.
SS_DECLINATION_JYA=1397


def dms(parts):
    d,m,s=parts;return (-1 if d<0 else 1)*(abs(d)+m/60+s/3600)

def hms(parts):
    h,m,s=parts;return h+m/60+s/3600

def wrap(x):return (x+180)%360-180

def reference_rotation(ra_hours,dec_deg):
    a=math.radians(15*ra_hours);d=math.radians(dec_deg)
    sin_e=SS_DECLINATION_JYA/e.RADIUS;cos_e=math.sqrt(1-sin_e*sin_e)
    x=math.cos(d)*math.cos(a)
    y=math.cos(d)*math.sin(a)*cos_e+math.sin(d)*sin_e
    z=math.sin(d)*cos_e-math.cos(d)*math.sin(a)*sin_e
    return math.degrees(math.atan2(y,x))%360,math.degrees(math.asin(max(-1,min(1,z))))

def reference_antisolar_axis(sa,sd,ma,md):
    a,d,b,f=map(math.radians,(15*sa,sd,15*ma,md))
    dot=math.sin(d)*math.sin(f)+math.cos(d)*math.cos(f)*math.cos(a-b)
    # atan2 form preserves accuracy near antipodal positions.
    return math.degrees(math.atan2(math.sqrt(max(0,1-dot*dot)),-dot))


def event(row,core):
    sa,sd,ma,md=hms(row['sun_ra_hms']),dms(row['sun_dec_dms']),hms(row['moon_ra_hms']),dms(row['moon_dec_dms'])
    sl,sb=reference_rotation(sa,sd);ml,mb=reference_rotation(ma,md)
    axis=reference_antisolar_axis(sa,sd,ma,md)
    axis_err=(axis-row['nasa_axis_deg'])*60
    # One rounded coordinate should not explain a multi-arcminute discrepancy.
    if abs(axis_err)>.03:raise ValueError('coordinate transcription disagrees with NASA axis')
    t=prior.julian(row['greatest_ut']);ph=core.reduced(t)
    s=core.corrected(t,'Sun');m=core.corrected(t,'Moon');node=ph['Rahu']
    src_x=wrap(m['longitude_deg']-s['longitude_deg']-180)*60
    src_b=iv.lunar_latitude_for_core(core,m['longitude_deg'],node)
    ref_x=wrap(ml-sl-180)*60
    ref_beta_proxy=(mb+sb)*60
    src_u=wrap(m['longitude_deg']-node)
    if abs(ref_beta_proxy)>=270:raise ValueError('outside inverse-jya diagnostic range')
    u1=float(e.inverse_sine_jya(Q(str(ref_beta_proxy))*e.RADIUS/270,W)['principal_arc_degrees'])
    u2=wrap(180-u1)
    residuals=[wrap(u1-src_u),wrap(u2-src_u)]
    nearest=min(range(2),key=lambda i:abs(residuals[i]))
    results={'id':row['id'],'reference_at_ut':row['greatest_ut']+'Z',
        'nasa_axis_arcmin':row['nasa_axis_deg']*60,'axis_recomputed_from_printed_ra_dec_arcmin':axis*60,
        'axis_recomputed_minus_printed_arcmin':axis_err,
        'reference_sun_longitude_deg_in_assumed_plane':sl,'reference_moon_longitude_deg_in_assumed_plane':ml,
        'reference_solar_latitude_deg_in_assumed_plane':sb,'reference_lunar_latitude_deg_in_assumed_plane':mb,
        'reference_relative_phase_arcmin':ref_x,'reference_shadow_latitude_proxy_arcmin':ref_beta_proxy,
        'source_phase_arcmin':src_x,'source_moon_latitude_arcmin':src_b,
        'source_minus_reference_phase_arcmin':wrap((src_x-ref_x)/60)*60,
        'source_minus_reference_latitude_proxy_arcmin':src_b-ref_beta_proxy,
        'source_sun_deg':s['longitude_deg'],'source_moon_deg':m['longitude_deg'],
        'source_lunar_node_deg':node,'source_lunar_mandocca_deg':ph['Moon.apsis'],
        'source_moon_minus_node_deg':src_u,'source_lunar_manda_deg':m['manda_deg'],
        'reference_proxy_inverse_jya_branches_deg':[u1,u2],
        'inverse_branch_residuals_from_source_deg':residuals,
        'nearest_source_branch_index_zero_based':nearest,
        'nearest_conditional_argument_residual_deg':residuals[nearest],
        'reference_sheet':row['source'],
        'qualification':'Same nominal clock label only. NASA reference is predicted; fixed-SS-plane rotation assumes compatible equatorial frames; solar latitude shows plane mismatch. Proxy inversion is not a measurement of the physical node or a correction.'}
    diag.event('lunar.relative_reference',logging.DEBUG,reference=results)
    return results


def run(path):
    fixture=json.loads(FIXTURE.read_text(encoding='utf8'));core=r.Core(W,manda_witness=W)
    with diag.json_log(path,detail=True):
        with diag.trace('lunar.relative_reference.audit',stage='four_reference_projections'):
            rows=[event(x,core) for x in fixture['events']]
    return {'status':'NODE_AND_LONGITUDE_NOT_SEPARATELY_IDENTIFIED','witness':W,
            'reference_fixture':str(FIXTURE.relative_to(ROOT)),'events':rows,
            'limitations':['NASA sky coordinates are rounded model predictions, not independent observations of a lunar node or measured contact times.',
             'SS nominal clock is assumed comparable to NASA UT; the source plane and NASA equator have not been independently aligned.',
             'A pair of projected positions at one instant determines a relative shadow direction, not an instantaneous orbital-plane node.',
             'Inverse latitude has two branches and assumes the fixed SS latitude law; solar latitude in the assumed plane makes relative beta a proxy.',
             'No fitted constants, source epoch, baseline, observer site, Swiss data, or reference-initialized source state are used.']}

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--log',required=True)
    print(json.dumps(run(p.parse_args().log),indent=2))
