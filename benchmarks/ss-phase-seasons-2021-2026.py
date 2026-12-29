#!/usr/bin/env python3
"""Six-year SS/Swiss same-event phase audit; Swiss reference is not observation."""
import argparse
import json
import statistics
from datetime import datetime, timedelta
from fractions import Fraction
from scipy.optimize import brentq
import swisseph as swe
from ss_accuracy import exact, r94_workflows as r, eclipse_intersections as ei
from ss_recovered import ss_source_eclipse_rules as iv

EVENTS={
 '2021-05-26':'TOTAL','2021-11-19':'PARTIAL',
 '2022-05-16':'TOTAL','2022-11-08':'TOTAL',
 '2025-03-14':'TOTAL','2025-09-07':'TOTAL',
 '2026-03-03':'TOTAL','2026-08-28':'PARTIAL'}
NAMES=('SISIRA','VASANTA','GRISMA','VARSA','SARAD','HEMANTA')

def wrap(x):return (x+180)%360-180

def stamp(j):
 y,m,d,h=swe.revjul(j)
 return (datetime(y,m,d)+timedelta(hours=h)).isoformat(timespec='seconds')+'Z'

def run(witness,flags):
 rows=[]
 for year in range(2021,2027):
  lo=swe.julday(year,1,1,0);hi=swe.julday(year+1,1,1,0)
  session=r.Session(str(lo),str(hi),'UNVE_R94_DECLARED',manda_witness=witness)
  for typ in ('NEW_MOON','FULL_MOON'):
   target=0 if typ=='NEW_MOON' else 180
   for event in session.events(typ)['events']:
    t=event['jd'];j=float(t)
    def reference(x,which):
     a,af=swe.calc_ut(x,swe.SUN,flags); b,bf=swe.calc_ut(x,swe.MOON,flags)
     if not (af&swe.FLG_SWIEPH and bf&swe.FLG_SWIEPH):raise RuntimeError('Swiss fallback forbidden')
     return (wrap(b[0]-a[0]-target),a,b)[which]
    q=brentq(lambda x:reference(x,0),j-1,j+1,xtol=1e-9)
    core=session.core;sun=core.corrected(t,'Sun');moon=core.corrected(t,'Moon');p=core.reduced(t)
    source_sayana=(sun['longitude_deg']+core.ayana(t))%360
    # SS XIV 9–10, classified using this implementation's inherited +ayana convention.
    idx=int(((source_sayana-270)%360)//60)
    raw_idx=int(((sun['longitude_deg']-270)%360)//60)
    sw_sun=reference(j,1);sw_moon=reference(j,2)
    dt=stamp(j);date=dt[:10]
    rows.append(dict(kind=typ,ss_utc_nominal=dt,swiss_utc=stamp(q),
      ss_minus_swiss_minutes=(j-q)*1440, ss_true_elongation_residual_deg=wrap(moon['longitude_deg']-sun['longitude_deg']-target),
      swiss_true_elongation_residual_at_ss_deg=reference(j,0),
      ss_mean_elongation_residual_deg=wrap(p['Moon']-p['Sun']-target),
      ss_lunar_manda_deg=moon['manda_deg'],ss_solar_manda_deg=sun['manda_deg'],
      ss_source_sayana_deg=source_sayana,ritu=NAMES[idx],ayana='UTTARAYANA' if idx<3 else 'DAKSINAYANA',
      ss_source_raw_sun_deg=sun['longitude_deg'],raw_solar_sign_bin=NAMES[raw_idx],
      mean_sun_minus_node_mod_180_deg=(p['Sun']-p['Rahu'])%180,
      ss_lunar_latitude_arcmin=iv.lunar_latitude_for_core(core,moon['longitude_deg'],p['Rahu']),
      swiss_lunar_latitude_arcmin=sw_moon[1]*60,
      catalog_label=EVENTS.get(date) if typ=='FULL_MOON' else None,
      ss_lunar_opposition_class=ei._instant(core,event,'LUNAR','RANGANATHA_RECURRENCE')['intersection_status'] if date in EVENTS and typ=='FULL_MOON' else None))
 rows.sort(key=lambda x:x['ss_utc_nominal'])
 summary={}
 for group in ['UTTARAYANA','DAKSINAYANA']:
  x=[z['ss_minus_swiss_minutes'] for z in rows if z['ayana']==group]
  summary[group]=dict(n=len(x),early=sum(a<0 for a in x),late=sum(a>0 for a in x),
   mean_minutes=statistics.mean(x),median_minutes=statistics.median(x),minimum_minutes=min(x),maximum_minutes=max(x))
 return dict(manda_witness=witness or 'CONTINUOUS_BASELINE',n=len(rows),summary=summary,rows=rows)

def main():
 p=argparse.ArgumentParser();p.add_argument('--ephe-path',required=True);args=p.parse_args();swe.set_ephe_path(args.ephe_path)
 n=exact.REV['MOON']-exact.REV['SUN'];d=exact.CIVIL
 cycles=[]
 for k in (6,12):
  t=Fraction(k*d,n); sun=t*r.RATES['Sun'];nodeaxis=t*(r.RATES['Sun']-r.RATES['Rahu'])
  cycles.append(dict(lunations=k,days=float(t),solar_advance_deg=float(sun),node_axis_advance_mod_180_deg=float(nodeaxis%180)))
 out=dict(status='DIAGNOSTIC_NOT_CERTIFICATION',period='2021-01-01 through 2026-12-31 by SS root ownership',
  ss_constants=dict(civil_days=d,synodic_revolutions=n,synodic_rate_deg_day=float(360*n/d)),mean_cycles=cycles,
  qualification='SS six seasons use SS source solar longitude plus R94 ayana convention; Swiss is a computed same-event reference. No fitting, observational claim or global eclipse test.',
  runs=[run(None,swe.FLG_SWIEPH|swe.FLG_TRUEPOS|swe.FLG_NONUT),run('UNVE_R94_DECLARED',swe.FLG_SWIEPH|swe.FLG_TRUEPOS|swe.FLG_NONUT)])
 print(json.dumps(out,indent=2))
if __name__=='__main__':main()
