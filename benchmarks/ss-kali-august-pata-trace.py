#!/usr/bin/env python3
"""Trace native Kali lunar phase/node and compare NASA 2026 August geometry.

NASA's printed coordinates are post-hoc reference predictions. The SS-plane
rotation and equivalent node-angle inverse are diagnostic approximations;
neither NASA coordinates nor inferred angles initialize or correct the core.
"""
import argparse
import importlib.util
import json
import logging
from fractions import Fraction as Q
from pathlib import Path
from ss_accuracy import diagnostics as diag, exact, r94_workflows as r
from ss_recovered import ss_source_eclipse_rules as iv

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('kali_window',ROOT/'benchmarks/ss-kali-root-window-2026.py')
prev=importlib.util.module_from_spec(spec);spec.loader.exec_module(prev)
node=prev.node
W='UNVE_R94_DECLARED'


def wrap(x):return (x+180)%360-180


def state(core,t,label):
    phases=core.reduced(t);moon=core.corrected(t,'Moon');sun=core.corrected(t,'Sun')
    argument=wrap(moon['longitude_deg']-phases['Rahu'])
    beta=iv.lunar_latitude_for_core(core,moon['longitude_deg'],phases['Rahu'])
    out={'label':label,'jd_nominal':str(t),'elapsed_days_since_kali':str(t-r.EPOCH),
         'mean_sun_deg':phases['Sun'],'mean_moon_deg':phases['Moon'],
         'solar_mandocca_deg':phases['Sun.apsis'],'lunar_mandocca_deg':phases['Moon.apsis'],
         'lunar_pata_deg':phases['Rahu'],'solar_manda_deg':sun['manda_deg'],
         'lunar_manda_deg':moon['manda_deg'],'true_sun_deg':sun['longitude_deg'],
         'true_moon_deg':moon['longitude_deg'],'moon_minus_node_deg':argument,
         'source_phase_from_opposition_arcmin':wrap(moon['longitude_deg']-sun['longitude_deg']-180)*60,
         'source_latitude_arcmin':beta}
    diag.event('audit.august.source_state',logging.DEBUG,state=out)
    return out


def run(logfile):
    core=r.Core(W,manda_witness=W);event=node.EVENTS['august'];t=node.nasa.julian(event['at'])
    session=r.Session(str(t-2),str(t+2),W,manda_witness=W)
    with diag.json_log(logfile,detail=True):
        with diag.trace('audit',stage='august_kali_pata'):
            roots=session.events('FULL_MOON')['events']
            if len(roots)!=1:raise RuntimeError('expected one source opposition')
            root=roots[0]['jd']
            checkpoints=[state(core,r.EPOCH,'kali_0')]
            for year in (1800,1900,2000):
                checkpoints.append(state(core,node.nasa.julian(f'{year}-01-01T00:00:00'),str(year)))
            src_opp=state(core,root,'source_opposition')
            src_ref=state(core,t,'nasa_greatest_same_nominal_time')
            window=r.lunar_window_audit(str(root),r.AXIS,latitude_witness=W,manda_witness=W,motion_mode='SS_II_47_49')
            inp=window['window'];threshold=inp['inner_threshold_arcmin']
            if threshold is None or not 0<threshold<270:raise ValueError('unsupported source totality threshold')
            boundary=float(exact.inverse_sine_jya(Q(str(threshold))*exact.RADIUS/270,W)['principal_arc_degrees'])
            arg=src_opp['moon_minus_node_deg'];node_distance=min(abs(arg),abs(180-abs(arg)))
            nasa=node.reference_state(event)
            nasa_x=wrap(nasa['elongation_deg']-180)*60
            nasa_beta=nasa['relative_latitude_arcmin']
            diagnostic={'source_inner_threshold_arcmin':threshold,
                 'source_opposition_argument_deg':arg,
                 'source_node_distance_deg':node_distance,
                 'source_totality_limit_node_distance_deg':boundary,
                 'source_argument_increase_to_threshold_deg':max(0,boundary-node_distance),
                 'qualification':'Fixed source sizes at source opposition; a node-distance boundary, not a recovered physical node or correction to the model.'}
            comparison={'nasa_predicted_greatest_ut':event['at']+'Z',
                'source_phase_arcmin':src_ref['source_phase_from_opposition_arcmin'],
                'nasa_plane_phase_arcmin':nasa_x,
                'source_minus_nasa_phase_arcmin':wrap((src_ref['source_phase_from_opposition_arcmin']-nasa_x)/60)*60,
                'source_lunar_latitude_arcmin':src_ref['source_latitude_arcmin'],
                'nasa_projected_relative_latitude_proxy_arcmin':nasa_beta,
                'source_minus_nasa_latitude_proxy_arcmin':src_ref['source_latitude_arcmin']-nasa_beta,
                'nasa_solar_latitude_in_ss_plane_deg':nasa['solar_latitude_in_ss_plane_deg'],
                'qualification':'NASA printed equatorial coordinates rotated into the fixed SS plane; beta_moon + beta_sun approximates shadow-axis latitude, not a directly measured lunar node or exact common frame.'}
            diag.event('audit.august.comparison',logging.DEBUG,comparison=comparison,boundary=diagnostic)
    return {'status':'FALSE_TOTALITY_UNRESOLVED','checkpoints':checkpoints,
         'source_opposition':src_opp,'same_nominal_time_comparison':src_ref,
         'nasa_comparison':comparison,'source_threshold_diagnostic':diagnostic,
         'source_minimum':inp['minimum'],'nasa_published_axis_arcmin':.4647*60,
         'nasa_type':'PARTIAL',
         'limitations':['Source model nominal date labels are assumed comparable to UT.',
           'NASA printed values are model predictions and are rounded.',
           'SS plane and NASA modern equator are not guaranteed identical reference frames.',
           'No NASA state initializes the source. No fixed constant, source phase or baseline is adjusted.',
           'Threshold calculation is a sensitivity in the source geometry; it does not identify a unique cause.']}


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--log',required=True);args=p.parse_args()
    print(json.dumps(run(args.log),indent=2))
