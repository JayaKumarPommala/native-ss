#!/usr/bin/env python3
"""Conditional phase/node decomposition at independent-event windows, no fitting."""
import argparse, json, logging, os
from fractions import Fraction as Q
from pathlib import Path
from scipy.optimize import brentq
import swisseph as sw
from ss_accuracy import ayana_frame, diagnostics as diag, r94_workflows as r
from ss_recovered import ss_source_eclipse_rules as rules

ROOT = Path(__file__).resolve().parents[1]
FLAGS = sw.FLG_SWIEPH | sw.FLG_NONUT | sw.FLG_SPEED
WITNESS = 'UNVE_R94_DECLARED'

def wrap(value):
    return (value + 180) % 360 - 180

def swiss(jd, body):
    values, flags = sw.calc_ut(float(jd), body, FLAGS)
    if not flags & sw.FLG_SWIEPH:
        raise RuntimeError('Swiss ephemeris fallback rejected')
    return values

def source(core, jd):
    t = Q(str(jd))
    state = core.reduced(t)
    return (core.corrected(t, 'Sun')['longitude_deg'],
            core.corrected(t, 'Moon')['longitude_deg'], state['Rahu'])

def source_phase(core, jd):
    sun, moon, _ = source(core, jd)
    return wrap(moon - sun - 180)

def swiss_phase(jd):
    return wrap(swiss(jd, sw.MOON)[0] - swiss(jd, sw.SUN)[0] - 180)

def root_near(fn, center):
    # Nearby opposition only. Prevent a branch-cut root masquerading as opposition.
    a, b = center - 1, center + 1
    fa, fb = fn(a), fn(b)
    if fa * fb >= 0 or max(abs(fa), abs(fb)) > 45:
        raise ValueError('Opposition is not unambiguously bracketed')
    return brentq(fn, a, b, xtol=1e-9)

def check(core, jd, label, provenance):
    source_sun, source_moon, source_node = source(core, jd)
    ss_sun, ss_moon, ss_node, ss_true = (swiss(jd, b) for b in (sw.SUN, sw.MOON, sw.MEAN_NODE, sw.TRUE_NODE))
    phase_res = wrap((source_moon-source_sun)-(ss_moon[0]-ss_sun[0]))
    axis_res = wrap((source_node-source_sun)-(ss_node[0]-ss_sun[0]))
    arc_res = wrap((source_moon-source_node)-(ss_moon[0]-ss_node[0]))
    if abs(wrap(arc_res - (phase_res-axis_res))) > 1e-8:
        raise ArithmeticError('Relative-angle identity failed')
    source_arc = wrap(source_moon-source_node)
    mean_arc = wrap(ss_moon[0]-ss_node[0]); true_arc = wrap(ss_moon[0]-ss_true[0])
    beta = lambda arc: rules.lunar_latitude_for_core(core, arc, 0)
    srcroot = root_near(lambda t: source_phase(core, t), jd)
    refroot = root_near(swiss_phase, jd)
    dt_days = sw.deltat(jd)  # Swiss model TT - UT, hypothesis only
    # One numerical source-time axis interpreted as TT: at the observed UT
    # instant, that axis is sampled at UT + model delta-T. No source change.
    clock_phase = wrap(source_phase(core, jd + dt_days)-source_phase(core, jd))
    a = core.ayana(Q(str(jd)))
    row = {'label':label,'sample_jd_ut':jd,'provenance':provenance,
       'source_minus_swiss_relative_phase_deg':phase_res,
       'source_minus_swiss_node_minus_sun_deg':axis_res,
       'source_minus_swiss_moon_minus_mean_node_deg':arc_res,
       'source_minus_swiss_mean_node_deg_assumed_frame':wrap(source_node+a-ss_node[0]),
       'source_minus_swiss_moon_deg_assumed_frame':wrap(source_moon+a-ss_moon[0]),
       'swiss_true_minus_mean_node_deg':wrap(ss_true[0]-ss_node[0]),
       'source_beta_arcmin':beta(source_arc), 'swiss_beta_arcmin':ss_moon[1]*60,
       'hybrid_ss_rule_swiss_mean_node_angle_arcmin':beta(mean_arc),
       'hybrid_ss_rule_swiss_true_node_angle_arcmin':beta(true_arc),
       'source_opposition_jd_ut_like':srcroot,'swiss_opposition_jd_ut':refroot,
       'source_minus_swiss_opposition_minutes':(srcroot-refroot)*1440,
       'swiss_delta_t_seconds':dt_days*86400,'phase_change_if_source_axis_tt_deg':clock_phase,
       'qualification':'SS UT-like clock and common physical ecliptic plane unverified. Node is Swiss analytical mean node, not measured. Hybrid latitude values are sensitivities, not predictions.'}
    diag.event('eclipse.phase_node_clock.case',logging.INFO,**row)
    return row

def run(log):
    sw.set_ephe_path(os.environ.get('SS_SWISS_EPHE_PATH','/tmp/ss-swiss-eph'))
    core = ayana_frame.CommentarySubtractCore(WITNESS, manda_witness=WITNESS)
    data = json.loads((ROOT/'research/ss-accuracy/SS_OBSERVED_ECLIPSE_NODE_CROSSINGS.json').read_text())
    cases = [(x['case'], x['search_center_jd'], x['center_provenance']) for x in data['cases']]
    flags, times = sw.lun_eclipse_when(sw.julday(2026,8,1,0), sw.FLG_SWIEPH)
    if not flags & sw.ECL_PARTIAL or abs(times[0]-sw.julday(2026,8,28,0)) > 2:
        raise ValueError('Swiss August 2026 partial lunar eclipse missing')
    cases.append(('2026 August Swiss greatest',times[0],'Swiss model greatest eclipse; not independent contact observation'))
    with diag.json_log(log,detail=True):
        with diag.trace('eclipse.phase_node_clock',stage='fixed_parameters_multiple_windows'):
            rows = [check(core,j,l,p) for l,j,p in cases]
            return {'cases':rows,'constants_changed':False,
                    'scope':'Conditional decomposition, not parameter identification or fitting',
                    'sources':['https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta~en-burgess.2',
                     'https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta!ranganatha.2.57',
                     'https://arxiv.org/abs/1905.04487',
                     'https://alpo-astronomy.org/content/Eclipse/Reports/2022-11-08/Crater_Timings_Teske.pdf',
                     'https://eclipse.gsfc.nasa.gov/OH/OH2026.html'],
                    'limitations':['Measured flashes and crater crossings are not measured node longitudes or whole-limb contacts.',
                     'NASA and Swiss eclipse catalog entries are model predictions, not direct observations.',
                     'The SS and Swiss reference planes, time origin and mean-node definitions remain unauthenticated as equivalent.',
                     'Swiss delta-T is a modern model; interpreting the SS numerical clock as TT is a sensitivity hypothesis, not an SS historical convention.',
                     'Mean versus true node and hybrid latitude substitutions are not independent causal attributions or modifications to SS.',
                     'A common longitude-zero rotation cancels from relative angles, not a physical plane tilt.',
                     'No single SS phase, node rate, clock or plane parameter can be identified uniquely from these data.']}

if __name__ == '__main__':
    p=argparse.ArgumentParser(); p.add_argument('--log',required=True); p.add_argument('--output',required=True)
    args=p.parse_args(); data=run(args.log); Path(args.output).write_text(json.dumps(data,indent=2)+'\n'); print(json.dumps(data,indent=2))
