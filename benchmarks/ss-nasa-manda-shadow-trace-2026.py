#!/usr/bin/env python3
"""SS manda consistency and inverse fixed-chord NASA shadow diagnostic.

All NASA inputs are predictions. March is NASA-state initialized. The
counterfactual contact decomposition is arithmetic only: no SS constants,
source state, observer location, or baseline is modified.
"""
import argparse
import importlib.util
import itertools
import json
import logging
import math
from pathlib import Path
from ss_accuracy import planet_rules as pr, r94_workflows as r

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('phase_trace',ROOT/'benchmarks/ss-nasa-phase-node-trace-2026.py')
phase=importlib.util.module_from_spec(spec);spec.loader.exec_module(phase)
LOG=logging.getLogger('ss.audit.manda_shadow_2026')


def infer_chord(outer_radius,inner_radius,outer_duration,inner_duration):
    """Constant-radius, straight chord: infer impact/speed from two durations.

    Radii arcmin; durations minutes; speed arcmin/min. Inputs must describe a
    total eclipse. This algebraic fit must not be mistaken for a measurement.
    """
    if not all(math.isfinite(x) for x in (outer_radius,inner_radius,outer_duration,inner_duration)):
        raise ValueError('finite chord inputs required')
    if not (outer_radius>inner_radius>0 and outer_duration>inner_duration>0):
        raise ValueError('ordered positive eclipse radii and durations required')
    ratio=(outer_duration/inner_duration)**2
    impact_sq=(ratio*inner_radius**2-outer_radius**2)/(ratio-1)
    if not 0<=impact_sq<inner_radius**2:
        raise ValueError('contact durations incompatible with fixed-chord geometry')
    impact=math.sqrt(impact_sq)
    speed=2*math.sqrt(outer_radius**2-impact_sq)/outer_duration
    return {'outer_radius_arcmin':outer_radius,'inner_radius_arcmin':inner_radius,
            'outer_duration_minutes':outer_duration,'inner_duration_minutes':inner_duration,
            'impact_parameter_arcmin':impact,'effective_speed_arcmin_per_minute':speed}


def inner_duration(state):
    radicand=state['inner_radius_arcmin']**2-state['impact_parameter_arcmin']**2
    if radicand<0 or state['effective_speed_arcmin_per_minute']<=0:raise ValueError('invalid inner contact geometry')
    return 2*math.sqrt(radicand)/state['effective_speed_arcmin_per_minute']


def paired_decomposition(source,reference):
    """Symmetric six-order arithmetic attribution; not a source correction."""
    keys=('inner_radius_arcmin','impact_parameter_arcmin','effective_speed_arcmin_per_minute')
    totals=dict.fromkeys(keys,0.0)
    for order in itertools.permutations(keys):
        s={key:source[key] for key in keys};previous=inner_duration(s)
        for key in order:
            s[key]=reference[key];now=inner_duration(s)
            totals[key]+=(now-previous)/6;previous=now
    return {'reference_minus_source_minutes':inner_duration(reference)-inner_duration(source),
            'symmetric_order_average_minutes':totals,
            'qualification':'All six orders of changing three inferred diagnostic inputs; not an independent prediction or an instruction to change SS constants.'}


def correction_check(core,fixture):
    samples=[];max_gap=0.0
    for when,_ in fixture['phase_events']:
        t=phase.node.nasa.julian(when);p=core.reduced(t)
        for body in ('Sun','Moon'):
            actual=core.manda_correction(p[body],p[body+'.apsis'],body)
            source=float(pr.correction(body.upper(),'MANDA',p[body],p[body+'.apsis'],'UNVE_R94_DECLARED')['equation_deg'])
            gap=(actual-source)*60;max_gap=max(max_gap,abs(gap))
            samples.append({'nasa_phase_utc':when+'Z','body':body,'source_manda_arcmin':actual*60,'independent_routine_difference_arcmin':gap})
    boundary=[]
    for body in ('Sun','Moon'):
        for angle in (0,1,89,90,91,179,180,181,269,270,271,359):
            actual=core.manda_correction(0,angle,body)
            reference=float(pr.correction(body.upper(),'MANDA',0,angle,'UNVE_R94_DECLARED')['equation_deg'])
            boundary.append({'body':body,'apsis_minus_mean_deg':angle,'difference_arcmin':(actual-reference)*60})
            max_gap=max(max_gap,abs((actual-reference)*60))
    return {'phase_samples':samples,'quadrant_samples':boundary,'max_abs_difference_arcmin':max_gap,
            'qualification':'Separate software routines share the same jyā witness and source arithmetic; agreement checks consistency, not an independent manuscript authentication or astronomical accuracy.'}


