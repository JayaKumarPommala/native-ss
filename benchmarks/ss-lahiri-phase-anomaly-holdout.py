#!/usr/bin/env python3
"""Opposition residuals grouped by source lunar anomaly, no model fitting."""
import argparse,csv,datetime,importlib.util,json,logging,math,os,statistics
from fractions import Fraction as Q
from pathlib import Path
from scipy.optimize import brentq
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import swisseph as sw
from ss_accuracy import diagnostics as diag,r94_workflows as r
from ss_recovered import ss_source_eclipse_rules as iv
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('kali_init',ROOT/'benchmarks/ss-2018-lahiri-kali-initialization.py')
init=importlib.util.module_from_spec(spec);spec.loader.exec_module(init)
W='UNVE_R94_DECLARED';F=sw.FLG_SWIEPH|sw.FLG_SIDEREAL|sw.FLG_NONUT|sw.FLG_SPEED

def wrap(x):return (x+180)%360-180

def swiss(j,b):
 v,f=sw.calc_ut(float(j),b,F)
 if not f&sw.FLG_SWIEPH or not f&sw.FLG_SIDEREAL:raise RuntimeError('Swiss file backend unavailable')
 return v

def source_phase(core,j):
 t=Q(str(j));return wrap(core.corrected(t,'Moon')['longitude_deg']-core.corrected(t,'Sun')['longitude_deg']-180)

def ref_phase(j):return wrap(swiss(j,sw.MOON)[0]-swiss(j,sw.SUN)[0]-180)

def roots(start,end):
 out=[];a=start;fa=ref_phase(a)
 while a<end:
  b=min(a+1,end);fb=ref_phase(b)
  if fa<0<=fb and max(abs(fa),abs(fb))<90:
   jd=brentq(ref_phase,a,b,xtol=1e-9)
   if start<=jd<end:out.append(jd)
  a,fa=b,fb
 return out

def eclipse_events(start,end):
 out=[];cursor=start-3
 while True:
  flag,t=sw.lun_eclipse_when(cursor,sw.FLG_SWIEPH);jd=t[0]
  if jd>=end:break
  cursor=jd+10
  if jd<start:continue
  typ='total' if flag&sw.ECL_TOTAL else 'partial' if flag&sw.ECL_PARTIAL else 'penumbral' if flag&sw.ECL_PENUMBRAL else 'unknown'
  out.append({'jd_ut':jd,'type':typ})
 return out

def stats(rows):
 if not rows:return {'count':0}
 x=[v['phase_residual_deg'] for v in rows];t=[v['source_minus_reference_opposition_minutes'] for v in rows]
 return {'count':len(rows),'mean_phase_deg':statistics.fmean(x),'rms_phase_deg':math.sqrt(statistics.fmean(v*v for v in x)),
  'mean_timing_minutes':statistics.fmean(t),'rms_timing_minutes':math.sqrt(statistics.fmean(v*v for v in t)),
  'early_count':sum(v<0 for v in t),'late_count':sum(v>0 for v in t)}

def plot(rows,path):
 fig,ax=plt.subplots(figsize=(11,5.6),layout='constrained')
 for flag,color,label in [('2000–2012','#a15725','2000–2012'),('2013–2026','#006f87','2013–2026')]:
  part=[x for x in rows if x['split']==flag];ax.scatter([x['ss_lunar_anomaly_deg'] for x in part],[x['phase_residual_deg'] for x in part],s=14,alpha=.58,color=color,label=label)
 ax.axhline(0,color='#777',lw=.7)
 for b in (90,180,270):ax.axvline(b,color='#ccc',lw=.6)
 ax.set(xlim=(0,360),xlabel='SS mean Moon − lunar mandocca (degrees)',ylabel='SS − Swiss Moon–Sun phase (degrees)')
 ax.set_title('Full-moon phase residual versus source lunar anomaly, 2000–2026',loc='left',fontweight='bold');ax.grid(alpha=.15);ax.legend(fontsize=9)
 fig.text(.5,-.01,'Each point uses Swiss modeled opposition; source nominal time treated UT-like. Residual grouping is descriptive, not a correction.',ha='center',fontsize=8)
 fig.savefig(path,dpi=135,bbox_inches='tight');plt.close(fig)

