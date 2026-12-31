#!/usr/bin/env python3
"""Conditional frame and clock audit; never changes SS source values."""
import argparse
import importlib.util
import json
import logging
import math
from fractions import Fraction
from pathlib import Path
from ss_accuracy import diagnostics as diag, exact, r94_workflows as r
from ss_recovered import ss_source_eclipse_rules as iv

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('geocentric', ROOT/'benchmarks/ss-geocentric-moon-node-reference.py')
geo = importlib.util.module_from_spec(spec)
spec.loader.exec_module(geo)
W = geo.W
# Reference-frame metadata, not an SS parameter. JPL Horizons ecliptic J2000
# uses the IAU 1976 J2000 mean obliquity, 84381.448 arcseconds.
JPL_J2000_OBLIQUITY_DEG = 84381.448 / 3600
EVENTS = {
    '2024-09-18': ('2024-09-18T02:34:22.9', 74, 'https://eclipse.gsfc.nasa.gov/LEplot/LEplot2001/LE2024Sep18P.pdf'),
    '2025-03-14': ('2025-03-14T06:54:33.5', 75, 'https://eclipse.gsfc.nasa.gov/LEplot/LEplot2001/LE2025Mar14T.pdf'),
    '2025-09-07': ('2025-09-07T18:08:48.3', 75, 'https://eclipse.gsfc.nasa.gov/LEplot/LEplot2001/LE2025Sep07T.pdf'),
    '2026-08-28': ('2026-08-28T04:18:26.0', 75, 'https://eclipse.gsfc.nasa.gov/LEplot/LEplot2001/LE2026Aug28P.pdf'),
}

def rotate(v, radians):
    """Passive x-axis rotation of reference ecliptic vectors only."""
    x, y, z = v
    c, s = math.cos(radians), math.sin(radians)
    return [x, c*y+s*z, -s*y+c*z]

def rotated_row(row, tilt):
    delta = math.radians(tilt-JPL_J2000_OBLIQUITY_DEG)
    result = dict(row)
    for key in ('moon_position_km','moon_velocity_km_s','sun_position_km'):
        result[key] = rotate(row[key], delta)
    return result

def source_at(core, time):
    state = core.reduced(time)
    sun = core.corrected(time, 'Sun')['longitude_deg']
    moon = core.corrected(time, 'Moon')['longitude_deg']
    node = state['Rahu']
    return {'mean_pata_deg':node, 'moon_minus_pata_deg':geo.wrap(moon-node),
            'moon_minus_sun_deg':geo.wrap(moon-sun),
            'latitude_arcmin':iv.lunar_latitude_for_core(core,moon,node)}

def run(log_path):
    fixture=json.loads(geo.FIXTURE.read_text(encoding='utf8'))
    if fixture['observer_location_used'] is not False:
        raise ValueError('geocentric input required')
    core=r.Core(W,manda_witness=W)
    tilts={'SINE_NORMALIZED':math.degrees(math.asin(1397/3438)),
           'JYA_TABLE_INVERSE':float(exact.inverse_sine_jya(1397,W)['principal_arc_degrees'])}
    results=[]
    with diag.json_log(log_path,detail=True):
        with diag.trace('lunar.frame_clock.audit',stage='four_eclipses'):
            for row in fixture['rows']:
                date=row['id']; opposition,dt,ref=EVENTS[date]
                time=geo.prior.julian(row['time_ut'])
                baseline=geo.event(row,core)
                projections={}
                for name,tilt in tilts.items():
                    changed=rotated_row(row,tilt)
                    item=geo.event(changed,core)
                    sun=changed['sun_position_km']
                    projections[name]={
                        'assumed_tilt_deg':tilt,
                        'source_minus_reference_node_sun_deg':item['source_minus_reference_node_relative_sun_deg'],
                        'difference_from_j2000_node_residual_deg':geo.wrap(item['source_minus_reference_node_relative_sun_deg']-baseline['source_minus_reference_node_relative_sun_deg']),
                        'reference_sun_latitude_arcmin':math.degrees(math.atan2(sun[2],math.hypot(sun[0],sun[1])))*60,
                        'source_moon_latitude_arcmin':item['source_moon_latitude_arcmin']}
                    if item['source_moon_latitude_arcmin'] != baseline['source_moon_latitude_arcmin']:
                        raise ArithmeticError('reference projection changed source state')
                source_search=r.Session(time-2,time+2,W,manda_witness=W).events('FULL_MOON')
                if source_search['status']!='COMPUTED' or len(source_search['events'])!=1:
                    raise ValueError('expected one source opposition in four-day window')
                root=source_search['events'][0]['jd']
                central=source_at(core,time)
                sides=[source_at(core,time+Fraction(sign*dt,86400)) for sign in (-1,1)]
                span={
                    'max_abs_mean_pata_change_arcsec':max(abs(geo.wrap(x['mean_pata_deg']-central['mean_pata_deg']))*3600 for x in sides),
                    'max_abs_moon_minus_pata_change_arcmin':max(abs(geo.wrap(x['moon_minus_pata_deg']-central['moon_minus_pata_deg']))*60 for x in sides),
                    'max_abs_latitude_change_arcmin':max(abs(x['latitude_arcmin']-central['latitude_arcmin']) for x in sides)}
                result={'id':date,'nasa_greatest_ut':row['time_ut']+'Z',
                        'nasa_opposition_ut':opposition+'Z','nasa_delta_t_seconds':dt,
                        'nasa_eclipse_sheet':ref,'source_opposition_nominal_ut_like':geo.prior.iso(root),
                        'source_minus_nasa_opposition_minutes':float(root-geo.prior.julian(opposition))*1440,
                        'source_minus_reference_node_sun_j2000_deg':baseline['source_minus_reference_node_relative_sun_deg'],
                        'source_minus_reference_moon_sun_j2000_deg':baseline['source_minus_reference_moon_relative_sun_deg'],
                        'assumed_reference_plane_projections':projections,
                        'source_sensitivity_at_greatest_to_plus_minus_nasa_delta_t':span}
                diag.event('lunar.frame_clock.result',logging.DEBUG,comparison=result)
                results.append(result)
    return {'status':'UNRESOLVED_FRAME_AND_NODE_DEFINITION', 'source_witness':W,
            'source_clock':'R94_NOMINAL_JD; comparison with NASA UT is conditional',
            'source_constants_changed':False,'observer_location_used':False,
            'reference':'NASA JPL Horizons DE441 Earth-centered geometric vectors; NASA eclipse sheets are separately calculated predictions',
            'reference_j2000_obliquity_deg':JPL_J2000_OBLIQUITY_DEG,
            'projections':'Hypothetical aligned-equator planes, NOT established SS frame transformations. SS source remains unchanged.',
            'time_sensitivity':'Evaluate source at the NASA greatest time plus/minus the NASA sheet Delta T as a scale check, not as a correction or validated time conversion.',
            'events':results}

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--log',required=True)
    print(json.dumps(run(p.parse_args().log),indent=2))
