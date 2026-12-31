#!/usr/bin/env python3
"""Trace one lunar eclipse through source and Lahiri reference stages; no fitting."""
import argparse, datetime, json, logging, math, os
from fractions import Fraction as Q
from pathlib import Path
from scipy.optimize import brentq, minimize_scalar
import swisseph as sw
from ss_accuracy import diagnostics as diag, r94_workflows as r
from ss_recovered import ss_source_eclipse_rules as iv

W='UNVE_R94_DECLARED'; FLAGS=sw.FLG_SWIEPH|sw.FLG_NONUT|sw.FLG_SPEED|sw.FLG_SIDEREAL

def wrap(x):return (x+180)%360-180

def iso(j):return (datetime.datetime(2000,1,1,12)+datetime.timedelta(seconds=round((float(j)-2451545)*86400))).isoformat(timespec='seconds')

def calc(j,body):
    v,flags=sw.calc_ut(float(j),body,FLAGS)
    if not (flags&sw.FLG_SWIEPH and flags&sw.FLG_SIDEREAL):raise RuntimeError('Swiss fallback or sidereal flag missing')
    return v

def run(log):
    sw.set_ephe_path(os.environ.get('SS_SWISS_EPHE_PATH','/tmp/ss-swiss-eph'))
    sw.set_sid_mode(sw.SIDM_LAHIRI)
    image=sw.julday(2018,7,27,21+3/60); session=r.Session(Q(str(image))-2,Q(str(image))+2,W,manda_witness=W); core=session.core
    with diag.json_log(log,detail=True):
      with diag.trace('eclipse.lahiri_stage_trace',stage='2018_eclipse'):
        source_root=session.events('FULL_MOON')['events'][0]['jd']
        def ref_phase(t):return wrap(calc(t,sw.MOON)[0]-calc(t,sw.SUN)[0]-180)
        if ref_phase(image-1)*ref_phase(image+1)>=0:raise ValueError('Swiss phase root not bracketed')
        swiss_root=brentq(ref_phase,image-1,image+1,xtol=1e-9)
        window=r.lunar_window_audit(str(source_root),r.AXIS,latitude_witness=W,manda_witness=W,half_window_ghatika=15,sample_step_ghatika=1/24)
        inner=window['window']['inner_threshold_arcmin'];outer=window['window']['outer_threshold_arcmin']
        samples=[]
        def snapshot(label,j):
            t=Q(str(j));state=core.reduced(t);sun=core.corrected(t,'Sun');moon=core.corrected(t,'Moon');node=state['Rahu']
            ss,sm,sn,st=[calc(j,b) for b in (sw.SUN,sw.MOON,sw.MEAN_NODE,sw.TRUE_NODE)]
            sp=wrap(moon['longitude_deg']-sun['longitude_deg']-180);rp=wrap(sm[0]-ss[0]-180)
            sa=wrap(moon['longitude_deg']-node);ra=wrap(sm[0]-sn[0]);beta=iv.lunar_latitude_for_core(core,moon['longitude_deg'],node)
            sep=math.hypot(sp*60,beta)
            row={'label':label,'jd_ut_like':float(j),'time_ut_like':iso(j),
               'source':{'sun_mean_deg':state['Sun'],'moon_mean_deg':state['Moon'],'sun_apsis_deg':state['Sun.apsis'],'moon_apsis_deg':state['Moon.apsis'],
                 'sun_manda_deg':sun['manda_deg'],'moon_manda_deg':moon['manda_deg'],'sun_deg':sun['longitude_deg'],'moon_deg':moon['longitude_deg'],
                 'mean_node_deg':node,'phase_deg':sp,'moon_node_deg':sa,'latitude_arcmin':beta,'planar_separation_arcmin':sep,
                 'outer_margin_arcmin':sep-outer,'inner_margin_arcmin':sep-inner},
               'swiss_lahiri':{'sun_deg':ss[0],'moon_deg':sm[0],'mean_node_deg':sn[0],'true_node_deg':st[0],
                 'phase_deg':rp,'moon_node_mean_deg':ra,'moon_node_true_deg':wrap(sm[0]-st[0]),'latitude_arcmin':sm[1]*60},
               'source_minus_swiss':{'phase_deg':wrap(sp-rp),'moon_node_mean_deg':wrap(sa-ra),
                 'node_minus_sun_deg':wrap((node-sun['longitude_deg'])-(sn[0]-ss[0])),
                 'latitude_arcmin':beta-sm[1]*60},
               'swiss_tt_minus_ut_seconds':sw.deltat(float(j))*86400}
            x=row['source_minus_swiss']
            if abs(wrap(x['phase_deg']-x['node_minus_sun_deg']-x['moon_node_mean_deg']))>1e-8:raise ArithmeticError('relative angle identity')
            diag.event('eclipse.lahiri_stage_trace.sample',logging.INFO,**row);samples.append(row)
        for label,j in [('source_opposition',source_root),('swiss_opposition',swiss_root),('esa_21_03_utc',image)]:snapshot(label,j)
        dt=sw.deltat(image); before=core.corrected(Q(str(image)),'Moon')['longitude_deg']-core.corrected(Q(str(image)),'Sun')['longitude_deg'];after=core.corrected(Q(str(image+dt)),'Moon')['longitude_deg']-core.corrected(Q(str(image+dt)),'Sun')['longitude_deg']
        out={'samples':samples,'ss_verses':['I.29–58','II.29–58','IV.1–17'],
          'source_opposition_minus_swiss_minutes':float(source_root-Q(str(swiss_root)))*1440,
          'source_shadow_diameter_arcmin':window['shadow_diameter_arcmin'],'source_moon_diameter_arcmin':window['moon_diameter_arcmin'],
          'source_totality_threshold_arcmin':inner,'source_overlap_threshold_arcmin':outer,
          'source_window_minimum':window['window']['minimum'],
          'clock_hypothesis':{'description':'Evaluate source numerical axis at UT and UT + Swiss TT−UT; does not establish source time scale',
            'tt_minus_ut_seconds':float(dt)*86400,'phase_change_deg':wrap(after-before)},
          'scope':'SS nominal JD assumed UT-like; physical source plane and Lahiri plane equivalence not established; mean node model is not observation.',
          'ss_constants_changed':False,'baseline_changed':False,'status':'UNRESOLVED_NO_VERIFIED_SOURCE_IMPLEMENTATION_DEFECT'}
        diag.event('eclipse.lahiri_stage_trace.result',logging.INFO,**{k:v for k,v in out.items() if k!='samples'});return out
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--log',required=True);p.add_argument('--output',required=True);a=p.parse_args()
    result=run(a.log);Path(a.output).write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
