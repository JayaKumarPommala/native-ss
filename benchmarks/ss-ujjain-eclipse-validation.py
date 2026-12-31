#!/usr/bin/env python3
"""Ujjain site-clock and Swiss eclipse comparison using the isolated Kali test."""
import argparse,datetime,importlib.util,json,logging,math,os
from fractions import Fraction as Q
from pathlib import Path
import swisseph as s
from ss_accuracy import r94_workflows as r, diagnostics as diag
from ss_recovered import ss_eclipse_pipeline_r93 as pipeline

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('swiss_full',ROOT/'benchmarks/ss-swiss-kali-full-eclipses.py')
full=importlib.util.module_from_spec(spec);spec.loader.exec_module(full)
SITE={'longitude_east_deg':75.7655,'latitude_north_deg':23.1764,'elevation_m_assumed':0}

def iso(jd,offset=0):
 return (datetime.datetime(2000,1,1,12)+datetime.timedelta(days=float(jd)-2451545,minutes=offset)).isoformat(timespec='seconds')

def get_local(year,kind):
 start=s.julday(year,1,1,0);end=s.julday(year+1,1,1,0);t=start-5;out=[]
 fn=s.sol_eclipse_when_loc if kind=='SOLAR' else s.lun_eclipse_when_loc
 while True:
  flags,times,attrs=fn(t,(SITE['longitude_east_deg'],SITE['latitude_north_deg'],SITE['elevation_m_assumed']),s.FLG_SWIEPH)
  if times[0]>=end: break
  if times[0]>=start:out.append({'jd_ut':times[0],'ut':iso(times[0]),'ist':iso(times[0],330),
      'flags':flags,'partial':bool(flags&s.ECL_PARTIAL),'total':bool(flags&s.ECL_TOTAL),
      'annular':bool(flags&s.ECL_ANNULAR) if kind=='SOLAR' else False,
      'penumbral':bool(flags&s.ECL_PENUMBRAL) if kind=='LUNAR' else False,
      'magnitude':attrs[0], 'apparent_altitude_deg':attrs[6],
      'solar_obscuration_fraction':attrs[2] if kind=='SOLAR' else None,
      'reported_time_slots_ist':[iso(t,330) if t else None for t in times],
      'slot_convention':'Swiss when_loc: solar 1/4 first/last contact; lunar 2/3 partial begin/end, 8/9 moonrise/moonset; absent means Swiss did not report it'})
  t=times[0]+10
 return out

def compare(log):
 s.set_ephe_path(os.environ.get('SS_SWISS_EPHE_PATH','/tmp/ss-swiss-eph'))
 with diag.json_log(log,detail=True):
  with diag.trace('ujjain.validation',stage='epoch_and_2026_2027'):
   core,anchor=full.initialize(); observer=r.Observer(SITE['latitude_north_deg'],SITE['longitude_east_deg'],'SS_NATIVE_PARALLAX')
   results={'site':SITE,'epoch_nominal_jd':str(r.EPOCH),'julian_epoch_ut':s.revjul(float(r.EPOCH),s.JUL_CAL),
      'julian_epoch_mean_local':s.revjul(float(r.EPOCH)+SITE['longitude_east_deg']/360,s.JUL_CAL),
      'difference_from_75_46_mean_solar_seconds':(SITE['longitude_east_deg']-(75+46/60))*240,
      'ist_ahead_of_local_mean_seconds':(82.5-SITE['longitude_east_deg'])*240,'anchor':anchor,'events':[],'local_reference':{}}
   references=json.loads((ROOT/'research/ss-accuracy/SS_SWISS_KALI_FULL_ECLIPSES.json').read_text())['years']
   for year in (2026,2027):
    results['local_reference'][str(year)]={k:get_local(year,k) for k in ('SOLAR','LUNAR')}
    for kind in ('SOLAR','LUNAR'):
     for match in references[str(year)][kind]['matches']:
      target=match['reference'];j=target['jd_ut'];local=[x for x in results['local_reference'][str(year)][kind] if abs(x['jd_ut']-j)<2]
      if len(local)>1:raise ValueError('ambiguous local eclipse match')
      session=r.Session(Q(str(j))-2,Q(str(j))+2,full.W,manda_witness=full.W);session.core=core
      out=pipeline.source_eclipse_pipeline(session,observer,kind=kind.lower())
      stream=out['source_streams'][kind.lower()]
      native=r.Session(Q(str(j))-2,Q(str(j))+2,full.W,manda_witness=full.W)
      control=pipeline.source_eclipse_pipeline(native,observer,kind=kind.lower())
      item={'year':year,'kind':kind,'swiss_global_max_ut':iso(j),'swiss_global_flags':target,
           'swiss_local_match':local[0] if local else None,
           'source_status':out['status'],'source_event_count':len(out['events']),
           'source_stream':stream,'unresolved':out['unresolved'],
           'source_visibility':out['actual_visibility_status'],
           'native_baseline_control':{'status':control['status'],'event_count':len(control['events']),
              'stream':control['source_streams'][kind.lower()],'unresolved':control['unresolved'],
              'actual_visibility':control['actual_visibility_status']},
           'source_qualification':out['qualification']}
      results['events'].append(item)
      diag.event('ujjain.validation.event',logging.INFO,year=year,kind=kind,global_jd_ut=j,
                 swiss_local_visible=bool(local),source_status=out['status'],source_event_count=len(out['events']),source_visibility=out['actual_visibility_status'])
   return results
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--log',required=True);p.add_argument('--output',required=True);a=p.parse_args()
 data=compare(a.log);Path(a.output).write_text(json.dumps(data,default=str,indent=2)+'\n');print(json.dumps(data['local_reference'],indent=2));print('source_events',len(data['events']))
