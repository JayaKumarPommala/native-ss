#!/usr/bin/env python3
"""Native Kali Moon-node crossings versus cached NASA-predicted events.

NASA is a post-hoc reference only. No external position initializes or changes
the source model. Source times are nominal labels, not certified UTC.
"""
import argparse
import importlib.util
import json
import logging
from fractions import Fraction as Q
from pathlib import Path
from scipy.optimize import brentq
from ss_accuracy import diagnostics as diag, exact, r94_workflows as r
from ss_recovered import ss_source_eclipse_rules as iv

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('phase_node_prior',ROOT/'benchmarks/ss-nasa-phase-node-trace-2026.py')
prior=importlib.util.module_from_spec(spec);spec.loader.exec_module(prior)
node=prior.node
W='UNVE_R94_DECLARED'


def roots_on_grid(f,grid):
    """Include exact sampled zeros and sign-bracket roots; deduplicate."""
    values=[f(x) for x in grid]
    roots=[x for x,v in zip(grid,values) if v==0]
    roots.extend(brentq(f,a,b,xtol=1e-8) for a,b,x,y in zip(grid,grid[1:],values,values[1:]) if x*y<0)
    roots.sort()
    return [x for i,x in enumerate(roots) if i==0 or abs(x-roots[i-1])>1e-7]


def crossing(core,when,direction):
    t=node.nasa.julian(when)
    def f(hours):
        x=t+Q(str(hours/24))
        return iv.lunar_latitude_for_core(core,core.corrected(x,'Moon')['longitude_deg'],
                                          core.corrected(x,'Rahu')['longitude_deg'])
    roots=roots_on_grid(f,list(range(-48,49,2)))
    matched=[x for x in roots if ('ASCENDING' if f(x+.01)>f(x-.01) else 'DESCENDING')==direction]
    if len(matched)!=1:raise ValueError('expected one crossing of requested direction in window')
    hours=matched[0];source=t+Q(str(hours/24));p=core.reduced(source)
    moon=core.corrected(source,'Moon');sun=core.corrected(source,'Sun')
    out={'nasa_predicted_node_minute':when+'Z','direction':direction,
         'source_node_nominal_ut':node.nasa.iso(source),'source_minus_nasa_hours':hours,
         'source_latitude_at_reference_time_arcmin':f(0),
         'source_node_residual_arcmin':f(hours),
         'source_true_moon_deg':moon['longitude_deg'],'source_pata_deg':p['Rahu'],
         'source_mandocca_deg':p['Moon.apsis'],'source_lunar_manda_deg':moon['manda_deg'],
         'source_true_sun_deg':sun['longitude_deg'],
         'source_moon_minus_pata_deg':prior.wrap(moon['longitude_deg']-p['Rahu']),
         'qualification':'A crossing of the source Moon–node latitude rule compared to a predicted ecliptic-of-date crossing; not a direct estimate of node longitude error.'}
    diag.event('audit.kali_node_crossing',logging.DEBUG,comparison=out)
    return out,source


def run(path):
    fixture=json.loads(prior.FIXTURE.read_text(encoding='utf8'))
    core=r.Core(W,manda_witness=W);events=fixture['node_events']
    with diag.json_log(path,detail=True):
        with diag.trace('audit',stage='kali_native_node_phase'):
            pairs=[crossing(core,when,direction) for when,direction in events]
            rows=[x[0] for x in pairs]
            last=rows[-1];crossing_jd=pairs[-1][1]
            ev=node.EVENTS['august'];nasa_full=node.nasa.julian(ev['conjunction'])
            session=r.Session(str(nasa_full-2),str(nasa_full+2),W,manda_witness=W)
            phase=session.events('FULL_MOON')['events']
            if len(phase)!=1:raise RuntimeError('expected source opposition')
            source_full=phase[0]['jd'];ref_cross=node.nasa.julian(events[-1][0])
            src_interval=float(source_full-crossing_jd)*24
            ref_interval=float(nasa_full-ref_cross)*24
            phases=core.reduced(source_full);moon=core.corrected(source_full,'Moon')
            crossing_phases=core.reduced(crossing_jd);crossing_moon=core.corrected(crossing_jd,'Moon')
            mean_advance=prior.wrap(phases['Moon']-crossing_phases['Moon'])
            manda_change=moon['manda_deg']-crossing_moon['manda_deg']
            node_advance=prior.wrap(phases['Rahu']-crossing_phases['Rahu'])
            actual_argument=prior.wrap(moon['longitude_deg']-phases['Rahu'])
            crossing_argument=prior.wrap(crossing_moon['longitude_deg']-crossing_phases['Rahu'])
            identity=prior.wrap(crossing_argument+mean_advance+manda_change-node_advance-actual_argument)
            if abs(identity)>1e-8:raise ArithmeticError('Moon-node phase identity failed')
            beta=iv.lunar_latitude_for_core(core,moon['longitude_deg'],phases['Rahu'])
            out={'source_ascending_node_nominal_ut':node.nasa.iso(crossing_jd),
                 'source_opposition_nominal_ut':node.nasa.iso(source_full),
                 'source_node_to_opposition_hours':src_interval,
                 'nasa_predicted_ascending_node_ut_minute':events[-1][0]+'Z',
                 'nasa_predicted_conjunction_ut':ev['conjunction']+'Z',
                 'nasa_node_to_opposition_hours':ref_interval,
                 'source_minus_nasa_interval_hours':src_interval-ref_interval,
                 'node_time_shift_hours':last['source_minus_nasa_hours'],
                 'opposition_time_shift_hours':float(source_full-nasa_full)*24,
                 'source_true_moon_deg':moon['longitude_deg'],'source_pata_deg':phases['Rahu'],
                 'source_mandocca_deg':phases['Moon.apsis'],
                 'source_moon_minus_pata_deg':actual_argument,
                 'source_phase_decomposition_deg':{'crossing_argument':crossing_argument,
                     'moon_mean_advance':mean_advance,'lunar_manda_change':manda_change,
                     'node_advance':node_advance,'sum_identity_residual':identity},
                 'source_latitude_arcmin':beta,
                 'qualification':'Source minus NASA elapsed intervals compare two models; NASA node times are minute-rounded, and the node planes and clocks may differ.'}
            diag.event('audit.august.node_phase_interval',logging.DEBUG,comparison=out)
    return {'status':'FALSE_TOTALITY_UNRESOLVED','crossings':rows,'august_interval':out,
            'reference':fixture['source'],
            'reference_provenance':'Cached NASA SKYCAL minute fixture; August 18:47 separately corroborated by the same author’s AstroPixels almanac, not an independent observational measurement.',
            'limitations':['NASA node crossings and eclipse contacts are predicted, not observed; source nominal time is assumed UT-like.',
             'Different ecliptic planes and definitions prevent treating crossing-time offsets as direct node-longitude errors.',
             'Source and NASA intervals show combined Moon, node and phase effects, not unique causation by the pāta rate or mandocca.',
             'The root search samples a ±48 hour window every two hours; no general completeness proof.',
             'No NASA state, source constants, original epoch or baseline files were changed.']}


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--log',required=True);args=p.parse_args()
    print(json.dumps(run(args.log),indent=2))
