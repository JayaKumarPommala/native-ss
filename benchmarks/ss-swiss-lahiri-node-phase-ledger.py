#!/usr/bin/env python3
"""Annual unwrapped node-difference ledger and phase/clock decompositions."""
import argparse,csv,json,logging,math,os
from fractions import Fraction as Q
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import swisseph as sw
from scipy.optimize import brentq
from ss_accuracy import diagnostics as diag,r94_workflows as r
W='UNVE_R94_DECLARED';F=sw.FLG_SWIEPH|sw.FLG_SIDEREAL|sw.FLG_NONUT|sw.FLG_SPEED

def wrap(x):return (x+180)%360-180

def swiss(jd,body,clock='UT',geometric=False):
 flags=F|(sw.FLG_TRUEPOS|sw.FLG_NOABERR|sw.FLG_NOGDEFL if geometric else 0)
 data,ret=(sw.calc_ut if clock=='UT' else sw.calc)(float(jd),body,flags)
 if not ret&sw.FLG_SWIEPH or not ret&sw.FLG_SIDEREAL:raise RuntimeError('Swiss file-backed sidereal request failed')
 return data

def opposition(jd):
 def f(t):return wrap(swiss(t,sw.MOON)[0]-swiss(t,sw.SUN)[0]-180)
 if f(jd-1)*f(jd+1)>=0:raise ValueError('Swiss opposition branch not bracketed')
 return brentq(f,jd-1,jd+1,xtol=1e-9)

def phase_stage(core,jd,clock='UT',node='mean',geometric=False):
 t=Q(str(jd));p=core.reduced(t);s=core.corrected(t,'Sun');m=core.corrected(t,'Moon')
 sun=swiss(jd,sw.SUN,clock,geometric);moon=swiss(jd,sw.MOON,clock,geometric)
 refnode=swiss(jd,sw.MEAN_NODE if node=='mean' else sw.TRUE_NODE,clock,geometric)
 refphase=wrap(moon[0]-sun[0]);source_mean=wrap(p['Moon']-p['Sun'])
 mean_minus_ref_true=wrap(source_mean-refphase);manda_relative=m['manda_deg']-s['manda_deg'];total=wrap((m['longitude_deg']-s['longitude_deg'])-refphase)
 if abs(wrap(mean_minus_ref_true+manda_relative-total))>1e-7:raise ArithmeticError('phase-stage identity')
 return {'source_mean_minus_reference_true_phase_deg':mean_minus_ref_true,'source_manda_difference_deg':manda_relative,
  'source_true_phase_minus_reference_true_deg':total,'source_sun_manda_deg':s['manda_deg'],'source_moon_manda_deg':m['manda_deg'],
  'source_node_minus_reference_node_deg':wrap(p['Rahu']-refnode[0]),'reference_node_kind':node,'reference_clock':clock,
  'reference_position_mode':'geometric' if geometric else 'apparent','swiss_sun_true_deg':sun[0],'swiss_moon_true_deg':moon[0],
  'swiss_node_deg':refnode[0],'ss_node_deg':p['Rahu'],'reference_moon_lat_arcmin':moon[1]*60}

def chart(rows,stages,path):
 fig,axes=plt.subplots(2,1,figsize=(11,8),layout='constrained')
 x=[row['year_axis'] for row in rows];axes[0].plot(x,[row['node_residual_unwrapped_deg'] for row in rows],color='#006f87',lw=1.1)
 axes[0].axhline(0,color='#777',lw=.6);axes[0].set_title('Unmodified SS mean-node residual relative to Swiss Lahiri',loc='left',fontweight='bold')
 axes[0].set_ylabel('SS − Swiss, degrees (unwrapped)');axes[0].set_xlabel('Approximate astronomical year (0 = 1 BCE)');axes[0].grid(alpha=.25)
 labels=['Kali 0','2018 opposition','2022 opposition'];parts=['source_mean_minus_reference_true_phase_deg','source_manda_difference_deg','source_true_phase_minus_reference_true_deg'];names=['SS mean phase − Swiss true phase','SS Moon manda − Sun manda','SS true phase − Swiss true phase'];colors=['#8c4d20','#006f87','#9a3074']
 for i,(part,name,color) in enumerate(zip(parts,names,colors)):
  axes[1].bar([j+(i-1)*.24 for j in range(3)],[stages[z]['UT_mean_apparent'][part] for z in ('KALI','2018','2022')],width=.24,color=color,label=name)
 axes[1].axhline(0,color='#777',lw=.6);axes[1].set_xticks(range(3),labels);axes[1].set_ylabel('degrees, wrapped');axes[1].set_title('Phase accounting at matched numerical instants',loc='left',fontweight='bold');axes[1].grid(axis='y',alpha=.2);axes[1].legend(fontsize=8)
 fig.text(.5,-.004,'Swiss modeled reference; SS clock and physical ecliptic equivalence are not established. The phase mean-vs-true term is not a mean-rate measurement.',ha='center',fontsize=8)
 fig.savefig(path,dpi=135,bbox_inches='tight');plt.close(fig)

