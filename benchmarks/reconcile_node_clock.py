#!/usr/bin/env python3
"""Audit branch, Swiss frame/clock conventions and independent eclipse contacts.

Diagnostic only: does not change the SS epoch, rates, constants, or baseline.
"""
import argparse,ctypes,csv,json,logging,math
from datetime import datetime,timezone
from fractions import Fraction
from scipy.optimize import brentq
from eclipse_drift_1500 import Swiss,wrap,ss
from ss_accuracy import observational_intersections as obs
LOG=logging.getLogger('ss.node_clock_reconcile')

def pos(sw,t,body,flags):
    out=(ctypes.c_double*6)();err=ctypes.create_string_buffer(256)
    used=sw.lib.swe_calc_ut(t,body,flags,out,err)
    if used<0 or not used&2:raise RuntimeError(err.value.decode() or 'Swiss ephemeris file unavailable')
    return list(out),used

def delta_t(sw,t):
    sw.lib.swe_deltat_ex.argtypes=[ctypes.c_double,ctypes.c_int,ctypes.c_char_p]
    sw.lib.swe_deltat_ex.restype=ctypes.c_double
    err=ctypes.create_string_buffer(256);v=sw.lib.swe_deltat_ex(t,2,err)
    if not math.isfinite(v):raise ValueError('invalid delta T')
    return v*86400

def tt_consistency(sw,t,body):
    delta=delta_t(sw,t);out=(ctypes.c_double*6)();err=ctypes.create_string_buffer(256)
    fn=sw.lib.swe_calc
    fn.argtypes=[ctypes.c_double,ctypes.c_int,ctypes.c_int,ctypes.POINTER(ctypes.c_double),ctypes.c_char_p]
    fn.restype=ctypes.c_int
    ret=fn(t+delta/86400,body,2|64|65536,out,err)
    if ret<0 or not ret&2:raise ValueError('Swiss TT calculation failed')
    ut,_=pos(sw,t,body,2|64|65536)
    return wrap(out[0]-ut[0])*3600

def recent(ssrows):
    dates={(2025,3,14),(2025,9,7),(2026,3,3),(2026,8,28)}
    return [r for r in ssrows if (int(r['year']),int(r['month']),int(r['day'])) in dates]

def validated_recent(ssrows):
    """Require one event per target date and return calendar order.

    Input CSV order is not a trustworthy observation label. In particular,
    never associate Hays's 2025 contact report with whichever row came first.
    """
    rows=recent(ssrows)
    by_date={(int(r['year']),int(r['month']),int(r['day'])):r for r in rows}
    required={(2025,3,14),(2025,9,7),(2026,3,3),(2026,8,28)}
    if len(rows)!=len(required) or set(by_date)!=required:
        raise ValueError('one unique reference event is required for each of four dates')
    return [by_date[key] for key in sorted(required)]

def instant(sw,core,row):
    t=float(row['swiss_opposition_jd']);q=Fraction(str(t));p=core.reduced(q);moon=core.corrected(q,'Moon')['longitude_deg']
    trop=2|64; sid=trop|65536
    a,_=pos(sw,t,1,trop);b,_=pos(sw,t,10,trop);c,_=pos(sw,t,11,trop)
    sa,_=pos(sw,t,1,sid);sb,_=pos(sw,t,10,sid);sc,_=pos(sw,t,11,sid)
    invariant_mean=wrap((sa[0]-sb[0])-(a[0]-b[0]));invariant_true=wrap((sa[0]-sc[0])-(a[0]-c[0]))
    if max(abs(invariant_mean),abs(invariant_true))>1e-8:raise AssertionError('longitude-origin cancellation failed')
    obj={'date':f"{int(row['year']):04d}-{int(row['month']):02d}-{int(row['day']):02d}",'jd_ut':t,
       'ss_moon_minus_node_deg':wrap(moon-p['Rahu']), 'swiss_moon_minus_mean_node_deg':wrap(sa[0]-sb[0]),
       'swiss_moon_minus_true_node_deg':wrap(sa[0]-sc[0]),'ss_minus_swiss_mean_node_deg':wrap(p['Rahu']-sb[0]),
       'ss_minus_swiss_true_node_deg':wrap(p['Rahu']-sc[0]),'swiss_true_minus_mean_node_deg':wrap(sc[0]-sb[0]),
       'sidereal_tropical_mean_arc_difference_deg':invariant_mean,'sidereal_tropical_true_arc_difference_deg':invariant_true,
       'swiss_sidereal_minus_tropical_lat_arcmin':(sa[1]-a[1])*60,'swiss_delta_t_seconds':delta_t(sw,t),
       'swiss_tt_vs_ut_moon_longitude_arcsec':tt_consistency(sw,t,1)}
    LOG.debug('frame %s',json.dumps(obj));return obj

