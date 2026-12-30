#!/usr/bin/env python3
"""Reverse the existing SS lunar manda against NASA's predicted coordinates.

Candidate apsides are diagnostic possibilities, not updated source constants,
state, actual observations or independent validation. No observer is used.
"""
import argparse
import importlib.util
import json
import logging
import math
from pathlib import Path
from scipy.optimize import brentq
from ss_recovered import ss_source_eclipse_rules as iv

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('reverse_trace',ROOT/'benchmarks/ss-nasa-reverse-geometry-2026.py')
reverse=importlib.util.module_from_spec(spec);spec.loader.exec_module(reverse)
node=reverse.node
LOG=logging.getLogger('ss.audit.inverse_manda_2026')


def circular_difference(a,b):return (a-b+180)%360-180


def inverse_manda_quadrants(core,moon_mean,requested):
    """Solve the existing selected jya manda in each monotonic quadrant.

    Return circular apsis candidates. This is a source-formula inverse, not an
    instruction to apply the candidates or a historical apsis reconstruction.
    """
    if not all(math.isfinite(x) for x in (moon_mean,requested)):
        raise ValueError('finite lunar mean and requested correction required')
    def correction(offset):return core.manda_correction(moon_mean,(moon_mean+offset)%360,'Moon')
    max_value=correction(90);min_value=correction(270)
    tol=1e-9
    if requested<min_value-tol or requested>max_value+tol:
        return {'status':'OUTSIDE_SOURCE_MANDA_RANGE','candidate_apsides_deg':[],
                'source_minimum_correction_deg':min_value,'source_maximum_correction_deg':max_value}
    if abs(requested)<tol:offsets=[0.,180.]
    elif abs(requested-max_value)<tol:offsets=[90.]
    elif abs(requested-min_value)<tol:offsets=[270.]
    else:
        bounds=((0.,90.),(90.,180.)) if requested>0 else ((180.,270.),(270.,360.))
        offsets=[brentq(lambda x:correction(x)-requested,lo,hi,xtol=1e-10) for lo,hi in bounds]
    return {'status':'SOLVED_QUADRANTS','candidate_apsides_deg':sorted((moon_mean+v)%360 for v in offsets),
            'source_minimum_correction_deg':min_value,'source_maximum_correction_deg':max_value}


def rounded_hp_gap(semidiameter,hp,half_unit_arcseconds=.05):
    """Printed 0.1-arcsecond resolution only; not model uncertainty."""
    if not all(math.isfinite(x) and x>0 for x in (semidiameter,hp,half_unit_arcseconds)):
        raise ValueError('positive finite input required')
    half=half_unit_arcseconds/60;ratio=iv.MOON_D/iv.EARTH_D
    center=hp-semidiameter/ratio
    uncertainty=half+half/ratio
    return {'nasa_hp_minus_hp_implied_by_radius_arcmin':center,
            'rounding_only_interval_arcmin':[center-uncertainty,center+uncertainty],
            'assumed_printing_increment_arcseconds':2*half_unit_arcseconds,
            'qualification':'NASA HP vs SS linearized sūcī proxy assumed comparable; interval addresses displayed rounding only, not physical, frame, model, or source uncertainty.'}


def run():
    data=json.loads(reverse.FIXTURE.read_text(encoding='utf8'));events=data['events'];core=reverse.contact.initial_core()
    anchor=next(e for e in events if e['id']=='2026-03-03')
    t=node.nasa.julian(anchor['at_ut']);anchor_sun=core.corrected(t,'Sun')['longitude_deg']
    nasa_anchor_sun=node.source_plane(anchor['sun_ra_hours'],anchor['sun_dec_deg'])[0]
    # Common reference origin only; neither the source state nor constants
    # are changed. March source state was already NASA-initialized.
    common_origin=circular_difference(anchor_sun,nasa_anchor_sun)
    rows=[]
    for ev in events:
        t=node.nasa.julian(ev['at_ut']);p=core.reduced(t)
        nasa_moon=node.source_plane(ev['moon_ra_hours'],ev['moon_dec_deg'])[0]
        requested=circular_difference(nasa_moon+common_origin,p['Moon'])
        current=core.manda_correction(p['Moon'],p['Moon.apsis'],'Moon')
        inv=inverse_manda_quadrants(core,p['Moon'],requested)
        candidates=[{'apsis_deg':x,'candidate_minus_source_apsis_deg':circular_difference(x,p['Moon.apsis']),
                     'replay_manda_deg':core.manda_correction(p['Moon'],x,'Moon')}
                    for x in inv['candidate_apsides_deg']]
        gap=rounded_hp_gap(ev['moon_semidiameter_arcmin'],ev['moon_horizontal_parallax_arcmin'])
        row={'id':ev['id'],'kind':ev['kind'],'nasa_reference_ut':ev['at_ut']+'Z',
             'source_mean_moon_deg':p['Moon'],'source_apsis_deg':p['Moon.apsis'],
             'source_manda_deg':current,'reference_conditioned_manda_deg':requested,
             'reference_conditioned_minus_source_manda_deg':circular_difference(requested,current),
             'inverse_status':inv['status'],'candidate_apsides':candidates,
             'source_manda_range_deg':[inv['source_minimum_correction_deg'],inv['source_maximum_correction_deg']],
             'radius_parallax_reverse_gap':gap}
        LOG.info('%s %s reference-conditioned manda=%+.6f source=%+.6f inverse branches=%d hp proxy gap=%+.4f arcmin',ev['id'],ev['kind'],requested,current,len(candidates),gap['nasa_hp_minus_hp_implied_by_radius_arcmin'])
        rows.append(row)
    return {'status':'DIAGNOSTIC_INVERSE_BRANCHES_NOT_A_CALIBRATION',
      'qualification':'SS jya source formula and NASA model predictions; four geocentric eclipse instants. Source March state is NASA-initialized; no constants, source state, observer, epoch or baseline is changed.',
      'source_diameter_ratio':iv.MOON_D/iv.EARTH_D,'results':rows,
      'limitations':['NASA values are model predictions, not independently measured observations.',
        'NASA coordinates are mapped to an assumed SS plane and a single common March origin; frame/time effects are not bounded by the inverse.',
        'March source state was reference-initialized; its inverse cannot independently certify the epoch or branch.',
        'Each event has independent conditional candidates; a candidate is not evidence that a physical apsis follows it, nor can candidates be installed as a correction without calibration.',
        'Rounding-only HP intervals do not account for the non-equivalence of NASA equatorial HP and source linearized sūcī or other model errors.',
        'The quadrant solver uses the selected jyā-manda witness and verifies the equation, not other readings or physical correctness.']}

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--debug',action='store_true');args=p.parse_args()
    logging.basicConfig(level=logging.INFO if args.debug else logging.WARNING)
    print(json.dumps(run(),indent=2))
