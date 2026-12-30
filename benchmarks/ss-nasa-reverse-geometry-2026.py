#!/usr/bin/env python3
"""Reverse-test SS size scaling and trace NASA geocentric syzygy states.

Uses published NASA model predictions, not measured observations. Reverse
values are diagnostic only: no fitted values, SS constants, source state,
observer locations, baseline or third-party ephemeris software are changed.
"""
import argparse
import importlib.util
import json
import logging
import math
from pathlib import Path
from ss_accuracy import r94_workflows as r
from ss_recovered import ss_source_eclipse_rules as iv
from ss_recovered.ss_geometry_disks import disks

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('contact_trace',ROOT/'benchmarks/ss-nasa-contact-trace-2026.py')
contact=importlib.util.module_from_spec(spec);spec.loader.exec_module(contact)
node=contact.node
LOG=logging.getLogger('ss.audit.reverse_geometry_2026')
FIXTURE=ROOT/'research/ss-accuracy/NASA_GEOCENTRIC_ECLIPSES_2026.json'


def wrap(x):return (x+180)%360-180


def reverse_scaling(semidiameter,horizontal_parallax):
    """Compare q inferred independently via the source's two scaling equations.

    This uses NASA angular HP as a proxy for the source's linearized sūcī
    radius. It does not assert identical geometry or feed the q values back.
    """
    if not all(math.isfinite(x) and x>0 for x in (semidiameter,horizontal_parallax)):
        raise ValueError('positive finite reference angles required')
    moon_mean=iv.MOON_D/30
    earth_proxy_mean=iv.EARTH_D/30
    q_radius=semidiameter/moon_mean
    q_parallax=horizontal_parallax/earth_proxy_mean
    sin_ratio=math.sin(math.radians(semidiameter/60))/math.sin(math.radians(horizontal_parallax/60))
    return {'q_implied_by_nasa_moon_radius':q_radius,'q_implied_by_nasa_hp_proxy':q_parallax,
            'implied_motion_deg_per_day_from_radius':q_radius*float(r.RATES['Moon']),
            'implied_motion_deg_per_day_from_hp_proxy':q_parallax*float(r.RATES['Moon']),
            'hp_implied_by_nasa_radius_via_ss_ratio_arcmin':semidiameter/(iv.MOON_D/iv.EARTH_D),
            'moon_radius_implied_by_nasa_hp_via_ss_ratio_arcmin':horizontal_parallax*(iv.MOON_D/iv.EARTH_D),
            'nasa_radius_to_hp_angular_ratio':semidiameter/horizontal_parallax,
            'nasa_sine_radius_to_hp_ratio':sin_ratio,
            'qualification':'q is a reverse diagnostic; NASA angular HP and SS sūcī radius are only approximately comparable. No q is fitted or installed.'}


def event_state(core,event):
    t=node.nasa.julian(event['at_ut']); sun=core.corrected(t,'Sun');moon=core.corrected(t,'Moon')
    nasa_sun=node.source_plane(event['sun_ra_hours'],event['sun_dec_deg'])
    nasa_moon=node.source_plane(event['moon_ra_hours'],event['moon_dec_deg'])
    vs=core.speed(t,'Sun');vm=core.speed(t,'Moon')
    apparent=disks(vs/float(r.RATES['Sun']),vm/float(r.RATES['Moon']))
    return {'t':t,'source_sun_deg':sun['longitude_deg'],'source_moon_deg':moon['longitude_deg'],
      'nasa_sun_ss_plane_deg':nasa_sun[0],'nasa_moon_ss_plane_deg':nasa_moon[0],
      'source_moon_semidiameter_arcmin':apparent['moon_deg']*30,
      'source_true_lunar_motion_deg_per_day':vm,'source_node_deg':core.corrected(t,'Rahu')['longitude_deg']}


def run():
    data=json.loads(FIXTURE.read_text(encoding='utf8'));events=data['events'];core=contact.initial_core()
    states={event['id']:event_state(core,event) for event in events}
    anchor=states['2026-03-03'];rows=[]
    for event in events:
        s=states[event['id']]
        # One shared (constant) longitude origin cancels within each change.
        # These are comparisons, not state changes or model reinitialization.
        ds=wrap((s['source_sun_deg']-anchor['source_sun_deg'])-(s['nasa_sun_ss_plane_deg']-anchor['nasa_sun_ss_plane_deg']))
        dm=wrap((s['source_moon_deg']-anchor['source_moon_deg'])-(s['nasa_moon_ss_plane_deg']-anchor['nasa_moon_ss_plane_deg']))
        relative=wrap(dm-ds)
        radius=event['moon_semidiameter_arcmin'];hp=event['moon_horizontal_parallax_arcmin']
        reverse=reverse_scaling(radius,hp)
        row={'id':event['id'],'kind':event['kind'],'nasa_reference_ut':event['at_ut']+'Z',
          'nasa_predicted_moon_radius_arcmin':radius,'nasa_predicted_lunar_hp_arcmin':hp,
          'source_moon_radius_arcmin':s['source_moon_semidiameter_arcmin'],
          'source_minus_nasa_moon_radius_arcmin':s['source_moon_semidiameter_arcmin']-radius,
          'source_true_lunar_motion_deg_per_day':s['source_true_lunar_motion_deg_per_day'],
          'source_lunar_node_deg':s['source_node_deg'],'reverse_scaling':reverse,
          'change_relative_to_march_common_frame_deg':{'sun':ds,'moon':dm,'moon_minus_sun':relative}}
        LOG.info('%s %s radius source=%+.5f NASA=%+.5f q_from_radius=%.6f q_from_hp=%.6f sun_change=%+.5f moon_change=%+.5f',event['id'],event['kind'],s['source_moon_semidiameter_arcmin'],radius,reverse['q_implied_by_nasa_moon_radius'],reverse['q_implied_by_nasa_hp_proxy'],ds,dm)
        rows.append(row)
    return {'status':'REVERSE_IDENTIFIABILITY_TRACE_NOT_A_CALIBRATION',
       'scope':'SS IV.1–5 and source manda; NASA geocentric eclipse predictions at four dates. March source state is NASA-reference initialized; source parameters, constants, epoch, and baseline are unchanged.',
       'fixtures':data,'comparison_rows':rows,
       'limitations':['NASA model values are predictions, not independent measurements. All four dates share NASA model assumptions, including its lunar-radius convention.',
          'NASA equatorial horizontal parallax and the SS sūcī linear Earth-radius proxy are not exactly the same observable. The reverse q comparison is conditional on treating them as approximately comparable.',
          'NASA RA/declination are rotated into an assumed SS plane; equinox, plane and time conventions remain uncertain. One common origin is removed using March, so these are changes, not absolute SS-minus-NASA longitudes.',
          'The two implied q values are diagnostic inverse inputs, not new constants or proof of a unique source implementation error.',
          'The March eclipse source state used NASA predicted geometry, so March comparisons are not independent and do not validate the Kali epoch.']}

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--debug',action='store_true');args=p.parse_args()
    logging.basicConfig(level=logging.INFO if args.debug else logging.WARNING)
    print(json.dumps(run(),indent=2))
