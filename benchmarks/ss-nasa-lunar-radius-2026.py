#!/usr/bin/env python3
"""SS lunar disk/parallax proxy and manda phase vs NASA catalogue predictions.

NASA coordinates and parallax are reference model predictions. The March
source state is reference-initialized. No SS constants are calibrated, and no
observer location or third-party ephemeris library is used.
"""
import argparse
import importlib.util
import json
import logging
import math
from fractions import Fraction
from pathlib import Path
from ss_accuracy import r94_workflows as r
from ss_recovered import ss_source_eclipse_rules as iv
from ss_recovered.ss_geometry_disks import disks

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('phase_trace',ROOT/'benchmarks/ss-nasa-phase-node-trace-2026.py')
phase=importlib.util.module_from_spec(spec);spec.loader.exec_module(phase)
node=phase.node
LOG=logging.getLogger('ss.audit.lunar_radius_2026')
APSIDES=ROOT/'research/ss-accuracy/NASA_SKYCAL_APSIDES_2026.json'

# NASA predicted apparent Moon semidiameter and equatorial HP, in arcminutes,
# at the two NASA greatest-eclipse instants.
ECLIPSES=(
    {'id':'2026-03-03','at':'2026-03-03T11:33:37','nasa_moon_radius_arcmin':15+37/60,
     'nasa_lunar_hp_arcmin':57+18.7/60,'source':'https://eclipse.gsfc.nasa.gov/LEplot/LEplot2001/LE2026Mar03T.pdf'},
    {'id':'2026-08-28','at':'2026-08-28T04:12:49','nasa_moon_radius_arcmin':15+18.2/60,
     'nasa_lunar_hp_arcmin':56+9.9/60,'source':'https://eclipse.gsfc.nasa.gov/LEplot/LEplot2001/LE2026Aug28P.pdf'}
)


def radius_row(core,event):
    t=node.nasa.julian(event['at']);vm=core.speed(t,'Moon');vs=core.speed(t,'Sun')
    if not 0<vs<vm:raise ValueError('positive ordered source motions required')
    sun=iv.corrected_diameter(iv.SUN_D,vs,float(r.RATES['Sun']))
    sh=iv.shadow_diameter(sun,vm,float(r.RATES['Moon']))
    # sūcī/15 is Earth's source-projected diameter in arcminutes. Its
    # half is a source small-angle Earth-radius proxy, not NASA equatorial HP.
    earth_proxy=float(sh['suci_yojana'])/30
    moon_radius=disks(vs/float(r.RATES['Sun']),vm/float(r.RATES['Moon']))['moon_deg']*30
    ss_ratio=iv.MOON_D/iv.EARTH_D
    hp=event['nasa_lunar_hp_arcmin'];mr=event['nasa_moon_radius_arcmin'];nasa_ratio=mr/hp
    # Identity, not a physical separation of independently measured causes.
    scale_term=ss_ratio*(earth_proxy-hp)
    ratio_term=(ss_ratio-nasa_ratio)*hp
    return {'id':event['id'],'nasa_predicted_greatest_ut':event['at']+'Z',
      'source_moon_radius_arcmin':moon_radius,'nasa_predicted_moon_radius_arcmin':mr,
      'source_earth_radius_proxy_arcmin':earth_proxy,'nasa_equatorial_lunar_hp_arcmin':hp,
      'source_moon_earth_diameter_ratio':ss_ratio,'nasa_angular_radius_to_parallax_ratio':nasa_ratio,
      'source_minus_nasa_moon_radius_arcmin':moon_radius-mr,
      'algebraic_radius_difference_terms_arcmin':{'scale_proxy_term':scale_term,'moon_to_earth_ratio_term':ratio_term},
      'source_lunar_true_deg_per_day':vm,'source_lunar_mean_deg_per_day':float(r.RATES['Moon']),
      'reference':event['source'],
      'qualification':'SS sūcī Earth-radius angular proxy is linearized and not identical to NASA equatorial horizontal parallax. Decomposition is algebraic, not separate physical measurements.'}


