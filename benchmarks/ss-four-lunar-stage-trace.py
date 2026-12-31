#!/usr/bin/env python3
"""Trace the four recorded lunar classification mismatches source stage by stage.

The NASA catalog provides event-window labels only. Qualitative observations
are compared after source computation. Boundary distances are frozen-state
sensitivity diagnostics, not changes to source phases or constants.
"""
import argparse
import importlib.util
import json
import logging
from fractions import Fraction as Q
from pathlib import Path
from ss_accuracy import diagnostics as diag, exact as e, planet_rules as pr, r94_workflows as r
from ss_recovered import ss_source_eclipse_rules as iv

ROOT=Path(__file__).resolve().parents[1]
FIXTURE=ROOT/'research/ss-accuracy/RECORDED_LUNAR_ECLIPSES_2024_2026_INPUT.json'
spec=importlib.util.spec_from_file_location('lunar_trace_base',ROOT/'benchmarks/ss-nasa-eclipses-2026.py')
base=importlib.util.module_from_spec(spec);spec.loader.exec_module(base)
W='UNVE_R94_DECLARED'
CASES=('2024-09-18','2025-03-14','2025-09-07','2026-08-28')


def wrap(v):return (v+180)%360-180

def source_alpha(threshold):
    """II.33 inverse of II.57 with source radius and fixed max viksepa."""
    return float(e.inverse_sine_jya(Q(str(threshold))*e.RADIUS/pr.BETA['MOON'],W)['principal_arc_degrees'])