def run(log,csvfile,chartfile):
 sw.set_ephe_path(os.environ.get('SS_SWISS_EPHE_PATH','/tmp/ss-swiss-eph'));sw.set_sid_mode(sw.SIDM_LAHIRI);core=r.Core(W,manda_witness=W)
 epoch=float(r.EPOCH);e2018=opposition(sw.julday(2018,7,27,21+3/60));e2022=opposition(sw.julday(2022,5,16,4+22/60+38/3600))
 with diag.json_log(log,detail=True):
  with diag.trace('lahiri.node_phase_ledger',stage='annual_unwrap_and_clock_reference_sensitivities'):
   # Epoch-anchored 365.25-day intervals avoid the 180° ambiguity per step;
   # include 2018 and 2022 endpoints explicitly. This is model tracking, not observations.
   jds=[epoch];j=epoch
   while j+365.25<e2022:j+=365.25;jds.append(j)
   jds=sorted(set(jds+[e2018,e2022]));rows=[];src_unwrapped=ref_unwrapped=None;prev_src=prev_ref=None
   for jd in jds:
    p=core.reduced(Q(str(jd)));ss=p['Rahu'];ref=swiss(jd,sw.MEAN_NODE)[0];residual=wrap(ss-ref)
    if prev_src is None:src_unwrapped=ss;ref_unwrapped=ref;unwrapped_residual=residual
    else:
     ds=wrap(ss-prev_src);dr=wrap(ref-prev_ref)
     if abs(ds)>90 or abs(dr)>90:raise ValueError('node step exceeds safe annual unwrap')
     src_unwrapped+=ds;ref_unwrapped+=dr;unwrapped_residual+=ds-dr
    row={'jd_ut_like':jd,'year_axis':-3101+(jd-epoch)/365.25,'ss_node_deg':ss,'swiss_mean_node_deg':ref,
      'ss_node_unwrapped_deg':src_unwrapped,'swiss_node_unwrapped_deg':ref_unwrapped,
      'node_residual_wrapped_deg':residual,'node_residual_unwrapped_deg':unwrapped_residual}
    if abs(wrap(unwrapped_residual-residual))>1e-7:raise ArithmeticError('node unwrap closure')
    rows.append(row);prev_src,prev_ref=ss,ref
   stages={}
   for label,jd in [('KALI',epoch),('2018',e2018),('2022',e2022)]:
    stages[label]={'jd':jd,'UT_mean_apparent':phase_stage(core,jd),'TT_mean_apparent':phase_stage(core,jd,clock='TT'),
     'UT_true_node_apparent':phase_stage(core,jd,node='true'),'UT_mean_geometric':phase_stage(core,jd,geometric=True),
     'swiss_delta_t_seconds':sw.deltat(jd)*86400}
    diag.event('lahiri.node_phase_ledger.stage',logging.INFO,label=label,**stages[label])
   def endpoint(jd):return next(q for q in rows if abs(q['jd_ut_like']-jd)<1e-7)
   start=rows[0];endpoints={}
   for label,jd in [('2018',e2018),('2022',e2022)]:
    end=endpoint(jd);days=jd-epoch;change=end['node_residual_unwrapped_deg']-start['node_residual_unwrapped_deg']
    endpoints[label]={'initial_residual_deg':start['node_residual_unwrapped_deg'],'accumulated_relative_motion_deg':change,
      'final_residual_deg':end['node_residual_unwrapped_deg'],'elapsed_days':days,'average_relative_motion_deg_per_day':change/days,
      'closure_error_deg':end['node_residual_unwrapped_deg']-(start['node_residual_unwrapped_deg']+change)}
   with open(csvfile,'w',newline='') as f:
    writer=csv.DictWriter(f,fieldnames=rows[0].keys());writer.writeheader();writer.writerows(rows)
   chart(rows,stages,chartfile)
   return {'axis':'R94_NOMINAL_JD','witness':W,'samples':len(rows),'cadence':'365.25 nominal days, with modern opposition endpoints inserted',
    'source_node_rate_deg_per_day':float(r.RATES['Rahu']),'node_endpoints':endpoints,'phase_and_reference_sensitivities':stages,
    'ss_values_seeded_from_swiss':False,'ss_constants_changed':False,'baseline_changed':False,
    'limitations':['Annual unwrapping follows the two models; it is not observational proof and depends on modeled node definitions, clocks and physical ecliptic compatibility.',
    'UT vs TT is an alternative numeric-axis interpretation, not a measured historical clock or confidence interval.',
    'Source mean phase minus Swiss true phase is an accounting intermediate, not a comparison of two independently defined mean motions.',
    'Swiss apparent/geometric switch and mean/true nodes are reference sensitivities; they are not source prescriptions or fitted SS corrections.',
    'Lunar eclipse window/contact classification from earlier reports remains unresolved; this ledger alone is not an observational certification.']}
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--log',required=True);p.add_argument('--csv',required=True);p.add_argument('--chart',required=True);p.add_argument('--output',required=True);a=p.parse_args()
 d=run(a.log,a.csv,a.chart);Path(a.output).write_text(json.dumps(d,indent=2)+'\n');print(json.dumps(d,indent=2))
