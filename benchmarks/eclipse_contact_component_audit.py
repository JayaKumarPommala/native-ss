#!/usr/bin/env python3
"""Same-instant eclipse contact diagnostics, not an observation initializer.

Reference position substitutions are explicitly counterfactual; SS constants,
source states, baseline and source shadow calculation remain unchanged.
"""
import argparse,csv,json,logging,math
from fractions import Fraction
from eclipse_drift_1500 import Swiss,wrap,ss,source_geo,swiss_position
from ss_recovered.ss_geometry_disks import disks
LOG=logging.getLogger('ss.eclipse.contact_component_audit')

def separation(x,y):
    if not math.isfinite(x) or not math.isfinite(y):raise ValueError('finite components required')
    return math.hypot(x,y)

def split_separation(source_x,source_y,ref_x,ref_y):
    """Order-averaged source minus reference geometry; no tolerance or fit."""
    g00=separation(source_x,source_y);g10=separation(ref_x,source_y)
    g01=separation(source_x,ref_y);g11=separation(ref_x,ref_y)
    phase=((g00-g10)+(g01-g11))/2
    latitude=((g00-g01)+(g10-g11))/2
    if abs((phase+latitude)-(g00-g11))>1e-8:raise ArithmeticError('component identity failed')
    return {'source_separation_arcmin':g00,'phase_replaced_separation_arcmin':g10,
      'latitude_replaced_separation_arcmin':g01,'reference_separation_arcmin':g11,
      'phase_component_arcmin':phase,'latitude_component_arcmin':latitude,
      'source_minus_reference_arcmin':g00-g11}

def sky(sw,t):
    a,al=swiss_position(sw,t,0);b,bl=swiss_position(sw,t,1)
    return wrap(b-a-180)*60,(bl+al)*60

def case(sw,core,time_jd,label,contact):
    sep,beta,phase,p,moon,sun=source_geo(core,time_jd);q=Fraction(str(time_jd))
    vs=core.speed(q,'Sun');vm=core.speed(q,'Moon');d=disks(vs/float(ss.RATES['Sun']),vm/float(ss.RATES['Moon']))
    inner=(d['umbra_deg']-d['moon_deg'])*30;outer=(d['umbra_deg']+d['moon_deg'])*30
    rx,ry=sky(sw,time_jd);out=split_separation(phase*60,beta,rx,ry)
    if abs(out['source_separation_arcmin']-sep)>1e-8:raise ArithmeticError('source geometry inconsistency')
    threshold=inner if contact in ('U2','U3','TOTAL') else outer
    out.update(label=label,contact=contact,jd_ut=time_jd,source_longitudinal_offset_arcmin=phase*60,
      source_latitude_arcmin=beta,reference_longitudinal_offset_arcmin=rx,reference_latitude_relative_shadow_arcmin=ry,
      source_moon_diameter_arcmin=d['moon_deg']*60,source_umbra_diameter_arcmin=d['umbra_deg']*60,
      relevant_threshold_arcmin=threshold,source_margin_arcmin=sep-threshold,
      reference_geometry_source_threshold_margin_arcmin=out['reference_separation_arcmin']-threshold,
      qualification='Reference coordinates substituted only as diagnostics; physical reference-plane/time equivalence unproved. Planar distance and source threshold, not an independent shadow measurement.')
    LOG.info('contact %s',json.dumps(out));return out

def jd_clock(base,text):
    h,m,s=map(int,text.split(':'));return base+(h*3600+m*60+s)/86400

def run(lib,ephe):
    sw=Swiss(lib,ephe);core=ss.Core('UNVE_R94_DECLARED',manda_witness='UNVE_R94_DECLARED')
    times=[('2025-03-14 U1','U1','05:09:15'),('2025-03-14 U2','U2','06:26:05'),
           ('2025-03-14 U3','U3','07:31:35'),('2025-03-14 U4','U4','08:47:50')]
    cases=[case(sw,core,jd_clock(2460748.5,t),label,c) for label,c,t in times]
    cases.append(case(sw,core,2461280.5+4/24,'2026-08-28 approx 04:00 UT','TOTAL'))
    return {'cases':cases,'observations':{'2025_source':'https://alpo-astronomy.org/content/Eclipse/Reports/2026-08-28/ALPO_Lunar_Eclipse_Report_Robert_H_Hays_Jr_2025-03-14.pdf','2025_uncertainty':'Observer clock, visual contact and atmospheric shadow-edge bounds not specified.',
      '2026_source':'https://www.oasi.org.uk/archive/observations/20260828_LE/20260828_LE.php','2026_uncertainty':'Image captured around 04:00 UT; exact time uncertainty unavailable.'},
      'ss_constants_changed':False,'baseline_changed':False,'ss_seeded_by_swiss':False,
      'limitations':'One observer with no timing uncertainty; reference ephemeris outputs are not measurements. Two coordinate-component substitutions use the same source shadow threshold; they cannot uniquely isolate a shadow-model error. Source nominal JD numerically treated as UT and common ecliptic plane hypothesized, not established. Projection planar and ignores full topocentric/atmospheric/limb effects. Counterfactual component magnitudes depend on geometric interaction.'}
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--library',required=True);p.add_argument('--ephe-dir',required=True);p.add_argument('--output',required=True);p.add_argument('--log',required=True);p.add_argument('--debug',action='store_true');a=p.parse_args();logging.basicConfig(filename=a.log,filemode='x',level=logging.DEBUG if a.debug else logging.INFO,format='%(asctime)s %(levelname)s %(message)s');r=run(a.library,a.ephe_dir);open(a.output,'w',encoding='utf8').write(json.dumps(r,indent=2));print(json.dumps(r,indent=2))
