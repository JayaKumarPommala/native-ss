#!/usr/bin/env python3
"""Trace source-relative phase and rates against Swiss at the 2026 syzygies.

The reference is computed, not an observation. The source epoch and rates are
not adjusted. Debug logs go to stderr; JSON can be saved from stdout.
"""
import argparse
import json
import logging
import math
from datetime import datetime,timedelta
from fractions import Fraction
import swisseph as swe
from scipy.optimize import brentq
from ss_accuracy import exact, epoch_rules, source_rules, r94_workflows as r
from ss_recovered import ss_source_eclipse_rules as iv

LOG=logging.getLogger('ss.audit.motion_2026')

def stamp(j):
    y,m,d,h=swe.revjul(float(j))
    return (datetime(y,m,d)+timedelta(hours=h)).isoformat(timespec='seconds')+'Z'

def ref(j,kind,flags):
    out,used=swe.calc_ut(j,kind,flags)
    if not used&swe.FLG_SWIEPH:
        LOG.error('Swiss fallback denied body=%s jd=%.9f',kind,j)
        raise RuntimeError('Swiss files required; fallback forbidden')
    return out

def wrap(x):return (x+180)%360-180

def apparent_phase(core,t,target):
    """Conditional SS II.46 apparent-time control, not the baseline clock."""
    p=core.reduced(t);sun=core.corrected(t,'Sun');moon=core.corrected(t,'Moon')
    angle=p['Sun']-p['Sun.apsis']
    jy=(exact.sine_sample(str(angle),core.manda_witness)['jya'] if core.manda_witness
        else Fraction(str(math.sin(math.radians(angle))*exact.RADIUS)))
    # Signed solar bāhuphala in arcminutes, not its inverse-jyā arc.
    bahuphala=-jy*(14-abs(jy)/exact.RADIUS/3)/360
    s=source_rules.bhujantara(str(sun['longitude_deg']),str(core.speed(t,'Sun')*60),str(bahuphala))
    m=source_rules.bhujantara(str(moon['longitude_deg']),str(core.speed(t,'Moon')*60),str(bahuphala))
    return wrap(float(m['longitude_deg'])-float(s['longitude_deg'])-target),float(bahuphala)

