#!/usr/bin/env python3
"""Geocentric SS versus Swiss lunar latitude zero-crossing diagnostic."""
import argparse,datetime,json,logging,os
from fractions import Fraction as Q
from pathlib import Path
from scipy.optimize import brentq
import swisseph as s
from ss_accuracy import diagnostics as diag,r94_workflows as r
from ss_recovered import ss_source_eclipse_rules as iv
ROOT=Path(__file__).resolve().parents[1];W='UNVE_R94_DECLARED';FLAGS=s.FLG_SWIEPH|s.FLG_NONUT|s.FLG_SPEED

def timestamp(j):return (datetime.datetime(2000,1,1,12)+datetime.timedelta(days=float(j)-2451545)).isoformat(timespec='seconds')+'Z'

def native_beta(core,j):
 t=Q(str(j));p=core.reduced(t);moon=core.corrected(t,'Moon')['longitude_deg']
 return iv.lunar_latitude_for_core(core,moon,p['Rahu'])

def swiss_beta(j):
 p,flag=s.calc_ut(float(j),s.MOON,FLAGS)
 if not flag&s.FLG_SWIEPH:raise ValueError('Swiss backend fallback rejected')
 return p[1]*60

def crossing(fn,center):
 # Uniform 3-hour brackets; node crossings are slower than this sampling scale.
 grid=[center-5+i/8 for i in range(81)]; vals=[fn(x) for x in grid];roots=[]
 for a,b,va,vb in zip(grid,grid[1:],vals,vals[1:]):
  if va==0: root=a
  elif va*vb<0:root=brentq(fn,a,b,xtol=1e-9)
  else:continue
  slope=(fn(root+1/1440)-fn(root-1/1440))*720
  if abs(slope)<1e-5:raise ValueError('unresolved latitude crossing direction')
  if not roots or abs(root-roots[-1]['jd'])>1e-4:roots.append({'jd':root,'direction':'ASCENDING' if slope>0 else 'DESCENDING','slope_arcmin_day':slope,'latitude_at_root_arcmin':fn(root)})
 if not roots:raise ValueError('no node crossing in ±5 days')
 return min(roots,key=lambda x:abs(x['jd']-center))

def cases():
 flash=json.loads((ROOT/'research/ss-accuracy/SS_OBSERVED_SEVILLE_NODE_TRACE.json').read_text())['observation']['flash_jd_ut']
 obs=json.loads((ROOT/'research/ss-accuracy/MEASURED_CRATER_2022_TESKE.json').read_text())
 last=next(x for x in obs['measured_entries'] if x['feature']=='Langrenus');hh,mm,ss=map(int,last['time_ut'].split(':'))
 crater=s.julday(2022,11,8,hh+mm/60+ss/3600)
 shadow=json.loads((ROOT/'research/ss-accuracy/SS_ECLIPSE_CLOCK_FRAME_DECOMPOSITION.json').read_text())['observed_shadow_2021']
 mid=next(x for x in shadow['samples'] if x['sample']=='swiss_greatest')['jd_ut']
 opp=json.loads((ROOT/'research/ss-accuracy/SS_UJJAIN_LUNAR_STAGE_TRACE.json').read_text())['cases']
 mar=next(x for x in opp if x['date']=='2026-03-03')['swiss_reference_opposition_jd_ut']
 return [('2019 Seville measured flash',flash,'measured flash time; not measured node crossing'),
         ('2021 Canberra shadow estimate',mid,'Swiss maximum chosen as search center; photographic sample times unavailable'),
         ('2022 Louisville crater entry',crater,'observed crater entry; uncertainty unspecified; not measured node crossing'),
         ('2026 March Swiss opposition',mar,'Swiss model opposition; not independent observation')]

def run(log):
 s.set_ephe_path(os.environ.get('SS_SWISS_EPHE_PATH','/tmp/ss-swiss-eph'));core=r.Core(W,manda_witness=W);out=[]
 with diag.json_log(log,detail=True):
  with diag.trace('eclipse.node_crossings',stage='observed_cases_and_zeroes'):
   for label,center,provenance in cases():
    src=crossing(lambda t:native_beta(core,t),center);ref=crossing(swiss_beta,center)
    if src['direction']!=ref['direction']:raise ValueError('source and Swiss nearest crossings have different branches')
    row={'case':label,'search_center_jd':center,'center_provenance':provenance,'source':src,'swiss':ref,
         'source_crossing_ut_like':timestamp(src['jd']),'swiss_crossing_ut':timestamp(ref['jd']),
         'source_minus_swiss_crossing_hours':(src['jd']-ref['jd'])*24,
         'source_beta_at_swiss_crossing_arcmin':native_beta(core,ref['jd']),
         'swiss_beta_at_source_crossing_arcmin':swiss_beta(src['jd']),
         'qualification':'Both values are computed geocentric latitude-zero crossings; the observation identifies an eclipse but does not measure this crossing. SS and Swiss planes and source UT-like clock not certified equivalent.'}
    out.append(row);diag.event('eclipse.node_crossings.case',logging.INFO,**row)
   same_branch=[]
   for i, a in enumerate(out):
    for b in out[i+1:]:
     if a['source']['direction']==b['source']['direction']:
      yr=(b['swiss']['jd']-a['swiss']['jd'])/365.2425
      same_branch.append({'from_case':a['case'],'to_case':b['case'],'years':yr,
       'change_in_crossing_offset_hours':b['source_minus_swiss_crossing_hours']-a['source_minus_swiss_crossing_hours'],
       'qualification':'Difference between two time offsets, not a fitted SS revolution-rate or physical epoch correction.'})
   return {'cases':out,'same_branch_offset_changes':same_branch,'source_epoch_jd':str(r.EPOCH),
     'source_node_count':-232238,'source_constants_changed':False,
     'limitations':['Source and Swiss ecliptic planes and time scales are not authenticated as equivalent.',
      'Neither observed flash, crater shadow entry, nor observer-derived shadow diameter is a measurement of a node-crossing time.',
      'Swiss positions are numerical-model outputs, not independent eclipse contact observations.',
      'A crossing-time lag combines phase, node, clock, plane and periodic motion; differences between cases do not identify a unique parameter.',
      'This is a targeted ±5-day search, not a survey of all eclipses or a certified full draconic-period fit.']}
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--log',required=True);p.add_argument('--output',required=True);a=p.parse_args();d=run(a.log);Path(a.output).write_text(json.dumps(d,indent=2)+'\n');print(json.dumps(d,indent=2))