def run(log,csvpath,chartpath):
 sw.set_ephe_path(os.environ.get('SS_SWISS_EPHE_PATH','/tmp/ss-swiss-eph'));sw.set_sid_mode(sw.SIDM_LAHIRI);core=r.Core(W,manda_witness=W)
 start=sw.julday(2000,1,1,0);end=sw.julday(2027,1,1,0)
 with diag.json_log(log,detail=False):
  with diag.trace('lahiri.phase_anomaly_holdout',stage='all_2000_2026_oppositions'):
   references=roots(start,end);eclipses=eclipse_events(start,end);rows=[]
   for jd in references:
    t=Q(str(jd));p=core.reduced(t);sun=core.corrected(t,'Sun');moon=core.corrected(t,'Moon')
    sf=source_phase(core,jd);lo,hi=jd-2,jd+2;fa,fb=source_phase(core,lo),source_phase(core,hi)
    if fa*fb>=0 or max(abs(fa),abs(fb))>60:raise ValueError('source phase root branch ambiguous')
    root=brentq(lambda z:source_phase(core,z),lo,hi,xtol=1e-9)
    relative_speed=core.speed(t,'Moon')-core.speed(t,'Sun')
    if relative_speed<=0:raise ValueError('non-positive source relative speed')
    refs=[e for e in eclipses if abs(e['jd_ut']-jd)<2]
    if len(refs)>1:raise ValueError('ambiguous eclipse association')
    node=swiss(jd,sw.MEAN_NODE)[0];refmoon=swiss(jd,sw.MOON);year,month,day,h=sw.revjul(jd,sw.GREG_CAL)
    anomaly=(p['Moon']-p['Moon.apsis'])%360;approx=-sf/relative_speed*1440;err=(root-jd)*1440
    # Numerical ±0.5° probes use the existing source formulas only; neither
    # probe changes the core, its initial state or its constants.
    aps_sensitivity=core.manda_correction(p['Moon'],p['Moon.apsis']+0.5,'Moon')-core.manda_correction(p['Moon'],p['Moon.apsis']-0.5,'Moon')
    node_sensitivity=iv.lunar_latitude_for_core(core,moon['longitude_deg'],p['Rahu']+0.5)-iv.lunar_latitude_for_core(core,moon['longitude_deg'],p['Rahu']-0.5)
    row={'jd_ut':jd,'date':f'{year:04d}-{month:02d}-{day:02d}','year':year,'split':'2000–2012' if year<=2012 else '2013–2026',
      'ss_lunar_anomaly_deg':anomaly,'ss_solar_anomaly_deg':(p['Sun']-p['Sun.apsis'])%360,
      'ss_lunar_manda_deg':moon['manda_deg'],'ss_solar_manda_deg':sun['manda_deg'],
      'ss_lunar_apsis_phase_sensitivity_deg_per_deg':aps_sensitivity,
      'ss_node_latitude_sensitivity_arcmin_per_deg':node_sensitivity,
      'phase_residual_deg':sf,'source_relative_speed_deg_day':relative_speed,'source_minus_reference_opposition_minutes':err,
      'linear_timing_estimate_minutes':approx,'linear_timing_error_minutes':err-approx,
      'ss_minus_swiss_mean_node_deg':wrap(p['Rahu']-node),
      'ss_moon_minus_node_deg':wrap(moon['longitude_deg']-p['Rahu']),
      'ss_latitude_arcmin':iv.lunar_latitude_for_core(core,moon['longitude_deg'],p['Rahu']),
      'swiss_latitude_arcmin':refmoon[1]*60,'swiss_eclipse_type':refs[0]['type'] if refs else 'none'}
    rows.append(row)
   groups={}
   for split in ('2000–2012','2013–2026','all'):
    items=[x for x in rows if split=='all' or x['split']==split]
    groups[split]={f'{a:03d}–{a+90:03d}':stats([x for x in items if a<=x['ss_lunar_anomaly_deg']<a+90]) for a in (0,90,180,270)}
   sensitivity={}
   for split in ('2000–2012','2013–2026','all'):
    part=[x for x in rows if split=='all' or x['split']==split]
    sensitivity[split]={'count':len(part),'correlation_phase_residual_with_source_apsis_probe':statistics.correlation([x['phase_residual_deg'] for x in part],[x['ss_lunar_apsis_phase_sensitivity_deg_per_deg'] for x in part]),
     'qualification':'Correlation of a fixed ±0.5° source apsis sensitivity shape with model residual; descriptive and not a fitted correction or causal attribution.'}
   selected=[x for x in rows if x['date'] in ('2018-01-31','2018-07-27','2022-05-16','2022-11-08')]
   if len(selected)!=4:raise ValueError('four target eclipse oppositions missing')
   if any(x['swiss_eclipse_type']!='total' for x in selected):raise ValueError('target eclipse type mismatch')
   witness_checks={}
   for witness in ('UNVE_R94_DECLARED','V4_DECLARED',None):
    name=witness or 'CONTINUOUS_DIAGNOSTIC';variant=r.Core(witness,manda_witness=witness);witness_checks[name]={}
    for row in selected:
     v=init.evaluate(variant,row['jd_ut'],row['date'])
     witness_checks[name][row['date']]={'source_minus_reference_opposition_minutes':v['source_minus_swiss_opposition_minutes'],
      'window_classification':v['at_source_opposition']['classification'],
      'minimum_minus_inner_arcmin':v['at_source_opposition']['minimum_minus_inner_arcmin']}
   diag.event('lahiri.phase_anomaly_holdout.witness_checks',logging.INFO,checks=witness_checks)
   with open(csvpath,'w',newline='') as f:
    writer=csv.DictWriter(f,fieldnames=rows[0].keys());writer.writeheader();writer.writerows(rows)
   plot(rows,chartpath)
   out={'reference':'Swiss Lahiri apparent geocentric no nutation, model opposition; original SS source initialized from its own Kali 0',
     'scope':'all Swiss model full-moon roots 2000-01-01 through 2026-12-31, including non-eclipses',
     'sample_count':len(rows),'reference_eclipse_count':len(eclipses),'overall':stats(rows),'groups':groups,'apsis_probe_correlations':sensitivity,'selected_eclipses':selected,'jyā_witness_sensitivities':witness_checks,
     'ss_values_seeded_from_swiss':False,'ss_constants_changed':False,'baseline_changed':False,
     'limitations':['Grouping by source lunar anomaly is descriptive; apparent association is not causal and does not identify a missing SS rule.',
      'Fixed ±0.5-degree hypothetical apsis/node probes evaluate only existing source formulas, do not change source state or constants, and are not Swiss-derived corrections.',
      'V4_DECLARED is an alternate declared table, not an authenticated historical reading; continuous sine is a numerical control, not an SS source witness.',
      'Swiss opposition and eclipse flags are computed reference values, not independently observed contact measurements.',
      'Source nominal JD treated as UT-like; source/Swiss physical planes and node definitions remain unverified.',
      'Splits are descriptive time groups, not independent physical experiments or a fitted/predictive model.',
      'Linear timing estimate is local sensitivity only; actual source root is separately solved, and no diagnostic slope is applied to SS.',
      'No eclipse shadow/visibility or contact timing is independently certified by the opposition statistics.']}
   diag.event('lahiri.phase_anomaly_holdout.summary',logging.INFO,samples=len(rows),eclipse_count=len(eclipses),selected=selected)
   return out
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--log',required=True);p.add_argument('--csv',required=True);p.add_argument('--chart',required=True);p.add_argument('--output',required=True);a=p.parse_args()
 d=run(a.log,a.csv,a.chart);Path(a.output).write_text(json.dumps(d,indent=2)+'\n');print(json.dumps(d,indent=2))
