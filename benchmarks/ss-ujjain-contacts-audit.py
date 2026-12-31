#!/usr/bin/env python3
"""Compare matching contact types; preserve global/local and horizon semantics."""
import argparse,datetime,json,logging,os
from fractions import Fraction as Q
from pathlib import Path
import swisseph as s
from ss_accuracy import diagnostics as diag
from ss_accuracy import r94_workflows as r
from ss_recovered import ss_eclipse_pipeline_r93 as pipeline
ROOT=Path(__file__).resolve().parents[1]

def f(jd):return float(Q(str(jd)))
def utc(jd):return (datetime.datetime(2000,1,1,12)+datetime.timedelta(days=f(jd)-2451545)).isoformat(timespec='seconds')+'Z'
def contact(source,reference,label):
 return {'contact':label,'source_ut_like':utc(source),'swiss_ut':utc(reference),'source_minus_swiss_minutes':(f(source)-float(reference))*1440}

def run(log):
 s.set_ephe_path(os.environ.get('SS_SWISS_EPHE_PATH','/tmp/ss-swiss-eph'))
 fixture=json.loads((ROOT/'research/ss-accuracy/SS_UJJAIN_ECLIPSE_VALIDATION.json').read_text())
 with diag.json_log(log,detail=True):
  with diag.trace('ujjain.contacts',stage='match_like_contacts'):
   rows={};events=fixture['events']
   row=next(x for x in events if x['year']==2026 and x['kind']=='LUNAR' and x['swiss_local_match'])
   ev=row['native_baseline_control']['stream']['events'][0];syzygy=f(ev['syzygy']);flag,global_times=s.lun_eclipse_when(syzygy-2,s.FLG_SWIEPH)
   if not flag & s.ECL_TOTAL:raise ValueError('expected Swiss global 2026 total lunar event')
   contacts=ev['contacts'];lunar=[]
   for label,key,index in [('U1','external_first',2),('U2','internal_first',4),('U3','internal_last',5),('U4','external_last',3)]:
    if not global_times[index]:raise ValueError('missing Swiss umbral contact')
    lunar.append(contact(contacts[key],global_times[index],label))
   rows['2026_lunar']={'comparison':'GLOBAL_GEOCENTRIC_UMBRAL_CONTACTS','contacts':lunar,
       'swiss_local_moonrise_ut':utc(row['swiss_local_match']['jd_ut']),
       'source_local_visibility':'UNKNOWN','source_projection':row['native_baseline_control']['status'],
       'qualification':'Moonrise is Swiss horizon model; do not substitute it as SS-computed rise. U1-U4 are global umbral contacts; source clock UT-like.'}
   jd=row['swiss_local_match']['jd_ut']; site=(75.7655,23.1764,0)
   core=r.Core('UNVE_R94_DECLARED',manda_witness='UNVE_R94_DECLARED')
   state=pipeline._state(core,ev,Q(str(jd)),r.Observer(site[1],site[0],'SS_NATIVE_PARALLAX'))
   if 'day_context' not in state or 'altitude_deg' not in state['day_context']:raise ValueError('source day-context unavailable')
   sc=state['day_context'];eq,flags=s.calc_ut(jd,s.MOON,s.FLG_SWIEPH|s.FLG_EQUATORIAL)
   if not flags&s.FLG_SWIEPH:raise ValueError('Swiss fallback not permitted')
   _,true_alt,_=s.azalt(jd,s.EQU2HOR,site,1013.25,15,eq[:3])
   hour=(s.sidtime(jd)*15+site[0]-eq[0]+180)%360-180
   rows['2026_lunar']['same_time_geocentric_horizon_diagnostic']={
    'source_altitude_deg':sc['altitude_deg'],'swiss_altitude_deg':true_alt,
    'source_declination_deg':sc['declination_deg'],'swiss_declination_deg':eq[1],
    'source_hour_angle_deg':sc['hour_angle_deg'],'swiss_hour_angle_deg':hour,
    'qualification':'Geocentric center altitudes, same nominal UT, no refraction; SS and Swiss planes, coordinate conventions, clock and source positions differ. Not a unique cause.'}
   diag.event('ujjain.contacts.horizon',logging.INFO,**rows['2026_lunar']['same_time_geocentric_horizon_diagnostic'])
   row=next(x for x in events if x['year']==2027 and x['kind']=='SOLAR' and x['swiss_local_match'])
   ev=row['native_baseline_control']['stream']['events'][0];source=ev['contacts']['external']
   _,times,_=s.sol_eclipse_when_loc(s.julday(2027,1,1,0),(75.7655,23.1764,0),s.FLG_SWIEPH)
   if abs(times[0]-row['swiss_local_match']['jd_ut'])>1e-5 or not times[1] or not times[4]:raise ValueError('Swiss local solar contacts unavailable')
   solar=[contact(source[0],times[1],'C1'),contact(source[1],times[4],'C4')]
   rows['2027_solar']={'comparison':'UJJAIN_LOCAL_SOLAR_CONTACT_CANDIDATES','contacts':solar,
      'source_local_visibility':'UNKNOWN','source_classification':ev['classification'],
      'qualification':'SS V contacts are model candidates without a certified horizon or refraction test; Swiss contact values are computed predictions.'}
   for k,v in rows.items():diag.event('ujjain.contacts.result',logging.INFO,case=k,contacts=v['contacts'],source_visibility=v['source_local_visibility'])
   return rows
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--log',required=True);p.add_argument('--output',required=True);a=p.parse_args();d=run(a.log);Path(a.output).write_text(json.dumps(d,indent=2)+'\n');print(json.dumps(d,indent=2))
