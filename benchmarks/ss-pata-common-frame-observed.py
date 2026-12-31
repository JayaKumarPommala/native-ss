#!/usr/bin/env python3
"""Conditional SS ayana frame decomposition, with temporal holdout."""
import argparse,json,logging,math,os,statistics
from fractions import Fraction as Q
from pathlib import Path
import swisseph as s
from ss_accuracy import diagnostics as diag,r94_workflows as r,ayana_frame
from ss_recovered import ss_source_eclipse_rules as iv
ROOT=Path(__file__).resolve().parents[1]; W='UNVE_R94_DECLARED';F=s.FLG_SWIEPH|s.FLG_NONUT|s.FLG_SPEED

def wrap(x):return (x+180)%360-180

def swiss(j,b):
 v,flags=s.calc_ut(float(j),b,F)
 if not flags&s.FLG_SWIEPH:raise ValueError('Swiss ephemeris fallback rejected')
 return v

def point(core,j,label):
 t=Q(str(j));p=core.reduced(t);sun=core.corrected(t,'Sun');moon=core.corrected(t,'Moon');aya=core.ayana(t)
 rs=swiss(j,s.SUN);rm=swiss(j,s.MOON);rn=swiss(j,s.MEAN_NODE);rt=swiss(j,s.TRUE_NODE)
 src_s=(sun['longitude_deg']+aya)%360;src_n=(p['Rahu']+aya)%360;src_m=(moon['longitude_deg']+aya)%360
 dn=wrap(src_n-rn[0]);ds=wrap(src_s-rs[0]);dm=wrap(src_m-rm[0]);nr=wrap((src_n-src_s)-(rn[0]-rs[0]));arg=wrap((src_m-src_n)-(rm[0]-rn[0]));phase=wrap((src_m-src_s)-(rm[0]-rs[0]))
 for value in (wrap(nr-(dn-ds)),wrap(arg-(dm-dn)),wrap(arg-(phase-nr))):
  if abs(value)>1e-8:raise ArithmeticError('common-zero angular identity failed')
 source_beta=iv.lunar_latitude_for_core(core,moon['longitude_deg'],p['Rahu']);swiss_arg=wrap(rm[0]-rn[0]);hybrid=iv.lunar_latitude_for_core(core,swiss_arg,0)
 # Daily symmetric difference; no slope estimate across a turning point.
 ayana_rate=(core.ayana(t+Q(1,2))-core.ayana(t-Q(1,2)))
 out={'label':label,'jd_ut_like':float(j),'source_ayana_subtract_deg':aya,'source_node_deg':src_n,'swiss_mean_node_deg':rn[0],
  'source_sun_deg':src_s,'swiss_sun_deg':rs[0],'source_moon_deg':src_m,'swiss_moon_deg':rm[0],
  'node_residual_deg':dn,'sun_residual_deg':ds,'moon_residual_deg':dm,'node_minus_sun_residual_deg':nr,
  'moon_minus_node_residual_deg':arg,'moon_minus_sun_residual_deg':phase,'swiss_true_minus_mean_node_deg':wrap(rt[0]-rn[0]),
  'source_latitude_arcmin':source_beta,'swiss_latitude_arcmin':rm[1]*60,'hybrid_fixed_ss_rule_arcmin':hybrid,
  'source_projected_node_rate_deg_day':float(r.RATES['Rahu'])+ayana_rate,'swiss_mean_node_rate_deg_day':rn[3]}
 diag.event('pata.common_frame.point',logging.DEBUG,**out)
 return out

def fit(rows):
 if len(rows)<2:raise ValueError('at least two training rows required')
 if max(x['node_residual_deg'] for x in rows)-min(x['node_residual_deg'] for x in rows)>=180:raise ValueError('circular branch ambiguous')
 xm=statistics.fmean(x['year'] for x in rows); ym=statistics.fmean(x['node_residual_deg'] for x in rows)
 rate=sum((x['year']-xm)*(x['node_residual_deg']-ym) for x in rows)/sum((x['year']-xm)**2 for x in rows)
 return {'center_year':xm,'center_residual_deg':ym,'slope_deg_per_century':rate*100}

def run(log):
 s.set_ephe_path(os.environ.get('SS_SWISS_EPHE_PATH','/tmp/ss-swiss-eph'));core=ayana_frame.CommentarySubtractCore(W,manda_witness=W)
 with diag.json_log(log,detail=True):
  with diag.trace('pata.common_frame',stage='epoch_holdout_observed_events'):
   train=[dict(point(core,s.julday(y,1,1,12),'jan1'),year=y) for y in range(1800,1901)]
   model=fit(train)
   hold=[dict(point(core,s.julday(y,1,1,12),'jan1'),year=y) for y in range(2000,2027)]
   errors=[x['node_residual_deg']-(model['center_residual_deg']+model['slope_deg_per_century']*(x['year']-model['center_year'])/100) for x in hold]
   p1=json.loads((ROOT/'research/ss-accuracy/SS_OBSERVED_SEVILLE_NODE_TRACE.json').read_text());p2=json.loads((ROOT/'research/ss-accuracy/SS_UJJAIN_LUNAR_STAGE_TRACE.json').read_text())
   specs=[('2019-01-21 observed flash',p1['observation']['flash_jd_ut'])]+[(x['date']+' Swiss opposition',x['swiss_reference_opposition_jd_ut']) for x in p2['cases']]
   events=[point(core,j,name) for name,j in specs]
   return {'source_epoch':{'jd_nominal':str(r.EPOCH),'node_deg':core.reduced(r.EPOCH)['Rahu'],'node_mean_motion_deg_day':float(r.RATES['Rahu']),
             'qualification':'Source creation arithmetic at declared Kali epoch; physical JD/UT mapping is assumed.'},
      'training':train,'training_fit':model,'holdout':hold,
      'holdout_model_deviation_mean_deg':statistics.fmean(errors),'holdout_model_deviation_rms_deg':math.sqrt(statistics.fmean(x*x for x in errors)),
      'events':events,'limitations':['SUBTRACT convention is source-commentary-supported only under the stated zero-phase assumption and does not establish a physical frame.',
       'Swiss ecliptic of date, analytical mean node and SS model ecliptic are not certified identical; no frame-alignment measurement or error interval available.',
       'Swiss reference node and solar positions are modeled, not independent measured node observations; the Seville flash is timed, not an observed node or U2 measurement.',
       'Annual January 1 sampling and linear fit are diagnostic only. Fit was frozen before 2000–2026 holdout and is never applied to source state or predictions.',
       'Clock remains nominal UT-like; no claims of independent epoch authentication, physical rate causation, or local contact validation.']}
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--log',required=True);p.add_argument('--output',required=True);a=p.parse_args();d=run(a.log);Path(a.output).write_text(json.dumps(d,indent=2)+'\n');print(json.dumps({'source_epoch':d['source_epoch'],'training_fit':d['training_fit'],'holdout_rms':d['holdout_model_deviation_rms_deg'],'events':d['events']},indent=2))
