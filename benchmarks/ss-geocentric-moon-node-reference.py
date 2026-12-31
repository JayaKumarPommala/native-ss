#!/usr/bin/env python3
"""Sun-anchored SS and NASA geocentric Moon/node reference diagnostics.

Only SS source routines generate SS states. NASA/JPL DE441 state vectors are
separate external model references. No site, reference state or fitted value
initializes or modifies the SS calculation. The NASA orbital-plane node uses
reference-side vector geometry; it is not a newly attributed SS formula.
"""
import argparse
import importlib.util
import json
import logging
import math
from pathlib import Path
from ss_accuracy import diagnostics as diag, r94_workflows as r
from ss_recovered import ss_source_eclipse_rules as iv

ROOT=Path(__file__).resolve().parents[1]
FIXTURE=ROOT/'research/ss-accuracy/NASA_HORIZONS_FOUR_GEOCENTRIC_2024_2026.json'
spec=importlib.util.spec_from_file_location('existing_nasa_time',ROOT/'benchmarks/ss-nasa-eclipses-2026.py')
prior=importlib.util.module_from_spec(spec);spec.loader.exec_module(prior)
W='UNVE_R94_DECLARED'

def wrap(x):return (x+180)%360-180

def lon(v):return math.degrees(math.atan2(v[1],v[0]))%360

def orbital_node(position,velocity):
    x,y,z=position;vx,vy,vz=velocity
    hx=y*vz-z*vy;hy=z*vx-x*vz;hz=x*vy-y*vx
    # Ascending node of the instantaneous plane with respect to the reference
    # XY plane: n = k × (r × v). Only reference geometry, not an SS equation.
    nx,ny=-hy,hx
    if math.hypot(nx,ny)<1e-12:raise ValueError('orbital plane node undefined')
    return {'ascending_deg':math.degrees(math.atan2(ny,nx))%360,
            'inclination_deg':math.degrees(math.atan2(math.hypot(hx,hy),hz)),
            'angular_momentum_km2_s':[hx,hy,hz]}

def event(row,core):
    t=prior.julian(row['time_ut'])
    if abs(float(t)-row['jd_ut'])>2e-8:raise ValueError('reference date/JD mismatch')
    p=core.reduced(t);sun=core.corrected(t,'Sun');moon=core.corrected(t,'Moon')
    ref_m=lon(row['moon_position_km']);ref_s=lon(row['sun_position_km'])
    ref_node=orbital_node(row['moon_position_km'],row['moon_velocity_km_s'])
    ss_m=moon['longitude_deg'];ss_s=sun['longitude_deg'];ss_n=p['Rahu']
    # Each system forms its own Moon–Sun and node–Sun angles. Their difference
    # does not require selecting a common longitude zero, but does require
    # caution about the reference plane, time scale and node definitions.
    source_moon_sun=wrap(ss_m-ss_s);ref_moon_sun=wrap(ref_m-ref_s)
    source_node_sun=wrap(ss_n-ss_s);ref_node_sun=wrap(ref_node['ascending_deg']-ref_s)
    moon_residual=wrap(source_moon_sun-ref_moon_sun)
    node_residual=wrap(source_node_sun-ref_node_sun)
    source_u=wrap(ss_m-ss_n);ref_u=wrap(ref_m-ref_node['ascending_deg'])
    u_residual=wrap(source_u-ref_u)
    identity=wrap(u_residual-(moon_residual-node_residual))
    if abs(identity)>1e-8:raise ArithmeticError('relative angle identity failed')
    source_beta=iv.lunar_latitude_for_core(core,ss_m,ss_n)
    ref_beta=math.degrees(math.atan2(row['moon_position_km'][2],math.hypot(*row['moon_position_km'][:2])))*60
    out={'id':row['id'],'time_ut_reference':row['time_ut']+'Z',
         'source_time_axis':'R94_NOMINAL_JD_ASSUMED_UT_FOR_COMPARISON',
         'source_moon_sun_deg':source_moon_sun,'reference_geometric_moon_sun_deg':ref_moon_sun,
         'source_minus_reference_moon_relative_sun_deg':moon_residual,
         'source_mean_pata_sun_deg':source_node_sun,
         'reference_osculating_ascending_node_sun_deg':ref_node_sun,
         'source_minus_reference_node_relative_sun_deg':node_residual,
         'source_moon_minus_pata_deg':source_u,'reference_moon_minus_osculating_node_deg':ref_u,
         'source_minus_reference_moon_node_argument_deg':u_residual,
         'relative_angle_identity_residual_deg':identity,
         'source_moon_latitude_arcmin':source_beta,'reference_geometric_j2000_latitude_arcmin':ref_beta,
         'source_moon_mandocca_deg':p['Moon.apsis'],'source_manda_deg':moon['manda_deg'],
         'reference_osculating_inclination_deg':ref_node['inclination_deg'],
         'reference_moon_j2000_longitude_deg':ref_m,'reference_sun_j2000_longitude_deg':ref_s,
         'reference_osculating_ascending_node_j2000_deg':ref_node['ascending_deg'],
         'qualification':'Sun-anchored relative differences, not independent absolute longitude errors. Reference DE441 geometric osculating node and J2000 plane differ in definition from SS source mean pata and its frame. Source nominal time is assumed UT-like.'}
    diag.event('lunar.geocentric.separation',logging.DEBUG,comparison=out)
    return out

def run(path):
    fixture=json.loads(FIXTURE.read_text(encoding='utf8'));core=r.Core(W,manda_witness=W)
    if fixture['observer_location_used'] is not False:raise ValueError('geocentric reference required')
    with diag.json_log(path,detail=True):
        with diag.trace('lunar.geocentric.audit',stage='four_sun_anchored_comparisons'):
            rows=[event(row,core) for row in fixture['rows']]
    return {'status':'CONDITIONAL_SEPARATION_DISCREPANCIES_UNRESOLVED','events':rows,
            'reference_source':fixture['provenance'],'reference_plane':fixture['reference_plane'],
            'observer_location_used':False,'source_witness':W,
            'limitations':['NASA DE441 vectors are modeled geocentric states, not direct eclipse contact observations.',
             'NASA instantaneous osculating node is not the SS mean pata. Differences include node definition, inclination, and reference plane.',
             'Angles use each model’s Sun as reference; the Sun discrepancy is shared, so these are not standalone absolute Moon/node errors.',
             'SS nominal JD assumed comparable with UT; J2000 and SS plane alignment is not certified; geometric versus apparent coordinates differ.',
             'No fitted state, reference initialization, observer site, source epoch, original baseline, source constant, or Swiss data is used.']}

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--log',required=True)
    print(json.dumps(run(p.parse_args().log),indent=2))