def event(ev,core):
    ref=base.julian(ev['nasa_greatest_ut'])
    sess=r.Session(str(ref-2),str(ref+2),W,manda_witness=W)
    syzygies=sess.events('FULL_MOON')['events']
    if len(syzygies)!=1:raise RuntimeError('one source opposition expected')
    mid=syzygies[0]['jd'];p=core.reduced(mid);mo=core.corrected(mid,'Moon');su=core.corrected(mid,'Sun')
    d=mid-r.EPOCH;initial=core.reduced(r.EPOCH)
    node_clock=float((Q(str(initial['Rahu']))+d*r.RATES['Rahu'])%360)
    apsis_clock=float((Q(str(initial['Moon.apsis']))+d*r.RATES['Moon.apsis'])%360)
    m=pr.correction('MOON','MANDA',p['Moon'],p['Moon.apsis'],W)
    beta=pr.latitude_from_stage('MOON',mo['longitude_deg'],p['Rahu'],W)
    point=base.point(core,mid,'LUNAR')
    vm=core.speed(mid,'Moon');vs=core.speed(mid,'Sun')
    ds=iv.corrected_diameter(iv.SUN_D,vs,float(r.RATES['Sun']))
    dm=iv.lunar_angular_diameter(iv.corrected_diameter(iv.MOON_D,vm,float(r.RATES['Moon'])))
    shadow=iv.shadow_diameter(ds,vm,float(r.RATES['Moon']))
    inner=(shadow['diameter_arcmin']-dm)/2;outer=(shadow['diameter_arcmin']+dm)/2
    u=wrap(mo['longitude_deg']-p['Rahu'])
    signed_nearest=(u+90)%180-90
    inside=source_alpha(inner);outside=source_alpha(outer)
    observed=ev['reference_type']
    if observed=='TOTAL':needed=max(0.,abs(signed_nearest)-inside);boundary='INNER_TO_ENTER'
    elif abs(signed_nearest)<inside:needed=inside-abs(signed_nearest);boundary='INNER_TO_EXIT'
    elif abs(signed_nearest)>outside:needed=abs(signed_nearest)-outside;boundary='OUTER_TO_ENTER'
    else:needed=0.;boundary='ALREADY_PARTIAL_AT_OPPOSITION'
    checks={'node_clock_residual_arcsec':wrap(p['Rahu']-node_clock)*3600,
            'mandocca_clock_residual_arcsec':wrap(p['Moon.apsis']-apsis_clock)*3600,
            'manda_equation_residual_arcsec':(mo['manda_deg']-float(m['equation_deg']))*3600,
            'longitude_identity_residual_arcsec':wrap(mo['longitude_deg']-p['Moon']-mo['manda_deg'])*3600,
            'latitude_residual_arcmin':point['source_lunar_latitude_arcmin']-float(beta['latitude_arcmin']),
            'moon_diameter_residual_arcmin':point['source_moon_diameter_arcmin']-dm,
            'shadow_diameter_residual_arcmin':point['source_umbra_diameter_arcmin']-shadow['diameter_arcmin']}
    if max(abs(x) for x in checks.values())>1e-5:raise ArithmeticError('source-stage identities disagree')
    out={'id':ev['id'],'photographic_record':ev['observed_record'],'reported_type':observed,
         'nasa_predicted_greatest_ut':ev['nasa_greatest_ut']+'Z',
         'source_opposition_nominal_ut_like':base.iso(mid),
         'source_kali_elapsed_civil_days':float(d),
         'initial_node_kali0_deg':initial['Rahu'],'initial_lunar_mandocca_kali0_deg':initial['Moon.apsis'],
         'pata_revolutions_per_mahayuga':e.REV['MOON_NODE'],'mandocca_revolutions_per_mahayuga':e.REV['MOON_APOGEE'],
         'source_lunar_mean_deg':p['Moon'],'source_lunar_mandocca_deg':p['Moon.apsis'],
         'source_lunar_manda_deg':mo['manda_deg'],'source_lunar_true_deg':mo['longitude_deg'],
         'source_sun_true_deg':su['longitude_deg'],'source_node_deg':p['Rahu'],
         'manda_anomaly_apsis_minus_mean_deg':float(m['argument_deg']),
         'manda_jya':float(m['jya']),'manda_epicycle_deg':float(m['epicycle_deg']),
         'manda_bhujaphala_jya':float(m['bhujaphala_jya']),
         'moon_minus_node_deg':(mo['longitude_deg']-p['Rahu'])%360,
         'signed_distance_to_nearest_node_deg':signed_nearest,
         'latitude_jya':float(e.sine_sample(str(mo['longitude_deg']-p['Rahu']),W)['jya']),
         'source_latitude_arcmin':float(beta['latitude_arcmin']),
         'sun_daily_deg_per_civil_day':vs,'moon_daily_deg_per_civil_day':vm,
         'corrected_solar_diameter_yojana':ds,'source_moon_diameter_arcmin':dm,
         'source_earth_corrected_yojana':shadow['suci_yojana'],
         'source_shadow_taper_yojana':shadow['taper_yojana'],
         'source_umbra_diameter_arcmin':shadow['diameter_arcmin'],
         'source_inner_radius_arcmin':inner,'source_outer_radius_arcmin':outer,
         'source_opposition_planar_classification':point['source_planar_stage'],
         'fixed_geometry_inner_node_distance_deg':inside,'fixed_geometry_outer_node_distance_deg':outside,
         'diagnostic_boundary':boundary,'fixed_geometry_min_node_distance_change_deg':needed,
         'source_identity_checks':checks,
         'qualification':'All source values at source opposition. Boundary difference holds all other source values fixed and is not a physical measurement, a correction to apply, or an event-wide proof.'}
    diag.event('lunar.four.stage',logging.DEBUG,event_id=ev['id'],trace=out)
    return out


def run(path):
    fixture=json.loads(FIXTURE.read_text(encoding='utf8'))
    lookup={ev['id']:ev for ev in fixture['events']};core=r.Core(W,manda_witness=W)
    with diag.json_log(path,detail=True):
        with diag.trace('lunar.four.audit',stage='source_stages'):
            rows=[event(lookup[key],core) for key in CASES]
    return {'status':'FOUR_DISCREPANCIES_UNRESOLVED','witness':W,'events':rows,
            'limitations':['Identities cross-check source implementations sharing a witness and initial phase; they are not an independent astronomical accuracy proof.',
             'SS II.57 and IV.1–15 do not uniquely identify a physical correction from qualitative eclipse photos.',
             'NASA predicted greatest times choose windows only; contact times, eclipse planes and source nominal times have different conventions.',
             'Inverse-jyā threshold distances are held-fixed sensitivities, not fitted or applied corrections.',
             'No source constant, original baseline, epoch, observer location or Swiss data are changed.']}

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--log',required=True)
    print(json.dumps(run(p.parse_args().log),indent=2))
