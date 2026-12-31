#!/usr/bin/env python3
"""Ujjain ayana convention and recorded-eclipse provenance audit."""
import argparse,datetime,json,logging,os
from fractions import Fraction as Q
from pathlib import Path
import swisseph as s
from ss_accuracy import diagnostics as diag, r94_workflows as r, ayana_frame, exact
from ss_recovered import ss_eclipse_pipeline_r93 as pipeline, ss_source_eclipse_rules as iv
ROOT=Path(__file__).resolve().parents[1];W='UNVE_R94_DECLARED';GEO=(75.7655,23.1764,0)

def tstr(j):return (datetime.datetime(2000,1,1,12)+datetime.timedelta(days=float(j)-2451545)).isoformat(timespec='seconds')+'Z'
def source(core,jd,kind):
 t=Q(str(jd));p=core.reduced(t);moon=core.corrected(t,'Moon');sun=core.corrected(t,'Sun')
 beta=iv.lunar_latitude_for_core(core,moon['longitude_deg'],p['Rahu'])/60
 lst=(p['Sun']+core.ayana(t)+360*float(t%1)+GEO[0])%360
 ctx=pipeline.day_context_from_angles((moon['longitude_deg']+core.ayana(t))%360,beta,GEO[1],lst)
 return {'ayana_deg':core.ayana(t),'lunar_longitude_sidereal_deg':moon['longitude_deg'],
         'lunar_ecliptic_latitude_deg':beta,'lunar_longitude_for_declination_deg':(moon['longitude_deg']+core.ayana(t))%360,
         'sun_longitude_for_declination_deg':(sun['longitude_deg']+core.ayana(t))%360,
         'declination_deg':ctx.get('declination_deg'),'hour_angle_deg':ctx.get('hour_angle_deg'),
         'geocentric_center_altitude_deg':ctx.get('altitude_deg'),'actual_visibility':'UNKNOWN'}

def run(log):
 s.set_ephe_path(os.environ.get('SS_SWISS_EPHE_PATH','/tmp/ss-swiss-eph'))
 with diag.json_log(log,detail=True):
  with diag.trace('ujjain.ayana',stage='source_commentary_and_local_cases'):
   tt=Q(4533*exact.CIVIL,exact.MY);native=r.Core(W,manda_witness=W);alt=ayana_frame.CommentarySubtractCore(W,manda_witness=W)
   checkpoints={'kali_year_4533_native_deg':native.ayana(r.EPOCH+tt),'kali_year_4533_subtract_deg':alt.ayana(r.EPOCH+tt),
                'qualification':'Paramesvara +14-degree calculated example, assuming stated year and zero phase; not a measured observation.'}
   cases=[]
   for year,month,day in ((2022,11,8),(2026,3,3)):
    j0=s.julday(year,month,day-2,0);flags,times,attributes=s.lun_eclipse_when_loc(j0,GEO,s.FLG_SWIEPH);j=times[0]
    if abs(j-s.julday(year,month,day,12))>1: raise ValueError('Swiss local event not found on requested date')
    eq,flag=s.calc_ut(j,s.MOON,s.FLG_SWIEPH|s.FLG_EQUATORIAL|s.FLG_SPEED)
    if not flag&s.FLG_SWIEPH:raise ValueError('Swiss Moon backend fallback')
    ecl,flag=s.calc_ut(j,s.MOON,s.FLG_SWIEPH|s.FLG_NONUT|s.FLG_SPEED)
    if not flag&s.FLG_SWIEPH:raise ValueError('Swiss Moon backend fallback')
    true_alt=s.azalt(j,s.EQU2HOR,GEO,1013.25,15,eq[:3])[1]
    swiss={'declination_deg':eq[1],'geocentric_center_altitude_deg':true_alt,'ecliptic_longitude_of_date_deg':ecl[0],'ecliptic_latitude_of_date_deg':ecl[1],
           'hour_angle_deg':(s.sidtime(j)*15+GEO[0]-eq[0]+180)%360-180,
           'local_eclipse_flags':flags,'local_max_ist':tstr(j+Q(11,48)).removesuffix('Z')+'+05:30'}
    item={'date':f'{year}-{month:02d}-{day:02d}','comparison_jd_ut':j,'comparison_ut':tstr(j),'swiss':swiss,'native':source(native,j,'lunar'),'commentary_subtract':source(alt,j,'lunar')}
    for name in ('native','commentary_subtract'):
     obs=r.Observer(GEO[1],GEO[0],'SS_NATIVE_PARALLAX');sess=r.Session(Q(str(j))-2,Q(str(j))+2,W,manda_witness=W);sess.core=native if name=='native' else alt
     out=pipeline.source_eclipse_pipeline(sess,obs,kind='lunar');st=out['source_streams']['lunar']; item[name]['lunar_source_status']=out['status'];item[name]['umbral_event_count']=len(st['events']);item[name]['visibility']=out['actual_visibility_status'];item[name]['source_events']=st['events'];item[name]['projection_unresolved']=out['unresolved']
    global_flags,global_times=s.lun_eclipse_when(j0,s.FLG_SWIEPH)
    if abs(global_times[0]-s.julday(year,month,day,12))>1 or not global_flags&s.ECL_TOTAL:raise ValueError('Swiss global total lunar reference unavailable')
    for name in ('native','commentary_subtract'):
     if len(item[name]['source_events'])!=1:raise ValueError('expected one source lunar event')
     contacts=item[name]['source_events'][0]['contacts'];item[name]['global_umbral_contact_minus_swiss_minutes']={label:(float(contacts[key])-global_times[index])*1440 for label,key,index in (('U1','external_first',2),('U2','internal_first',4),('U3','internal_last',5),('U4','external_last',3))}
    cases.append(item);diag.event('ujjain.ayana.case',logging.INFO,date=item['date'],
        native_declination_deg=item['native']['declination_deg'],
        subtract_declination_deg=item['commentary_subtract']['declination_deg'],
        swiss_declination_deg=swiss['declination_deg'],
        native_source_status=item['native']['lunar_source_status'],
        subtract_source_status=item['commentary_subtract']['lunar_source_status'])
   return {'checkpoint':checkpoints,'site':{'latitude_north_deg':GEO[1],'longitude_east_deg':GEO[0],'elevation_m_assumed':0},'cases':cases,
      'recorded_evidence_2022':{'url':'https://hindi.oneindia.com/news/ujjain/chandra-grahan-2022-kshipra-river-ujjain-madhya-pradesh-725534.html','kind':'local news describing post-eclipse ritual activity, not a timed astronomical observation','independent_contact_time_available':False},
      'indian_government_2022_prediction':{'url':'https://www.pib.gov.in/PressReleaseIframePage.aspx?PRID=1874072&lang=2&reg=48','ujjain_moonrise_ist':'17:43','umbral_end_ist':'18:19','kind':'pre-event predicted almanac values; not a measured observation'},
      'limitations':['Two local eclipse cases only; Swiss predictions are not measured positions or independent SS textual evidence.',
       'Assumed nominal source clock as UT, physical SS ecliptic is unverified, Swiss equator of date vs source fixed 24 degrees.',
       'SUBTRACT is an explicit conditional source interpretation, not proof or a silent change of baseline.',
       'Actual visibility, refracted/topocentric horizon, and observed contact times remain unverified.',
       'The sign branch does not change geocentric conjunction/opposition roots or IV umbral contacts.']}
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--log',required=True);p.add_argument('--output',required=True);a=p.parse_args();d=run(a.log);Path(a.output).write_text(json.dumps(d,default=str,indent=2)+'\n');print(json.dumps(d,default=str,indent=2))
