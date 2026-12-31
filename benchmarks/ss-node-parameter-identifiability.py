#!/usr/bin/env python3
"""Local sensitivity and independent eclipse-evidence test; no parameter fitting."""
import argparse,datetime,json,logging,math,os
from fractions import Fraction as Q
from pathlib import Path
import numpy as np
import swisseph as s
from ss_accuracy import ayana_frame,diagnostics as diag,r94_workflows as r
ROOT=Path(__file__).resolve().parents[1];W='UNVE_R94_DECLARED'
NAMES=('frame_rotation_deg','solar_mean_deg','lunar_mean_deg','node_mean_deg','clock_hours')

def wrap(x):return (x+180)%360-180
class Probe(ayana_frame.CommentarySubtractCore):
 def __init__(self,offset):super().__init__(W,manda_witness=W);self.offset=offset
 def reduced(self,t):
  p=dict(super().reduced(t))
  for k,x in zip(('Sun','Moon','Rahu'),self.offset):p[k]=(p[k]+x)%360
  return p

def source(j,solar=0,lunar=0,node=0,clock_hours=0,frame=0):
 core=Probe((solar,lunar,node));t=Q(str(j))+Q(str(clock_hours))/24;p=core.reduced(t)
 sun=core.corrected(t,'Sun')['longitude_deg']+frame;moon=core.corrected(t,'Moon')['longitude_deg']+frame;n=p['Rahu']+frame
 return (wrap(moon-sun),wrap(n-sun))

def sensitivities(j,hdeg=1e-4,hhour=.01):
 steps=(hdeg,hdeg,hdeg,hdeg,hhour);matrix=np.empty((2,5));names=('frame','solar','lunar','node','clock_hours')
 for i,(key,h) in enumerate(zip(names,steps)):
  plus=source(j,**{key:h});minus=source(j,**{key:-h})
  for k in range(2):matrix[k,i]=wrap(plus[k]-minus[k])/(2*h)
 return matrix

def jd_time(date,time):
 y,mo,d=map(int,date.split('-'));h,m,sec=map(int,time.split(':'));return s.julday(y,mo,d,h+m/60+sec/3600)
def fmt(j):return (datetime.datetime(2000,1,1,12)+datetime.timedelta(days=j-2451545)).isoformat(timespec='seconds')+'Z'

