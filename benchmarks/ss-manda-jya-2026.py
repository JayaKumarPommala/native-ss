#!/usr/bin/env python3
"""Compare opt-in tabular manda and a labeled commentary hypothesis, no observer.

Requires pyswisseph and Swiss planetary/lunar files. Predictions are not
observations; the conditional node correction is research, not engine policy.
"""
import argparse
import json
import math
from datetime import datetime, timedelta
from fractions import Fraction
from scipy.optimize import brentq
import swisseph as swe
from ss_accuracy import exact, r94_workflows as r
from ss_recovered import ss_source_eclipse_rules as iv
from ss_recovered.ss_geometry_disks import disks

AXIS='UNVE_R94_DECLARED'
DATES={(2,17):('SOLAR','annular'),(3,3):('LUNAR','total'),
       (3,19):('SOLAR','none'),(8,12):('SOLAR','total'),
       (8,28):('LUNAR','partial'),(9,11):('SOLAR','none')}

class FractionalNodeCore(r.Core):
    """Sensitivity perturbation only; NOT the source short-yuga correction."""
    def reduced(self,t):
        p=dict(super().reduced(t))
        years=Fraction(2160000)+(t-r.EPOCH)*exact.MY/exact.CIVIL
        p['Rahu']=(p['Rahu']-float((years/1200)%360))%360
        return p


def jd(dt):
    return swe.julday(dt.year,dt.month,dt.day,dt.hour+dt.minute/60+dt.second/3600)


def utc(j):
    y,m,d,h=swe.revjul(j)
    return (datetime(y,m,d)+timedelta(hours=h)).isoformat(timespec='seconds')+'Z'


def swiss(j,flags,body):
    value,used=swe.calc_ut(j,body,flags)
    if not used & swe.FLG_SWIEPH:
        raise RuntimeError('Swiss backend fallback; ephemeris files required')
    return value


def source_point(core,t,typ):
    p=core.reduced(t);sun=core.corrected(t,'Sun')['longitude_deg']; moon=core.corrected(t,'Moon')['longitude_deg']; node=core.corrected(t,'Rahu')['longitude_deg']
    target=0 if typ=='SOLAR' else 180
    dx=((moon-sun-target+180)%360-180)*60
    beta=iv.lunar_latitude_for_core(core,moon,node)
    dd=disks(core.speed(t,'Sun')/float(r.RATES['Sun']),core.speed(t,'Moon')/float(r.RATES['Moon']))
    return dict(dx_arcmin=dx,beta_arcmin=beta,moon_diameter=dd['moon_deg']*60,umbra_diameter=dd['umbra_deg']*60,
                mean_sun_deg=p['Sun'],mean_moon_deg=p['Moon'])


def contact_roots(core,j):
    def delta(t,inner):
        x=source_point(core,Fraction(str(t)),'LUNAR')
        limit=(x['umbra_diameter']+(-1 if inner else 1)*x['moon_diameter'])/2
        return math.hypot(x['dx_arcmin'],x['beta_arcmin'])-limit
    samples=[j+(i-180)/1440 for i in range(361)]
    output={}
    for inner in (False,True):
        vals=[delta(t,inner) for t in samples]
        roots=[brentq(lambda t:delta(t,inner),a,b,xtol=1e-9) for a,b,va,vb in zip(samples,samples[1:],vals,vals[1:]) if va*vb<0]
        output['inner_totality' if inner else 'outer_partial']=[utc(z) for z in roots]
    return output


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--ephe-path',required=True);args=parser.parse_args()
    swe.set_ephe_path(args.ephe_path);flags=swe.FLG_SWIEPH|swe.FLG_TRUEPOS|swe.FLG_NONUT
    variants={}
    for label,table,candidate in [('baseline_continuous',None,False),('jya_manda','UNVE_R94_DECLARED',False),('jya_manda_non_source_node_perturbation','UNVE_R94_DECLARED',True)]:
        rows=[]
        for (month,day),(typ,nasa) in DATES.items():
            lo=jd(datetime(2026,month,day)-timedelta(days=1)); hi=jd(datetime(2026,month,day)+timedelta(days=2))
            ses=r.Session(str(lo),str(hi),AXIS,manda_witness=table)
            events=ses.events('NEW_MOON' if typ=='SOLAR' else 'FULL_MOON')['events']
            matching=[v for v in events if swe.revjul(float(v['jd']))[1:3]==(month,day)]
            if len(matching)!=1:raise RuntimeError('unexpected syzygy ownership')
            t=matching[0]['jd']; core=FractionalNodeCore(AXIS,manda_witness=table) if candidate else ses.core
            point=source_point(core,t,typ); sun=swiss(float(t),flags,swe.SUN);moon=swiss(float(t),flags,swe.MOON)
            row=dict(date=f'2026-{month:02d}-{day:02d}',kind=typ,nasa_catalog=nasa,
                     ss_syzygy_utc_nominal=utc(float(t)),ss_lunar_latitude_arcmin=point['beta_arcmin'],
                     swiss_lunar_latitude_arcmin=moon[1]*60,
                     swiss_relative_phase_from_ss_target_deg=((moon[0]-sun[0]-(0 if typ=='SOLAR' else 180)+180)%360-180))
            if typ=='LUNAR':row['model_contact_roots']=contact_roots(core,float(t))
            rows.append(row)
        variants[label]=rows
    print(json.dumps(dict(status='RESEARCH_COMPARISON_NOT_CERTIFICATION',swiss='SWIEPH true geocentric, no nutation',
                          commentary_hypothesis='Extra retrograde perturbation only; exact SS counts already contain the short-yuga fractional remainder; applying it again is not source-validated.',
                          notes='No observer locations; no SS constants changed. Contact roots are sampled model calculations, not measured times.',variants=variants),indent=2))

if __name__=='__main__':main()