def apsis_row(core,when,kind):
    if kind not in ('APOGEE','PERIGEE'):raise ValueError('apogee or perigee required')
    t=node.nasa.julian(when);p=core.reduced(t);target=0 if kind=='APOGEE' else 180
    residual=phase.wrap(p['Moon']-p['Moon.apsis']-target)
    rate=float(r.RATES['Moon']-r.RATES['Moon.apsis'])
    days=-residual/rate
    if abs(days)>7:raise ValueError('source proxy too far from reference event')
    return {'nasa_predicted_utc_minute':when+'Z','kind':kind,
      'source_mean_anomaly_minus_target_deg':residual,
      'source_mean_apsis_alignment_nominal_ut':node.nasa.iso(t+Fraction(str(days))),
      'source_alignment_minus_nasa_hours':days*24,
      'qualification':'Source mean-longitude/mandocca alignment is a proxy, not the same definition as NASA physical radial apsis.'}


def interval_rates(source_intervals):
    rows=[]
    for x in source_intervals:
        d=x['elapsed_days'];drift_deg=x['residual_change_arcmin']/60
        reference=180/d;source=(180+drift_deg)/d
        rows.append({'from_nasa_utc_minute':x['from_nasa_utc_minute'],
          'to_nasa_utc_minute':x['to_nasa_utc_minute'],
          'nasa_mean_phase_rate_deg_per_day':reference,
          'source_mean_phase_rate_same_interval_deg_per_day':source,
          'source_minus_nasa_deg_per_day':source-reference,
          'qualification':'Rates averaged between consecutive NASA phase instants; NASA times rounded to minutes and reference target assumed half a circle.'})
    return rows


def run():
    core=phase.contact.initial_core();fixture=json.loads(APSIDES.read_text(encoding='utf8'))
    radii=[radius_row(core,event) for event in ECLIPSES]
    apsides=[apsis_row(core,*event) for event in fixture['events']]
    prior=json.loads((ROOT/'research/ss-accuracy/NASA_MANDA_MOTION_TRACE_2026.json').read_text(encoding='utf8'))
    rates=interval_rates(prior['phase_intervals'])
    for x in radii:LOG.info('event=%s SS moon radius %.5f NASA %.5f arcmin; proxy scale term=%+.5f ratio term=%+.5f',x['id'],x['source_moon_radius_arcmin'],x['nasa_predicted_moon_radius_arcmin'],*x['algebraic_radius_difference_terms_arcmin'].values())
    for x in apsides:LOG.info('NASA %s %s source apsis-alignment offset=%+.3f h',x['nasa_predicted_utc_minute'],x['kind'],x['source_alignment_minus_nasa_hours'])
    return {'status':'DIAGNOSTIC_REMAINING_ERRORS_OPEN',
      'scope':'SS disk and mean apsis rules; Burgess commentary; NASA predicted lunar geometry and SKYCAL. No SS constant, baseline, observer location or external ephemeris library changed.',
      'lunar_radius_comparison':radii,'source_apsis_alignment_vs_nasa_predicted_distance_extrema':apsides,
      'source_vs_nasa_interval_mean_elongation_rates':rates,
      'limitations':['NASA geocentric radii, parallax and apsides are predictions, not measured observations.',
        'March source state is initialized using NASA predicted geometry; the results do not validate the Kali epoch.',
        'SS sūcī small-angle Earth-radius proxy and NASA equatorial horizontal parallax are not identical: flattening, geometry and approximations remain.',
        'A fixed source mean-apsis alignment is not equivalent to the physical radial extremum predicted by NASA, and inferred differences cannot be assigned uniquely to manda error.',
        'Radius terms are an algebraic identity under the chosen proxy and do not establish independently measured physical causal contributions.']}

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--debug',action='store_true');args=p.parse_args()
    logging.basicConfig(level=logging.INFO if args.debug else logging.WARNING)
    print(json.dumps(run(),indent=2))