def run(log):
 s.set_ephe_path(os.environ.get('SS_SWISS_EPHE_PATH','/tmp/ss-swiss-eph'))
 root=json.loads((ROOT/'research/ss-accuracy/SS_PATA_COMMON_FRAME_OBSERVED.json').read_text());flash=json.loads((ROOT/'research/ss-accuracy/SS_OBSERVED_SEVILLE_NODE_TRACE.json').read_text());uj=json.loads((ROOT/'research/ss-accuracy/SS_UJJAIN_AYANA_OBSERVATIONS.json').read_text());craters=json.loads((ROOT/'research/ss-accuracy/MEASURED_CRATER_2022_TESKE.json').read_text())
 with diag.json_log(log,detail=True):
  with diag.trace('pata.identifiability',stage='sensitivity_and_observed_checks'):
   matrices=[];rows=[]
   for point in root['events']:
    j=point['jd_ut_like'];jmat=sensitivities(j);matrices.extend(jmat.tolist())
    row={'label':point['label'],'jd_ut_like':j,'residuals_deg':[point['moon_minus_sun_residual_deg'],point['node_minus_sun_residual_deg']],
         'rows':['moon_minus_sun','node_minus_sun'],'columns':list(NAMES),'jacobian':jmat.tolist(),
         'clock_column_units':'degrees per hour; others degrees per degree'}
    rows.append(row);diag.event('pata.identifiability.jacobian',logging.INFO,**row)
   mat=np.array(matrices); sv=np.linalg.svd(mat,compute_uv=False);rank=int(np.linalg.matrix_rank(mat,tol=1e-8))
   step_check=[]
   for h in (1e-3,1e-4,1e-5):
    test=np.vstack([sensitivities(p['jd_ut_like'],hdeg=h,hhour=.01) for p in root['events']])
    step_check.append({'angular_step_deg':h,'clock_step_hours':.01,'singular_values':np.linalg.svd(test,compute_uv=False).tolist()})
   # Node and solar differential effects are tested, not solved or applied.
   fcase=flash['event_state_check']; measured={'seville_2019':{'flash_ut':flash['observation']['flash_ut'],'flash_uncertainty_s':flash['observation']['reported_flash_time_uncertainty_seconds'],
    'paper_reports_totality_at_flash':True,'source_totality_at_flash':fcase['source_global_total_interval_contains_flash'],
    'swiss_totality_at_flash':fcase['swiss_global_total_interval_contains_flash'],
    'qualification':'Flash is measured; reported approximate totality context is not a precisely observed contact.'}}
   item=next(x for x in uj['cases'] if x['date']=='2022-11-08');con=item['native']['source_events'][0]['contacts'];u2=float(Q(con['internal_first']));u3=float(Q(con['internal_last']))
   entries=[dict(x,jd_ut=jd_time('2022-11-08',x['time_ut'])) for x in craters['measured_entries']]
   inside=[x for x in entries if u2<x['jd_ut']<u3];fivemin=[x for x in inside if x['jd_ut']>u2+5/1440 and x['jd_ut']<u3-5/1440]
   # Swiss global eclipse contacts are reference predictions, not measured entries.
   flag,t=s.lun_eclipse_when(s.julday(2022,11,7,0),s.FLG_SWIEPH)
   if not flag&s.ECL_TOTAL:raise ValueError('Swiss 2022 totality reference unavailable')
   swiss_inside=[x for x in entries if t[4]<x['jd_ut']<t[5]]
   measured['teske_2022']={'source':'https://alpo-astronomy.org/content/Eclipse/Reports/2022-11-08/Crater_Timings_Teske.pdf',
    'time_scale':craters['time_scale'],'timing_uncertainty':craters['uncertainty'],
    'source_totality_u2_ut_like':fmt(u2),'source_totality_u3_ut_like':fmt(u3),
    'swiss_totality_u2_ut':fmt(t[4]),'swiss_totality_u3_ut':fmt(t[5]),
    'observed_entries_count':len(entries),'entries_during_source_totality':len(inside),'entries_more_than_five_minutes_inside_source_totality':len(fivemin),
    'entries_during_swiss_totality':len(swiss_inside),'last_in_source':inside[-1] if inside else None,
    'qualification':'Crater crossings are not limb contacts; recorded times have no specified uncertainty, clock realization, visual-edge or atmospheric error. The five-minute filter is sensitivity only, not an uncertainty bound.'}
   diag.event('pata.identifiability.observed',logging.INFO,seville_source_total=fcase['source_global_total_interval_contains_flash'],
       teske_entry_count=len(entries),teske_inside_source=len(inside),teske_inside_swiss=len(swiss_inside))
   return {'source_scope':'SS II mean-phase probes; only local mathematical sensitivities, no parameter adjusted or fitted',
     'events':rows,'combined_matrix_rank_at_tol_1e-8':rank,'singular_values_scaled_columns':sv.tolist(),
     'finite_difference_step_check':step_check,
     'parameter_scales':'derivative columns per 1 degree, except clock per 1 hour; singular values depend on chosen units',
     'relative_angle_frame_rotation_column_max_abs':float(np.max(np.abs(mat[:,0]))),
     'observation_checks':measured,
     'limitations':['This is a local model Jacobian on three selected instants, not a statistical parameter estimate; rank depends on units, tolerance and assumed model.',
      'Uniform frame rotation is exactly unobservable in relative angles; ecliptic plane tilts and systematic time-varying frame errors are not included as parameters.',
      'Probes are small virtual changes of source mean phases or numerical source time; they are not user-approved changes to original constants or production states.',
      'A node-only perturbation leaves current source phase root unchanged by construction, but can alter latitude and contacts; this is an implementation dependency, not proof of physical causation.',
      'The Seville event-time precision does not establish U2 precision; Teske crater-edge crossings do not equal lunar-limb contacts and have unspecified uncertainty.',
      'SS JD is assumed UT-like, SS and Swiss planes and node definitions are not certified equivalent; Swiss is a model reference, not measured node data.',
      'Rates, mandocca, inclination and shadow-size errors are not independently estimated here. No unique physical parameter has been identified.']}
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--log',required=True);p.add_argument('--output',required=True);a=p.parse_args();d=run(a.log);Path(a.output).write_text(json.dumps(d,indent=2)+'\n');print(json.dumps(d,indent=2))
