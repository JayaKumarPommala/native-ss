#!/usr/bin/env python3
"""Track unanchored SS at every Swiss global solar-eclipse event, 1500–2026.
No SS solar visibility or global shadow classification is claimed.
"""
import argparse, csv, ctypes, json, logging, statistics
from fractions import Fraction
from scipy.optimize import brentq
from eclipse_drift_1500 import Swiss, wrap, ss, iv, swiss_position, jd_year
LOG=logging.getLogger('ss.solar_eclipse_drift_1500')

def events(sw,start,end):
    fn=sw.lib.swe_sol_eclipse_when_glob
    fn.argtypes=[ctypes.c_double,ctypes.c_int,ctypes.c_int,ctypes.POINTER(ctypes.c_double),ctypes.c_int,ctypes.c_char_p]
    fn.restype=ctypes.c_int;t=start
    while True:
        out=(ctypes.c_double*10)();err=ctypes.create_string_buffer(256)
        flag=fn(t,2,0,out,0,err)
        if flag<0:raise RuntimeError(err.value.decode())
        if out[0]<=t:raise RuntimeError('non-increasing Swiss solar search')
        if out[0]>=end:break
        typ='hybrid' if flag&32 else 'total' if flag&4 else 'annular' if flag&8 else 'partial' if flag&16 else 'unknown'
        yield out[0],typ;t=out[0]+.1

def run(library,ephe,csvpath,jsonpath):
    sw=Swiss(library,ephe);core=ss.Core('UNVE_R94_DECLARED',manda_witness='UNVE_R94_DECLARED');rows=[]
    for maxjd,typ in events(sw,sw.julday(1500),sw.julday(2027)):
        def sr(t):return wrap(sw.calc(t,1)-sw.calc(t,0))
        ref=brentq(sr,maxjd-1,maxjd+1,xtol=1e-9)
        def phase(t):
            q=Fraction(str(t));return wrap(core.corrected(q,'Moon')['longitude_deg']-core.corrected(q,'Sun')['longitude_deg'])
        native=brentq(phase,ref-2,ref+2,xtol=1e-9)
        q=Fraction(str(ref));p=core.reduced(q);moon=core.corrected(q,'Moon');sun=core.corrected(q,'Sun')
        beta=float(iv.lunar_latitude_for_core(core,moon['longitude_deg'],p['Rahu']));_,swlat=swiss_position(sw,ref,1)
        year,month,day,hour=jd_year(sw,maxjd)
        row=dict(year=year,month=month,day=day,hour_utc=round(hour,7),swiss_maximum_jd=maxjd,swiss_type=typ,
         swiss_conjunction_jd=ref,ss_conjunction_jd=native,conjunction_difference_minutes=(native-ref)*1440,
         ss_latitude_at_reference_conjunction_arcmin=beta,swiss_latitude_at_reference_conjunction_arcmin=swlat*60,
         latitude_difference_arcmin=beta-swlat*60,node_difference_deg=wrap(p['Rahu']-sw.calc(ref,10)),
         mandocca_minus_swiss_mean_apogee_deg=wrap(p['Moon.apsis']-sw.calc(ref,12)),lunar_manda_deg=moon['manda_deg'],solar_manda_deg=sun['manda_deg'])
        rows.append(row);LOG.debug('year=%d type=%s conjunction_min=%+.4f beta_diff=%+.4f node_diff=%+.4f',year,typ,row['conjunction_difference_minutes'],row['latitude_difference_arcmin'],row['node_difference_deg'])
    with open(csvpath,'w',encoding='utf8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
    groups=[]
    for lo,hi in [(1500,1599),(1600,1699),(1700,1799),(1800,1899),(1900,1999),(2000,2026)]:
        a=[x for x in rows if lo<=x['year']<=hi]; avg=lambda k:statistics.fmean(x[k] for x in a)
        groups.append(dict(years=f'{lo}–{hi}',n=len(a),mean_conjunction_min=avg('conjunction_difference_minutes'),mean_abs_conjunction_min=statistics.fmean(abs(x['conjunction_difference_minutes']) for x in a),mean_abs_lat_arcmin=statistics.fmean(abs(x['latitude_difference_arcmin']) for x in a),mean_node_deg=avg('node_difference_deg'),mean_apsis_deg=avg('mandocca_minus_swiss_mean_apogee_deg')))
    result={'interval':'1500–2026, proleptic Gregorian','event_count':len(rows),'ss_seeded_by_swiss':False,'ss_constants_changed':False,'baseline_changed':False,'reference':'Swiss Ephemeris 2.10.03 global solar eclipses','century_groups':groups,'limitations':'Reference solar eclipses only; no completeness or false-positive scan, observer, local visibility, or SS solar eclipse type. Phase roots are geocentric conjunction, not eclipse maximum/contact. Swiss model is not an observation. SS nominal JD assumed UT; frame and time-scale uncertainties remain.'}
    with open(jsonpath,'w',encoding='utf8') as f:json.dump(result,f,indent=2,ensure_ascii=False)
    LOG.info('complete n=%d',len(rows));return result
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--library',required=True);p.add_argument('--ephe-dir',required=True);p.add_argument('--csv',required=True);p.add_argument('--json',required=True);p.add_argument('--log',required=True);p.add_argument('--debug',action='store_true');a=p.parse_args();logging.basicConfig(filename=a.log,filemode='x',level=logging.DEBUG if a.debug else logging.INFO,format='%(asctime)s %(levelname)s %(message)s');print(json.dumps(run(a.library,a.ephe_dir,a.csv,a.json),ensure_ascii=False))
