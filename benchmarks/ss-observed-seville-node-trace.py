#!/usr/bin/env python3
"""Trace SS node and eclipse geometry at the observed 2019 Seville flash."""
import argparse,datetime,importlib.util,json,logging,os
from fractions import Fraction as Q
from pathlib import Path
import swisseph as s
from ss_accuracy import diagnostics as diag, r94_workflows as r, exact
from ss_recovered import ss_eclipse_pipeline_r93 as pipe
ROOT=Path(__file__).resolve().parents[1];W='UNVE_R94_DECLARED'
spec=importlib.util.spec_from_file_location('stage_trace',ROOT/'benchmarks/ss-ujjain-lunar-stage-trace.py');stage=importlib.util.module_from_spec(spec);spec.loader.exec_module(stage)

def iso(j):return (datetime.datetime(2000,1,1,12)+datetime.timedelta(days=float(j)-2451545)).isoformat(timespec='seconds')+'Z'

def run(log):
 s.set_ephe_path(os.environ.get('SS_SWISS_EPHE_PATH','/tmp/ss-swiss-eph'))
 with diag.json_log(log,detail=True):
  with diag.trace('observed_seville.trace',stage='kali_epoch_to_2019_flash'):
   j=s.julday(2019,1,21,4+41/60+38.09/3600);core=r.Core(W,manda_witness=W)
   session=r.Session(Q(str(j))-2,Q(str(j))+2,W,manda_witness=W)
   result=pipe.source_eclipse_pipeline(session,None,kind='lunar');events=result['source_streams']['lunar']['events']
   if len(events)!=1 or events[0]['classification']!='total':raise ValueError('expected one source global total event')
   ev=events[0];c=ev['contacts'];flag,ref=s.lun_eclipse_when(j-2,s.FLG_SWIEPH)
   if not flag&s.ECL_TOTAL or not ref[4]<j<ref[5]:raise ValueError('Swiss reference total interval mismatch')
   u2=float(c['internal_first']);u3=float(c['internal_last']);mid=float(ev['syzygy']);op=stage.ref_opposition(ref[0]);phase=(mid-op)*1440
   pairs=[]
   for label,key,i in (('U1','external_first',2),('U2','internal_first',4),('U3','internal_last',5),('U4','external_last',3)):
    source=float(c[key]);res=(source-ref[i])*1440;duration=((source-mid)-(ref[i]-op))*1440
    if abs(res-phase-duration)>1e-5:raise ArithmeticError('contact decomposition identity failed')
    pairs.append({'contact':label,'source_ut_like':iso(source),'swiss_ut':iso(ref[i]),'source_minus_swiss_minutes':res,'source_minus_swiss_relative_opposition_minutes':duration})
   observed={'source_url':'https://arxiv.org/abs/1905.04487','full_text':'https://oup.silverchair-cdn.com/article-minimal/5480892',
      'observation_site':'Seville, Spain; no precise observer coordinates supplied',
      'flash_ut':'2019-01-21T04:41:38.09','reported_flash_time_uncertainty_seconds':0.01,
      'flash_jd_ut':j,'reported_context':'authors state flash occurred about 21 seconds after start of totality',
      'qualification':'The quoted timing uncertainty applies to the flash, not to a measured umbral contact; no independently measured contact uncertainty is supplied.'}
   checkpoints=[]
   for year in (1800,1900,2000):
    check=stage.state(core,s.julday(year,1,1,12),'jan1_'+str(year));checkpoints.append(check)
   out={'observation':observed,'epoch':{'axis':'R94 nominal JD','jd_nominal':str(r.EPOCH),'state_deg':core.reduced(r.EPOCH),
        'lunar_node_revolutions_per_mahayuga':exact.REV['MOON_NODE'],'lunar_node_mean_motion_deg_per_day':float(r.RATES['Rahu']),
        'node_period_days':float(360/abs(r.RATES['Rahu'])),
        'qualification':'Kali epoch is an assumed source clock origin, not proven observed event. R94 nominal JD treated as UT-like.'},
      'checkpoints':checkpoints,'at_observed_flash':stage.state(core,j,'observed_flash'),
      'swiss_opposition':stage.state(core,op,'swiss_opposition'),'source_opposition':stage.state(core,mid,'source_opposition'),
      'source_minus_swiss_opposition_minutes':phase,'contact_comparison':pairs,
      'event_state_check':{'paper_reports_totality_at_flash':True,'source_global_total_interval_contains_flash':u2<=j<=u3,
         'flash_minus_source_total_start_minutes':(j-u2)*1440,'swiss_global_total_interval_contains_flash':ref[4]<=j<=ref[5],
         'flash_minus_swiss_total_start_seconds':(j-ref[4])*86400,
         'source_visibility':'UNKNOWN','source_projection_status':result['status'],
         'qualification':'Global geometric classification only; paper’s reported totality is contextual, not an independently timed measured contact.'},
      'limitations':['Swiss mean and true nodes use definitions and an ecliptic frame not authenticated as equal to SS source pata/plane.',
        'Sun-relative angles remove a common zero rotation only; they do not align planes or guarantee true/apparent conventions.',
        'The flash time is a measured event, but its 0.01 s uncertainty is not a U2/U3 measurement.',
        'SS IV contact formulas and original constants are unchanged; no reference value initializes or fits the native state.',
        'Source JD is UT-like without certified time-scale transformation or uncertainty; no full physical site visibility result is claimed.']}
   diag.event('observed_seville.flash',logging.INFO,flash_jd=j,source_total=out['event_state_check']['source_global_total_interval_contains_flash'],swiss_total=True,source_minus_swiss_opposition_minutes=phase)
   return out
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--log',required=True);p.add_argument('--output',required=True);a=p.parse_args();d=run(a.log);Path(a.output).write_text(json.dumps(d,indent=2,default=str)+'\n');print(json.dumps(d,indent=2,default=str))