def phase_curvature(rows):
    """Remove straight time interpolation locally; not a fit or correction."""
    output=[]
    for i in range(1,len(rows)-1,2):
        a,b,c=rows[i-1:i+2]
        if (a['kind'],b['kind'],c['kind'])!=('FULL_MOON','NEW_MOON','FULL_MOON'):
            raise ValueError('expected full/new/full phase sequence')
        ta,tb,tc=(phase.node.nasa.julian(x['nasa_utc_minute'].removesuffix('Z')) for x in (a,b,c))
        f=float((tb-ta)/(tc-ta))
        linear=(1-f)*a['source_minus_nasa_minutes']+f*c['source_minus_nasa_minutes']
        output.append({'nasa_new_moon_utc':b['nasa_utc_minute'],
            'source_minus_nasa_minutes':b['source_minus_nasa_minutes'],
            'linear_between_adjacent_full_residuals_minutes':linear,
            'new_minus_interpolated_full_residual_minutes':b['source_minus_nasa_minutes']-linear})
    return output


def run():
    fixture=json.loads(phase.FIXTURE.read_text(encoding='utf8'))
    core=phase.contact.initial_core()
    march=phase.node.EVENTS['march'];tm=phase.node.nasa.julian(march['at'])
    point=phase.node.nasa.point(core,tm,'LUNAR')
    contacts=phase.node.evaluate(core,march['at'])['contacts']
    if len(contacts['outer_umbral'])!=2 or len(contacts['inner_totality'])!=2:raise RuntimeError('expected March total eclipse contacts')
    mins=phase.contact.minute_difference
    source=infer_chord((point['source_umbra_diameter_arcmin']+point['source_moon_diameter_arcmin'])/2,
      (point['source_umbra_diameter_arcmin']-point['source_moon_diameter_arcmin'])/2,
      mins(contacts['outer_umbral'][1],contacts['outer_umbral'][0]),
      mins(contacts['inner_totality'][1],contacts['inner_totality'][0]))
    # NASA's predicted radius and lunar semidiameter at greatest eclipse.
    ur=.6983*60;mr=15+37/60
    nasa=infer_chord(ur+mr,ur-mr,mins('2026-03-03T13:17:10','2026-03-03T09:50:00'),
                     mins('2026-03-03T12:02:45','2026-03-03T11:04:26'))
    decomposition=paired_decomposition(source,nasa)
    rows=[phase.phase_row(core,*event) for event in fixture['phase_events']]
    curvature=phase_curvature(rows)
    check=correction_check(core,fixture)
    LOG.info('source impact=%.6f reference impact=%.6f arcmin; relative speeds %.6f vs %.6f arcmin/min',source['impact_parameter_arcmin'],nasa['impact_parameter_arcmin'],source['effective_speed_arcmin_per_minute'],nasa['effective_speed_arcmin_per_minute'])
    LOG.info('duration differences by inner radius, impact, speed: %s',decomposition['symmetric_order_average_minutes'])
    for x in curvature:LOG.info('new moon %s relative to adjacent full-moon residual interpolation=%+.2f min',x['nasa_new_moon_utc'],x['new_minus_interpolated_full_residual_minutes'])
    return {'status':'DIAGNOSTIC_DISCREPANCIES_UNRESOLVED',
        'qualification':'NASA predicted inputs, March source initialized from NASA geometry; no observer, changed SS constant, external ephemeris, or baseline change.',
        'march_source_chord_inferred_from_own_contacts':source,'march_nasa_chord_inferred_from_predicted_contacts':nasa,
        'nasa_published_axis_arcmin':.3596*60,'source_minimum_center_separation_nominal_ut':contacts['minimum_source_center_separation_utc_nominal'],
        'symmetric_duration_decomposition':decomposition,'phase_alternation':curvature,'source_manda_consistency':check,
        'limitations':['Inferred impact and speed use the same input contact durations, radii, and fixed straight-chord model; reproducing those durations is not independent validation.',
          'The source March state was initialized with NASA predicted geometry, so near agreement of impact parameters is not an independent prediction.',
          'The six-order decomposition is descriptive and model-dependent; NASA shadow radius includes its own shadow treatment and does not identify a historical SS error.',
          'Removing a local linear trend from predicted phase-time residuals is an arithmetic comparison, not a new SS formula or proof of a particular physical cause.',
          'Reference-plane and time convention, contact rounding, and variable disk and motion effects remain.']}

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--debug',action='store_true');args=p.parse_args()
    logging.basicConfig(level=logging.INFO if args.debug else logging.WARNING)
    print(json.dumps(run(),indent=2))