def run(witness,flags):
    session=r.Session('2461041.5','2461406.5','UNVE_R94_DECLARED',manda_witness=witness);core=session.core
    rows=[]
    for typ,target in (('NEW_MOON',0),('FULL_MOON',180)):
        for event in session.events(typ)['events']:
            t=event['jd'];j=float(t);mean=core.reduced(t)
            src_sun=core.corrected(t,'Sun');src_moon=core.corrected(t,'Moon')
            s=ref(j,swe.SUN,flags);m=ref(j,swe.MOON,flags)
            mean_node=ref(j,swe.MEAN_NODE,flags);true_node=ref(j,swe.TRUE_NODE,flags)
            source_speed=core.speed(t,'Moon')-core.speed(t,'Sun')
            reference_speed=m[3]-s[3]
            def reference_phase(x):
                a=ref(x,swe.SUN,flags);b=ref(x,swe.MOON,flags)
                return wrap(b[0]-a[0])
            reference_fd=wrap(reference_phase(j+.002)-reference_phase(j-.002))/.004
            ref_phase=wrap(m[0]-s[0]-target)
            mean_relative=float(r.RATES['Moon']-r.RATES['Sun'])
            apparent0,bahu=apparent_phase(core,t,target)
            alt=brentq(lambda x:apparent_phase(core,Fraction(str(x)),target)[0],j-.2,j+.2,xtol=1e-9)
            row=dict(kind=typ,ss_utc_nominal=stamp(j),elapsed_kali_days=float(t-r.EPOCH),
                source_mean_moon_minus_sun_deg=wrap(mean['Moon']-mean['Sun']-target),
                source_solar_manda_deg=src_sun['manda_deg'],source_lunar_manda_deg=src_moon['manda_deg'],
                source_moon_mean_anomaly_deg=wrap(mean['Moon']-mean['Moon.apsis']),
                source_moon_minus_node_deg=wrap(src_moon['longitude_deg']-mean['Rahu']),
                reference_moon_minus_mean_node_deg=wrap(m[0]-mean_node[0]),
                reference_moon_minus_true_node_deg=wrap(m[0]-true_node[0]),
                source_latitude_arcmin=iv.lunar_latitude_for_core(core,src_moon['longitude_deg'],mean['Rahu']),
                reference_latitude_arcmin=m[1]*60,
                source_relative_manda_speed_deg_day=source_speed-mean_relative,
                source_relative_true_speed_deg_day=source_speed,
                reference_relative_true_speed_deg_day=reference_speed,
                reference_speed_finite_difference_deg_day=reference_fd,
                source_speed_short_step_deg_day=core.speed(t,'Moon',Fraction(1,1000))-core.speed(t,'Sun',Fraction(1,1000)),
                source_speed_long_step_deg_day=core.speed(t,'Moon',Fraction(1,250))-core.speed(t,'Sun',Fraction(1,250)),
                source_minus_reference_speed_arcmin_day=(source_speed-reference_speed)*60,
                reference_phase_at_source_event_arcmin=ref_phase*60,
                source_minus_reference_relative_phase_arcmin=-ref_phase*60,
                conditional_II46_solar_bahuphala_arcmin=bahu,
                conditional_II46_phase_at_source_root_arcmin=apparent0*60,
                conditional_II46_root_minus_source_minutes=(alt-j)*1440)
            LOG.debug('event=%s kind=%s source-minus-ref-phase=%.4f arcmin relative-speed-delta=%.4f arcmin/day ii46-conditional-shift=%.4f min',
                      row['ss_utc_nominal'],typ,row['source_minus_reference_relative_phase_arcmin'],
                      row['source_minus_reference_speed_arcmin_day'],row['conditional_II46_root_minus_source_minutes'])
            rows.append(row)
    rows.sort(key=lambda z:z['ss_utc_nominal']);pairs=[]
    for a,b in zip(rows,rows[1:]):
        # Their inputs lie inside one year and do not cross the wrap boundary.
        ta=datetime.fromisoformat(a['ss_utc_nominal'].removesuffix('Z'))
        tb=datetime.fromisoformat(b['ss_utc_nominal'].removesuffix('Z'))
        pairs.append(dict(first=a['ss_utc_nominal'],second=b['ss_utc_nominal'],
            elapsed_days=(tb-ta).total_seconds()/86400,
            source_minus_reference_phase_change_arcmin=b['source_minus_reference_relative_phase_arcmin']-a['source_minus_reference_relative_phase_arcmin']))
    return dict(witness=witness or 'CONTINUOUS',rows=rows,adjacent_phase_changes=pairs)

def main():
    p=argparse.ArgumentParser();p.add_argument('--ephe-path',required=True);p.add_argument('--debug',action='store_true');a=p.parse_args()
    logging.basicConfig(level=logging.DEBUG if a.debug else logging.WARNING)
    swe.set_ephe_path(a.ephe_path);flags=swe.FLG_SWIEPH|swe.FLG_TRUEPOS|swe.FLG_NONUT|swe.FLG_SPEED
    anchors=epoch_rules.epoch_anchors();c=r.Core();t=r.EPOCH
    out=dict(status='DIAGNOSTIC_NOT_CERTIFICATION',
        source='SS mean counts, nominal R94 axis and selected manda, no source changes',
        reference='Swiss true geocentric ecliptic-of-date, no nutation; same instants; computed not observed',
        qualification='Common longitude zero cancels; coordinate plane/time conventions remain distinct. Relative phase/speed cannot uniquely assign error to Sun or Moon. II.46 is a conditional apparent-time control, not a baseline correction.',
        kali=dict(jd_nominal=float(t),mean_sun_deg=float(anchors['kali_phases_deg']['SUN']),
                  mean_moon_deg=float(anchors['kali_phases_deg']['MOON']),
                  sun_apsis_deg=float(anchors['kali_phases_deg']['SUN_APSIS']),
                  moon_apsis_deg=float(anchors['kali_phases_deg']['MOON_APOGEE']),
                  moon_node_deg=float(anchors['kali_phases_deg']['MOON_NODE']),
                  corrected_sun_deg=c.corrected(t,'Sun')['longitude_deg'],
                  corrected_moon_deg=c.corrected(t,'Moon')['longitude_deg'],
                  source_mean_relative_speed_deg_day=float(r.RATES['Moon']-r.RATES['Sun'])),
        runs=[run(None,flags),run('UNVE_R94_DECLARED',flags)])
    print(json.dumps(out,indent=2))

if __name__=='__main__':main()
