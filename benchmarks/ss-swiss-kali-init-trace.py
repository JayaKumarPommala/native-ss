#!/usr/bin/env python3
"""Sensitivity trace, not a replacement epoch or correction to SS."""
import argparse, importlib.util, json, logging, math, os
from fractions import Fraction as Q
from pathlib import Path
import swisseph as s
from scipy.optimize import brentq
from ss_accuracy import r94_workflows as r, diagnostics as diag, eclipse_intersections as e
from ss_recovered import ss_source_eclipse_rules as iv
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('ss_swiss_full',ROOT/'benchmarks/ss-swiss-kali-full-eclipses.py')
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
W=m.W

def scenario(mode):
 t=r.EPOCH;jd=float(t);base=s.FLG_SWIEPH|s.FLG_SPEED|s.FLG_NONUT
 if mode=='geometric':base|=s.FLG_TRUEPOS|s.FLG_NOABERR|s.FLG_NOGDEFL
 if mode=='j2000_plane':base|=s.FLG_J2000
 calc=s.calc if mode=='same_numeric_jd_tt' else s.calc_ut
 def get(body):
  x,flag=calc(jd,body,base)
  if not flag&s.FLG_SWIEPH:raise RuntimeError('Swiss backend unavailable')
  return x
 sun=get(s.SUN);moon=get(s.MOON);node=get(s.TRUE_NODE if mode=='osculating_node' else s.MEAN_NODE);apog=get(s.MEAN_APOG)
 nod=s.nod_aps if mode=='same_numeric_jd_tt' else s.nod_aps_ut
 aps=nod(jd,s.SUN,base,s.NODBIT_MEAN)[3][0]
 ref=r.Core(W,manda_witness=W);p=ref.reduced(t);z=m.wrap(p['Sun']-sun[0]);targets={'Sun':(sun[0]+z)%360,'Moon':(moon[0]+z)%360}
 desired={'Sun.apsis':(aps+z)%360,'Moon.apsis':(apog[0]+z)%360,'Rahu':(node[0]+z)%360}
 for body in ('Sun','Moon'):
  goal=targets[body];ap=desired[body+'.apsis'];desired[body]=brentq(lambda x:m.wrap(x+ref.manda_correction(x,ap,body)-goal),goal-15,goal+15)%360
 offsets={k:m.wrap(v-p[k]) for k,v in desired.items()};c=m.InitializedCore(offsets)
 source_moon=c.corrected(t,'Moon')['longitude_deg'];source_lat=iv.lunar_latitude_for_core(c,source_moon,c.reduced(t)['Rahu'])
 details={'mode':mode,'admissibility':('INVALID_MIXED_OR_UNVERIFIED_PLANE' if mode=='j2000_plane' else 'SENSITIVITY_ONLY_NOT_CERTIFIED'), 'swiss_tt_minus_ut_hours':s.deltat(jd)*24,'swiss_sun_deg':sun[0],'swiss_moon_deg':moon[0], 'swiss_sun_lat_arcmin':sun[1]*60,'swiss_moon_lat_arcmin':moon[1]*60,'swiss_node_deg':node[0],'swiss_solar_apogee_deg':aps,'swiss_lunar_apogee_deg':apog[0], 'ss_latitude_at_anchor_arcmin':source_lat,'ss_minus_swiss_latitude_arcmin':source_lat-moon[1]*60,'offsets_deg':offsets,'events':[]}
 fixture=json.loads((ROOT/'research/ss-accuracy/NASA_ECLIPSE_2026_INPUT.json').read_text())
 references=json.loads((ROOT/'research/ss-accuracy/SS_SWISS_KALI_FULL_ECLIPSES.json').read_text())['years']['2026']
 for entry in fixture['events']:
  date=entry['nasa_greatest_ut'];y,mo,d=int(date[:4]),int(date[5:7]),int(date[8:10]);h,mi,se=int(date[11:13]),int(date[14:16]),int(date[17:19]);j=Q(str(s.julday(y,mo,d,h+mi/60+se/3600)))
  sess=r.Session(j-2,j+2,W,manda_witness=W);sess.core=c;kind=entry['kind'];ev=sess.events('NEW_MOON' if kind=='SOLAR' else 'FULL_MOON')['events'];near=min(ev,key=lambda x:abs(x['jd']-j));x=e._instant(c,near,kind,'RANGANATHA_RECURRENCE')
  swiss_jd=min((Q(str(v['reference']['jd_ut'])) for v in references[kind]['matches']),key=lambda x:abs(x-j))
  item={'id':entry['id'],'phase_minus_nasa_greatest_min':float(near['jd']-j)*1440,'phase_minus_swiss_greatest_min':float(near['jd']-swiss_jd)*1440,'latitude_arcmin':x['lunar_latitude_arcmin'],'status':x.get('envelope_status',x.get('intersection_status'))}
  details['events'].append(item);diag.event('swiss_kali.trace.event',logging.DEBUG,mode=mode,**item)
 diag.event('swiss_kali.trace.initialization',logging.INFO,mode=mode,ss_minus_swiss_latitude_arcmin=details['ss_minus_swiss_latitude_arcmin'],offsets=offsets)
 return details

def run(log):
 s.set_ephe_path(os.environ.get('SS_SWISS_EPHE_PATH','/tmp/ss-swiss-eph'))
 with diag.json_log(log,detail=True):
  with diag.trace('swiss_kali.trace',stage='frame_clock_node_sensitivities'):
   return [scenario(x) for x in ('baseline','same_numeric_jd_tt','geometric','j2000_plane','osculating_node')]
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--log',required=True);p.add_argument('--output',required=True);a=p.parse_args();d=run(a.log);Path(a.output).write_text(json.dumps(d,indent=2)+'\n');print(json.dumps(d,indent=2))
