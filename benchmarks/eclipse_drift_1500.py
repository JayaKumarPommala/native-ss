#!/usr/bin/env python3
"""Continuous Swiss lunar-eclipse catalog versus unanchored SS 1500–2026.

Swiss predicts the catalog; it does not initialize the SS model. The SS clock
is nominal and is compared numerically to UT by hypothesis. All times of
maximum use the models' respective geometries, not observed contact times.
"""
import argparse, csv, ctypes, json, logging, math, statistics
from fractions import Fraction
from scipy.optimize import brentq, minimize_scalar
from ss_accuracy import r94_workflows as ss
from ss_recovered import ss_source_eclipse_rules as iv
from ss_recovered.ss_geometry_disks import disks

FLAGS=2|64|65536  # SWIEPH, NONUT, SIDEREAL

def wrap(x): return (x+180)%360-180

class Swiss:
    def __init__(self,library,ephe):
        self.lib=ctypes.CDLL(str(library))
        self.lib.swe_version.argtypes=[ctypes.c_char_p]
        b=ctypes.create_string_buffer(256);self.lib.swe_version(b)
        self.version=b.value.decode()
        if self.version!='2.10.03':raise ValueError('comparison requires Swiss version 2.10.03')
        self.lib.swe_set_ephe_path.argtypes=[ctypes.c_char_p]
        self.lib.swe_set_ephe_path(str(ephe).encode())
        self.lib.swe_set_sid_mode.argtypes=[ctypes.c_int,ctypes.c_double,ctypes.c_double]
        self.lib.swe_set_sid_mode(1,0.,0.)  # Lahiri
        self.lib.swe_calc_ut.argtypes=[ctypes.c_double,ctypes.c_int,ctypes.c_int,ctypes.POINTER(ctypes.c_double),ctypes.c_char_p]
        self.lib.swe_calc_ut.restype=ctypes.c_int
        self.lib.swe_julday.argtypes=[ctypes.c_int,ctypes.c_int,ctypes.c_int,ctypes.c_double,ctypes.c_int]
        self.lib.swe_julday.restype=ctypes.c_double
    def julday(self,y):return self.lib.swe_julday(y,1,1,0,1)
    def calc(self,t,body):
        out=(ctypes.c_double*6)();err=ctypes.create_string_buffer(256)
        flags=self.lib.swe_calc_ut(float(t),body,FLAGS,out,err)
        if flags<0 or not flags&2 or not flags&65536:raise RuntimeError('Swiss file-backed sidereal result unavailable: '+err.value.decode(errors='replace'))
        return out[0]
    def opposition(self,t):return wrap(self.calc(t,1)-self.calc(t,0)-180)


LOG = logging.getLogger('ss.eclipse_drift_1500')

def swiss_eclipses(sw, start, end):
    fn=sw.lib.swe_lun_eclipse_when
    fn.argtypes=[ctypes.c_double,ctypes.c_int,ctypes.c_int,ctypes.POINTER(ctypes.c_double),ctypes.c_int,ctypes.c_char_p]
    fn.restype=ctypes.c_int
    t=start
    while True:
        out=(ctypes.c_double*10)();error=ctypes.create_string_buffer(256)
        typ=fn(t,2,0,out,0,error)
        if typ < 0: raise RuntimeError(error.value.decode())
        maximum=out[0]
        if maximum<=t: raise RuntimeError('non-increasing Swiss eclipse sequence')
        if maximum>=end: break
        yield maximum, ('total' if typ&4 else 'partial' if typ&16 else 'penumbral' if typ&64 else 'unknown')
        t=maximum+0.1

def swiss_position(sw,t,body):
    out=(ctypes.c_double*6)();error=ctypes.create_string_buffer(256)
    flags=sw.lib.swe_calc_ut(t,body,2|64|65536,out,error)
    if flags<0 or not flags&2 or not flags&65536: raise RuntimeError('Swiss data not available: '+error.value.decode())
    return out[0],out[1]

def jd_year(sw,t):
    year=ctypes.c_int();month=ctypes.c_int();day=ctypes.c_int();hour=ctypes.c_double()
    sw.lib.swe_revjul.argtypes=[ctypes.c_double,ctypes.c_int,ctypes.POINTER(ctypes.c_int),ctypes.POINTER(ctypes.c_int),ctypes.POINTER(ctypes.c_int),ctypes.POINTER(ctypes.c_double)]
    sw.lib.swe_revjul(t,1,ctypes.byref(year),ctypes.byref(month),ctypes.byref(day),ctypes.byref(hour))
    return year.value,month.value,day.value,hour.value

def source_geo(core,t):
    q=Fraction(str(t)); sun=core.corrected(q,'Sun'); moon=core.corrected(q,'Moon');p=core.reduced(q)
    phase=wrap(moon['longitude_deg']-sun['longitude_deg']-180)
    beta=float(iv.lunar_latitude_for_core(core,moon['longitude_deg'],p['Rahu']))
    return math.hypot(phase*60,beta),beta,phase,p,moon,sun

