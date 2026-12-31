#!/usr/bin/env python3
"""Source mean/mānda decomposition and Swiss frame controls; no fitting."""
import argparse, json, logging, os
from fractions import Fraction
from pathlib import Path
import swisseph as swe
from ss_accuracy import diagnostics as diag, r94_workflows as ss

ROOT=Path(__file__).resolve().parents[1]
WITNESS='UNVE_R94_DECLARED'
BASE=swe.FLG_SWIEPH | swe.FLG_NONUT | swe.FLG_SPEED

def wrap(x): return (x+180)%360-180

def position(jd,body,flags):
    pos, returned=swe.calc_ut(jd,body,flags)
    if not returned & swe.FLG_SWIEPH: raise ValueError('Swiss ephemeris fallback rejected')
    if flags & swe.FLG_J2000 and not returned & swe.FLG_J2000: raise ValueError('Swiss J2000 flag absent')
    if flags & swe.FLG_TRUEPOS and not returned & swe.FLG_TRUEPOS: raise ValueError('Swiss geometric flag absent')
    return pos

def coords(jd,flags):
    sun=position(jd,swe.SUN,flags); moon=position(jd,swe.MOON,flags)
    return {'phase_deg':wrap(moon[0]-sun[0]),'moon_lat_arcmin':moon[1]*60,
            'sun_longitude_deg':sun[0],'moon_longitude_deg':moon[0]}

def case(core, label, jd):
    t=Fraction(str(jd)); p=core.reduced(t)
    sun=core.corrected(t,'Sun'); moon=core.corrected(t,'Moon')
    date=coords(jd,BASE); j2k=coords(jd,BASE|swe.FLG_J2000)
    geometric=coords(jd,BASE|swe.FLG_TRUEPOS)
    # Source mean-vs-reference-true is a bookkeeping proxy, not Swiss mean phase.
    mean_proxy=wrap((p['Moon']-p['Sun'])-date['phase_deg'])
    manda=moon['manda_deg']-sun['manda_deg']
    residual=wrap((moon['longitude_deg']-sun['longitude_deg'])-date['phase_deg'])
    closure=wrap(residual-mean_proxy-manda)
    if abs(closure)>1e-8: raise ArithmeticError('phase decomposition failed')
    # Epoch initialization and daily rates are source-only exact rational arithmetic.
    initial=core.reduced(ss.EPOCH)
    days=t-ss.EPOCH
    expected=wrap((initial['Moon']-initial['Sun'])+float((days*(ss.RATES['Moon']-ss.RATES['Sun']))%360))
    source_mean=wrap(p['Moon']-p['Sun'])
    epoch_closure=wrap(source_mean-expected)
    if abs(epoch_closure)>1e-7:raise ArithmeticError('Kali-forward mean phase closure failed')
    d={'label':label,'jd_ut':jd,'source_elapsed_days_from_declared_epoch':str(days),
       'source_mean_phase_deg':source_mean,'source_solar_manda_deg':sun['manda_deg'],
       'source_lunar_manda_deg':moon['manda_deg'],'source_manda_phase_deg':manda,
       'mean_vs_reference_true_phase_proxy_deg':mean_proxy,'source_true_minus_reference_true_phase_deg':residual,
       'source_phase_identity_closure_deg':closure,'source_epoch_mean_phase_closure_deg':epoch_closure,
       'swiss_date':date,'swiss_j2000':j2k,'swiss_geometric_of_date':geometric,
       'swiss_j2000_minus_date_phase_deg':wrap(j2k['phase_deg']-date['phase_deg']),
       'swiss_j2000_minus_date_lunar_lat_arcmin':j2k['moon_lat_arcmin']-date['moon_lat_arcmin'],
       'swiss_geometric_minus_apparent_phase_deg':wrap(geometric['phase_deg']-date['phase_deg']),
       'qualification':'Mean-minus-reference-true is a proxy, not a measured or modeled Swiss mean phase; frame controls compare two Swiss conventions, not an authenticated SS-to-Swiss plane transform.'}
    diag.event('eclipse.phase_plane_epoch.case',logging.INFO,**d)
    return d

def run(log):
    swe.set_ephe_path(os.environ.get('SS_SWISS_EPHE_PATH','/tmp/ss-swiss-eph'))
    core=ss.Core(WITNESS,manda_witness=WITNESS)
    x=json.loads((ROOT/'research/ss-accuracy/SS_PHASE_NODE_CLOCK_TRACE.json').read_text())
    with diag.json_log(log,detail=True):
        with diag.trace('eclipse.phase_plane_epoch',stage='source_phase_and_swiss_controls'):
            rows=[case(core,v['label'],v['sample_jd_ut']) for v in x['cases']]
            return {'source_epoch_jd_nominal':str(ss.EPOCH),
              'source_initial_state':core.reduced(ss.EPOCH),
              'source_mean_sun_moon_rate_deg_day':str(ss.RATES['Moon']-ss.RATES['Sun']),
              'source_constants_changed':False,'cases':rows,
              'limitations':['The R94 Julian epoch is an input, not a proven physical Kali instant.',
               'SS and Swiss physical reference planes and clocks are not authenticated as equivalent.',
               'Swiss J2000 vs date and apparent vs geometric are reference-model controls, not an SS historical frame transformation.',
               'The mean-versus-Swiss-true remainder contains all reference equation-of-center, perturbation, frame, clock and mean-state effects; it is not a unique mean-motion error.',
               'Eclipse flashes and crater entries locate event windows; they do not measure mean phases, pātas, or opposition times.',
               'No model constant, epoch, prediction or baseline was adjusted or calibrated.']}

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--log',required=True);p.add_argument('--output',required=True);a=p.parse_args()
    d=run(a.log);Path(a.output).write_text(json.dumps(d,indent=2)+'\n');print(json.dumps(d,indent=2))
