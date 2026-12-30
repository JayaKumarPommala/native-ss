#!/usr/bin/env python3
"""Trace interval phase residuals and SS II.47–49 daily-motion alternatives.

NASA is a predicted, minute-rounded reference. The II.47–49 disk arithmetic is
an opt-in diagnostic on the same initialized source state, not a replacement
of the baseline or its constants.
"""
import argparse
import importlib.util
import json
import logging
import math
from fractions import Fraction as Q
from pathlib import Path
from ss_accuracy import exact as e, planet_rules as pr, r94_workflows as r
from ss_recovered.ss_geometry_disks import disks

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('phase_node',ROOT/'benchmarks/ss-nasa-phase-node-trace-2026.py')
phase=importlib.util.module_from_spec(spec);spec.loader.exec_module(phase)
LOG=logging.getLogger('ss.audit.manda_motion_2026')
WITNESS='UNVE_R94_DECLARED'


def classical_motion(core,t,body):
    """Existing planet_rules II.47–49 reading on explicitly supplied state."""
    if body not in ('Sun','Moon'):raise ValueError('Sun or Moon required')
    p=core.reduced(t)
    data=pr.correction(body.upper(),'MANDA',p[body],p[body+'.apsis'],WITNESS)
    anomaly=data['argument_deg'];sample=e.sine_sample(anomaly,WITNESS)
    segment=sample['segment_index'];table=e.TABLES[WITNESS]
    mean=r.RATES[body]*60
    apsis=(r.RATES['Moon.apsis']*60 if body=='Moon' else Q(0))
    delta=Q(table[segment+1]-table[segment],225)*(mean-apsis)*data['epicycle_deg']/360
    traditional=mean+(delta if 90<=anomaly<270 else -delta)
    return {'traditional_arcmin_per_day':float(traditional),
            'centered_derivative_arcmin_per_day':core.speed(t,body)*60,
            'mean_arcmin_per_day':float(mean),'apsis_rate_subtracted_arcmin_per_day':float(apsis),
            'traditional_minus_derivative_arcmin_per_day':float(traditional)-core.speed(t,body)*60,
            'manda_argument_deg':float(anomaly),'jya_segment_index_zero_based':segment}


def phase_residual(core,t,kind):
    sun=core.corrected(t,'Sun');moon=core.corrected(t,'Moon')
    target=0 if kind=='NEW_MOON' else 180
    return phase.wrap(moon['longitude_deg']-sun['longitude_deg']-target)


def interval_trace(core,events):
    result=[]
    for (a,kind_a),(b,kind_b) in zip(events,events[1:]):
        if kind_a==kind_b:raise ValueError('expected alternating phase events')
        ta=phase.node.nasa.julian(a);tb=phase.node.nasa.julian(b)
        sun_a=core.corrected(ta,'Sun');sun_b=core.corrected(tb,'Sun')
        moon_a=core.corrected(ta,'Moon');moon_b=core.corrected(tb,'Moon')
        mean_delta=float((tb-ta)*(r.RATES['Moon']-r.RATES['Sun']))-180
        moon_delta=moon_b['manda_deg']-moon_a['manda_deg']
        sun_delta=-(sun_b['manda_deg']-sun_a['manda_deg'])
        first=phase_residual(core,ta,kind_a);last=phase_residual(core,tb,kind_b)
        reconstructed=phase.wrap(mean_delta+moon_delta+sun_delta)
        residual_change=phase.wrap(last-first)
        if abs(phase.wrap(reconstructed-residual_change))>1e-7:raise ArithmeticError('phase component identity failed')
        row={'from_nasa_utc_minute':a+'Z','to_nasa_utc_minute':b+'Z',
             'from_kind':kind_a,'to_kind':kind_b,'elapsed_days':float(tb-ta),
             'mean_relative_increment_minus_180_deg':mean_delta,
             'lunar_manda_change_deg':moon_delta,'negative_solar_manda_change_deg':sun_delta,
             'source_residual_start_arcmin':first*60,'source_residual_end_arcmin':last*60,
             'residual_change_arcmin':residual_change*60,
             'component_sum_change_arcmin':reconstructed*60}
        LOG.info('interval %s to %s residual change %+.3f arcmin mean=%+.4f moon_manda=%+.4f minus_sun_manda=%+.4f deg',a,b,row['residual_change_arcmin'],mean_delta,moon_delta,sun_delta)
        result.append(row)
    return result