def run(library,ephe,out_csv,out_json):
    sw=Swiss(library,ephe); core=ss.Core('UNVE_R94_DECLARED',manda_witness='UNVE_R94_DECLARED')
    start,end=sw.julday(1500),sw.julday(2027)
    rows=[]
    for maxjd,typ in swiss_eclipses(sw,start,end):
        def refphase(t):return sw.opposition(t)
        refopp=brentq(refphase,maxjd-1,maxjd+1,xtol=1e-9)
        def sourcephase(t):return source_geo(core,t)[2]
        ssopp=brentq(sourcephase,refopp-2,refopp+2,xtol=1e-9)
        minim=minimize_scalar(lambda t:source_geo(core,t)[0],bounds=(ssopp-0.3,ssopp+0.3),method='bounded',options={'xatol':1e-7})
        if not minim.success:raise RuntimeError('source minimum failed')
        sep,beta,phase,p,moon,sun=source_geo(core,minim.x)
        q=Fraction(str(minim.x));vs=core.speed(q,'Sun');vm=core.speed(q,'Moon')
        d=disks(vs/float(ss.RATES['Sun']),vm/float(ss.RATES['Moon']))
        inner=(d['umbra_deg']-d['moon_deg'])*30;outer=(d['umbra_deg']+d['moon_deg'])*30
        stype='total' if inner>=0 and sep<=inner else 'partial' if sep<=outer else 'no_umbral_overlap'
        at_ref=source_geo(core,refopp)
        swmoon,swlat=swiss_position(sw,refopp,1)
        year,month,day,hour=jd_year(sw,maxjd)
        row=dict(year=year,month=month,day=day,hour_utc=round(hour,7),swiss_maximum_jd=maxjd,swiss_type=typ,
                 swiss_opposition_jd=refopp,ss_opposition_jd=ssopp,opposition_difference_minutes=(ssopp-refopp)*1440,
                 ss_minimum_jd=minim.x,minimum_minus_swiss_max_minutes=(minim.x-maxjd)*1440,
                 ss_type=stype,ss_separation_arcmin=sep,ss_umbra_outer_arcmin=outer,ss_totality_inner_arcmin=inner,
                 ss_latitude_at_reference_opposition_arcmin=at_ref[1],swiss_latitude_at_reference_opposition_arcmin=swlat*60,
                 latitude_difference_arcmin=at_ref[1]-swlat*60,
                 node_difference_deg=wrap(at_ref[3]['Rahu']-sw.calc(refopp,10)),
                 mandocca_minus_swiss_mean_apogee_deg=wrap(at_ref[3]['Moon.apsis']-sw.calc(refopp,12)),
                 lunar_manda_deg=at_ref[4]['manda_deg'],solar_manda_deg=at_ref[5]['manda_deg'])
        rows.append(row)
        LOG.debug('year=%d ref=%s ss=%s opp_min=%+.4f max_min=%+.4f beta_diff=%+.4f node_diff=%+.4f',year,typ,stype,row['opposition_difference_minutes'],row['minimum_minus_swiss_max_minutes'],row['latitude_difference_arcmin'],row['node_difference_deg'])
    if not rows:raise ValueError('no eclipses found')
    with open(out_csv,'w',encoding='utf8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
    groups=[]
    for lo,hi in [(1500,1599),(1600,1699),(1700,1799),(1800,1899),(1900,1999),(2000,2026)]:
        a=[x for x in rows if lo<=x['year']<=hi]; umb=[x for x in a if x['swiss_type'] in ('partial','total')]
        avg=lambda k:statistics.fmean(x[k] for x in a)
        groups.append(dict(years=f'{lo}–{hi}',n=len(a),mean_opp_min=avg('opposition_difference_minutes'),
              median_opp_min=statistics.median(x['opposition_difference_minutes'] for x in a),
              mean_abs_opp_min=statistics.fmean(abs(x['opposition_difference_minutes']) for x in a),
              mean_node_deg=avg('node_difference_deg'),mean_apsis_deg=avg('mandocca_minus_swiss_mean_apogee_deg'),
              mean_abs_lat_arcmin=statistics.fmean(abs(x['latitude_difference_arcmin']) for x in a),
              swiss_umbral=len(umb), ss_detected_umbral=sum(x['ss_type']!='no_umbral_overlap' for x in umb),
              swiss_total=sum(x['swiss_type']=='total' for x in a), ss_total_matches=sum(x['swiss_type']=='total' and x['ss_type']=='total' for x in a),
              ss_total_on_swiss_partial=sum(x['swiss_type']=='partial' and x['ss_type']=='total' for x in a)))
    summary={'interval':'1500-01-01 through 2026-12-31 (proleptic Gregorian dates)','reference':'Swiss Ephemeris 2.10.03, file-backed SWIEPH lunar eclipse catalog','root_axis':'SS nominal JD numerically compared to UT by hypothesis','ss_witness':'UNVE_R94_DECLARED for manda and latitude','ss_constants_changed':False,'ss_seeded_by_swiss':False,'baseline_changed':False,'event_count':len(rows),'century_groups':groups,
      'limitations':'Swiss eclipse catalog is reconstructed, not an observational archive. Reference-selected eclipses only: no complete false-positive search. Penumbral classification unsupported by source screen. SS minima use planar geometry within ±0.3 day of opposition; sampled bounded optimizer does not prove absence of additional extrema. Solar eclipses and observer visibility are outside this run. Apparent-plane and clock equivalence are assumptions. Historical UT and shadow assumptions uncertain.'}
    with open(out_json,'w',encoding='utf8') as f:json.dump(summary,f,indent=2,ensure_ascii=False)
    LOG.info('complete n=%d',len(rows));return summary

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--library',required=True);p.add_argument('--ephe-dir',required=True);p.add_argument('--csv',required=True);p.add_argument('--json',required=True);p.add_argument('--log',required=True);p.add_argument('--debug',action='store_true');a=p.parse_args()
    logging.basicConfig(filename=a.log,filemode='x',level=logging.DEBUG if a.debug else logging.INFO,format='%(asctime)s %(levelname)s %(message)s')
    print(json.dumps(run(a.library,a.ephe_dir,a.csv,a.json),ensure_ascii=False))
