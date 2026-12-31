#!/usr/bin/env python3
"""Trace 2025 NO_SEED with the existing opt-in SS IV shadow-window search."""
import argparse,datetime,json,logging,os
from fractions import Fraction as Q
from pathlib import Path
from scipy.optimize import brentq
import swisseph as s
from ss_accuracy import diagnostics as diag, r94_workflows as r
from ss_recovered import lunar_window,ss_source_eclipse_rules as iv
ROOT=Path(__file__).resolve().parents[1]
W='UNVE_R94_DECLARED'

def iso(j):
    return (datetime.datetime(2000,1,1,12)+datetime.timedelta(days=float(j)-2451545)).isoformat(timespec='seconds')+'Z'

def wrap(x):return (x+180)%360-180

def swiss_phase(jd):
    flags=s.FLG_SWIEPH|s.FLG_NONUT
    sun,sf=s.calc_ut(float(jd),s.SUN,flags);moon,mf=s.calc_ut(float(jd),s.MOON,flags)
    if not sf&s.FLG_SWIEPH or not mf&s.FLG_SWIEPH:raise ValueError('Swiss backend fallback rejected')
    return wrap(moon[0]-sun[0]-180)

def run(log):
    s.set_ephe_path(os.environ.get('SS_SWISS_EPHE_PATH','/tmp/ss-swiss-eph'))
    data=json.loads((ROOT/'research/ss-accuracy/SS_INDEPENDENT_ECLIPSE_READINGS.json').read_text())['visual_contacts_2025']
    event=data['source_events'];mid=Q(event['syzygy']);core=r.Core(W,manda_witness=W)
    state=core.reduced(mid);sun=core.corrected(mid,'Sun');moon=core.corrected(mid,'Moon')
    lat=iv.lunar_latitude_for_core(core,moon['longitude_deg'],state['Rahu'])
    inner=(event['shadow']['diameter_arcmin']-event['moon_diameter_arcmin'])/2
    if inner<=0:raise ValueError('umbra is not larger than moon')
    radicand=(inner-abs(lat))*(inner+abs(lat))
    if radicand>=0:raise ValueError('expected negative radicand')
    reference=brentq(swiss_phase,float(mid)-1,float(mid)+1,xtol=1e-9)
    with diag.json_log(log,detail=True):
      with diag.trace('eclipse.inner_window_2025',stage='no_seed_bounded_geometry'):
        scans=[]
        for mode in ('DERIVATIVE','SS_II_47_49'):
          for step in (5/24,1/24):
            result=r.lunar_window_audit(str(mid),r.AXIS,latitude_witness=W,manda_witness=W,
                motion_mode=mode,half_window_ghatika=15,sample_step_ghatika=step)
            w=result['window'];margin=w['minimum']['separation_arcmin']-w['inner_threshold_arcmin']
            row={'motion_mode':mode,'requested_step_minutes':step*24,'result':result,
                 'minimum_minus_inner_threshold_arcmin':margin,
                 'minimum_nominal_ut_like':iso(mid+Q(str(w['minimum']['offset_ghatika']))/60)}
            scans.append(row);diag.event('eclipse.inner_window_2025.scan',logging.INFO,**row)
        # Independent callback path using actual corrected SS Moon/node each time,
        # but retaining the same IV fixed-diameter, fixed-relative-speed geometry.
        base=scans[1]['result'];dynamic=r.latitude_callback({'model':'R94_CORRECTED_LUMINARIES',
             'axis':r.AXIS,'mid':str(mid),'latitude_witness':W,'manda_witness':W})
        dyn=lunar_window.search(base['moon_diameter_arcmin'],base['shadow_diameter_arcmin'],
              base['relative_motion_arcmin_per_day'],dynamic,half_window_ghatika=15,sample_step_ghatika=1/24)
        dyn['minimum_minus_inner_threshold_arcmin']=dyn['minimum']['separation_arcmin']-dyn['inner_threshold_arcmin']
        diag.event('eclipse.inner_window_2025.dynamic_latitude',logging.INFO,**dyn)
        return {'source_event':{'syzygy_jd':str(mid),'syzygy_ut_like':iso(mid),'state_deg':state,
             'sun_true_deg':sun['longitude_deg'],'moon_true_deg':moon['longitude_deg'],
             'sun_manda_deg':sun['manda_deg'],'moon_manda_deg':moon['manda_deg'],
             'opposition_residual_deg':wrap(moon['longitude_deg']-sun['longitude_deg']-180),
             'latitude_arcmin':lat,'inner_threshold_arcmin':inner,'inner_radicand_arcmin_squared':radicand,
             'internal_first_original_status':event['durations']['internal_first']['status'],
             'internal_last_original_status':event['durations']['internal_last']['status'],
             'swiss_opposition_ut':iso(reference),'source_minus_swiss_opposition_minutes':(float(mid)-reference)*1440},
          'bounded_linear_latitude_scans':scans,'bounded_corrected_latitude_scan':dyn,
          'visual_contact_comparison':data['contacts'],'source_constants_changed':False,'baseline_changed':False,
          'limits':['The fixed-diameter IV window is sampled and refines one local minimum; off-grid tangencies or other minima can be missed, and no global exclusion is claimed.',
             'The corrected-position callback changes only latitude propagation; fixed speeds and diameters remain source values at opposition.',
             'SS nominal JD is treated as UT-like; source and Swiss physical planes and clocks are not independently authenticated.',
             'Visual U1–U4 measurements have no reported quantified clock, edge or observation uncertainty.',
             'No new formula, parameter fitting, source constant change, or production baseline modification.']}
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--log',required=True);p.add_argument('--output',required=True);a=p.parse_args()
    d=run(a.log);Path(a.output).write_text(json.dumps(d,indent=2,default=str)+'\n');print(json.dumps(d,indent=2,default=str))