def disk_trace(core,when):
    t=phase.node.nasa.julian(when);sun=classical_motion(core,t,'Sun');moon=classical_motion(core,t,'Moon')
    mean_s=float(r.RATES['Sun'])*60;mean_m=float(r.RATES['Moon'])*60
    ordinary=disks(sun['centered_derivative_arcmin_per_day']/mean_s,moon['centered_derivative_arcmin_per_day']/mean_m)
    traditional=disks(sun['traditional_arcmin_per_day']/mean_s,moon['traditional_arcmin_per_day']/mean_m)
    beta=abs(phase.latitude(core,t))
    def metrics(d,vs,vm):
        moon_radius=d['moon_deg']*30;umbra_radius=d['umbra_deg']*30
        inner=umbra_radius-moon_radius
        speed=vm-vs
        return {'moon_radius_arcmin':moon_radius,'umbra_radius_arcmin':umbra_radius,
                'inner_threshold_arcmin':inner,
                'fixed_chord_totality_minutes':phase.contact.chord_duration(beta,inner,speed)}
    out={'reference_instant':when+'Z','source_latitude_magnitude_arcmin':beta,'sun_motion':sun,'moon_motion':moon,
         'source_derivative_speed_geometry':metrics(ordinary,sun['centered_derivative_arcmin_per_day'],moon['centered_derivative_arcmin_per_day']),
         'ii47_49_speed_sensitivity_geometry':metrics(traditional,sun['traditional_arcmin_per_day'],moon['traditional_arcmin_per_day']),
         'qualification':'Two existing SS interpretations applied to the same input state; II.47–49 is a sensitivity, not a change to the baseline, and fixed-chord duration is not the iterated event prediction.'}
    LOG.info('SS speed at %s Sun difference=%+.5f Moon difference=%+.5f arcmin/day; totality chord source=%s traditional=%s minutes',when,sun['traditional_minus_derivative_arcmin_per_day'],moon['traditional_minus_derivative_arcmin_per_day'],out['source_derivative_speed_geometry']['fixed_chord_totality_minutes'],out['ii47_49_speed_sensitivity_geometry']['fixed_chord_totality_minutes'])
    return out


def run():
    fixture=json.loads(phase.FIXTURE.read_text(encoding='utf8'));core=phase.contact.initial_core()
    rows=interval_trace(core,fixture['phase_events'])
    # Include all NASA phase events in the speed trace; all share the same
    # March-derived state and unmodified source constants.
    speeds=[{'nasa_utc_minute':t+'Z','sun':classical_motion(core,phase.node.nasa.julian(t),'Sun'),
             'moon':classical_motion(core,phase.node.nasa.julian(t),'Moon')} for t,_ in fixture['phase_events']]
    return {'status':'DIAGNOSTIC_DISCREPANCIES_REMAIN_OPEN',
      'source':'SS I, II.34–49, IV.1–15; Raṅganātha and Burgess commentaries; NASA SKYCAL predicted events',
      'qualification':'March initialized from NASA predicted geometry; NASA phases are not measurements. No constants, epoch, baseline, external ephemeris library or observer location changed.',
      'phase_intervals':rows,'daily_motion_samples':speeds,
      'march_disk_sensitivity':disk_trace(core,'2026-03-03T11:33:37'),
      'august_disk_sensitivity':disk_trace(core,'2026-08-28T04:12:49'),
      'limitations':['Source mean and manda component changes sum to the residual difference, but NASA does not supply a unique corresponding mean/manda decomposition.',
        'Traditional II.47–49 and centered derivative are distinct definitions/approximations, not proof of an implementation bug.',
        'NASA event time rounding, plane mapping and R94 nominal-time-to-UTC convention remain unresolved.',
        'Fixed-chord disk sensitivity holds latitude and speeds fixed at one instant and is not the iterated contact prediction.']}

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--debug',action='store_true');args=p.parse_args()
    logging.basicConfig(level=logging.INFO if args.debug else logging.WARNING)
    print(json.dumps(run(),indent=2))