def crossing(sw,core,center):
    def lat(t):return pos(sw,t,1,2|64)[0][1]
    intervals=[];step=.125;x=center-2;prev=lat(x)
    while x<center+2:
        nx=x+step;v=lat(nx)
        if prev*v<0:
            root=brentq(lat,x,nx,xtol=1e-9);rise=lat(root+.01)-lat(root-.01)
            m,_=pos(sw,root,1,2|64);tr,_=pos(sw,root,11,2|64)
            intervals.append({'jd_ut':root,'branch':'ascending' if rise>0 else 'descending','swiss_moon_minus_true_node_deg':wrap(m[0]-tr[0]),'latitude_before_arcmin':lat(root-.01)*60,'latitude_after_arcmin':lat(root+.01)*60})
        x=nx;prev=v
    if len(intervals)!=1:raise ValueError('expected one Swiss latitude crossing near eclipse')
    LOG.debug('crossing %s',json.dumps(intervals[0]));return intervals[0]

def contact_check(row):
    mid=Fraction(row['ss_opposition_jd']);truth={'U1':'05:09:15','U2':'06:26:05','U3':'07:31:35','U4':'08:47:50'}
    obs_jd=2460748.5
    def seconds(s):
        h,m,z=map(int,s.split(':'));return h*3600+m*60+z
    res={}
    for mode in ('DERIVATIVE','SS_II_47_49'):
        v=ss.lunar_window_audit(str(mid),ss.AXIS,latitude_witness='UNVE_R94_DECLARED',manda_witness='UNVE_R94_DECLARED',motion_mode=mode)
        win=v['window']; outer=win['outer_contact_offsets_ghatika'];inner=win['inner_totality_offsets_ghatika']
        vals={'U1':outer[0] if len(outer)==2 else None,'U2':inner[0] if len(inner)==2 else None,'U3':inner[1] if len(inner)==2 else None,'U4':outer[1] if len(outer)==2 else None}
        comparisons={}
        for key,offset in vals.items():
            modeled=float(mid)+offset/60 if offset is not None else None
            observed=obs_jd+seconds(truth[key])/86400
            comparisons[key]={'reported_ut':truth[key],'ss_nominal_jd':modeled,'ss_minus_reported_minutes':None if modeled is None else (modeled-observed)*1440}
        res[mode]={'contacts':comparisons,'inner_contact_count':len(inner),'sampled_minimum_arcmin':win['minimum']['separation_arcmin'],'inner_threshold_arcmin':win['inner_threshold_arcmin'],'qualification':win['qualification']}
        LOG.info('contact mode=%s result=%s',mode,json.dumps(res[mode]))
    return res

def run(lib,ephe,events):
    sw=Swiss(lib,ephe);core=ss.Core('UNVE_R94_DECLARED',manda_witness='UNVE_R94_DECLARED')
    with open(events,newline='',encoding='utf8') as f:rows=validated_recent(list(csv.DictReader(f)))
    result={'events':[instant(sw,core,r) for r in rows],
      'crossings':[dict(date=f"{r['year']}-{int(r['month']):02d}-{int(r['day']):02d}",**crossing(sw,core,float(r['swiss_opposition_jd']))) for r in rows],
      'observation_2025':contact_check(next(r for r in rows if (int(r['year']),int(r['month']),int(r['day']))==(2025,3,14))),
      'observation_2026_august_approx_0400_ut':obs.lunar_shadow_series(['2461280.6666666666667'],ss.AXIS,witness='RANGANATHA_RECURRENCE',manda_witness='UNVE_R94_DECLARED')['instants'][0],
      'nominal_epoch_jd':str(ss.EPOCH),'nominal_epoch_longitude_offset_seconds':float((Fraction('588465.5')-ss.EPOCH)*86400),
      'epoch_convention':'Nominal epoch already subtracts 75°46′ / 360 from its declared base JD. Physical UT interpretation is not certified; do not apply the same shift twice.',
      'qualification':'Swiss tropical and sidereal test uses same ecliptic plane; common-zero cancellation does not establish physical SS ecliptic alignment. True node is osculating/model-derived, not a directly observed point. TT−UT is modeled ΔT, not UTC−UT1. Visual-contact clock and shadow-edge uncertainties are unstated. Source local minima are sampled; missing inner contacts are not proof of absence globally.',
      'ss_constants_changed':False,'baseline_changed':False,'ss_seeded_by_swiss':False}
    return result
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--library',required=True);p.add_argument('--ephe-dir',required=True);p.add_argument('--events',required=True);p.add_argument('--output',required=True);p.add_argument('--log',required=True);p.add_argument('--debug',action='store_true');a=p.parse_args();logging.basicConfig(filename=a.log,filemode='x',level=logging.DEBUG if a.debug else logging.INFO,format='%(asctime)s %(levelname)s %(message)s');r=run(a.library,a.ephe_dir,a.events);open(a.output,'w',encoding='utf8').write(json.dumps(r,indent=2,default=str));print(json.dumps(r,indent=2,default=str))
