#!/usr/bin/env python3
"""Reproducible stage trace for two historical lunar eclipses.

Source states and constants unchanged. Swiss and published catalog radii are
comparators; the latter use modern physical shadow models and are not measured
SS inputs. The two models' own opposition instants are intentionally distinct.
"""
import argparse,csv,json,logging,math
from fractions import Fraction
from eclipse_drift_1500 import Swiss,wrap,ss,source_geo,swiss_position,disks
from eclipse_contact_component_audit import case
from ss_accuracy import lunar_off_syzygy as off
LOG=logging.getLogger('ss.eclipse.two_event_trace')

PUBLISHED={'1981-07-17':{'catalog':'EclipseWise DE405 / Danjon','maximum_ut':'04:46:48.2','moon_radius_arcmin':15+13.5/60,'umbra_radius_arcmin':.6807*60,'u1_ut':'03:25:14.4','u4_ut':'06:08:29.0','u1_u4_minutes':163+14.6/60},
           '2025-03-14':{'catalog':'EclipseWise DE430 / Herald-Sinnott','maximum_ut':'06:58:44.5','moon_radius_arcmin':14+52.8/60,'umbra_radius_arcmin':.6570*60,'u1_ut':'05:09:22.6','u4_ut':'08:48:18.5'}}

def source_at(core,t):
    separation,beta,phase,p,moon,sun=source_geo(core,t);q=Fraction(str(t));vs=core.speed(q,'Sun');vm=core.speed(q,'Moon')
    d=disks(vs/float(ss.RATES['Sun']),vm/float(ss.RATES['Moon']))
    return dict(latitude_arcmin=beta,longitudinal_offset_arcmin=phase*60,separation_arcmin=separation,
      node_deg=p['Rahu'],moon_apsis_deg=p['Moon.apsis'],moon_manda_deg=moon['manda_deg'],sun_manda_deg=sun['manda_deg'],
      sun_daily_deg=vs,moon_daily_deg=vm,moon_radius_arcmin=d['moon_deg']*30,umbra_radius_arcmin=d['umbra_deg']*30)

def fixed_geometry_duration(outer,inner,beta,rate_arcmin_day):
    """IV.12 fixed-latitude chord illustration, not moving-latitude contacts."""
    if not all(math.isfinite(x) for x in (outer,inner,beta,rate_arcmin_day)) or outer<=0 or rate_arcmin_day<=0 or inner>outer:
        raise ValueError('finite radii and positive relative speed required')
    def duration(radius):
        radicand=radius*radius-beta*beta
        return None if radicand<0 else 2*math.sqrt(radicand)/rate_arcmin_day*1440
    return {'outer_minutes':duration(outer),'inner_minutes':duration(inner) if inner>=0 else None}

def trace(sw,core,row,date):
    tref=float(row['swiss_opposition_jd']);tsrc=float(row['ss_opposition_jd']);tmax=float(row['swiss_maximum_jd'])
    atsource=source_at(core,tsrc);atreference=source_at(core,tref);atmax=source_at(core,tmax)
    _,rbeta=swiss_position(sw,tref,1)
    # A single-alignment sensitivity, using the published IV.12 fixed latitude
    # chord. It is NOT the changing-latitude source window or an observed fit.
    outer=atsource['moon_radius_arcmin']+atsource['umbra_radius_arcmin'];inner=atsource['umbra_radius_arcmin']-atsource['moon_radius_arcmin']
    v=(atsource['moon_daily_deg']-atsource['sun_daily_deg'])*60
    original=fixed_geometry_duration(outer,inner,atsource['latitude_arcmin'],v)
    ref_fixed=fixed_geometry_duration(outer,inner,rbeta*60,v)
    diag=case(sw,core,tmax,date+' reference maximum','TOTAL' if date.startswith('2025') else 'U1')
    cat=PUBLISHED[date]
    windows={}
    for mode in ('DERIVATIVE','SS_II_47_49'):
        w=off.lunar_off_syzygy_window(str(tsrc),ss.AXIS,latitude_witness='UNVE_R94_DECLARED',
               manda_witness='UNVE_R94_DECLARED',motion_mode=mode)
        roots=w['window']['outer_contact_offsets_ghatika']
        windows[mode]={'classification':w['classification'],
          'opposition_sep_arcmin':w['window']['opposition_separation_arcmin'],
          'outer_threshold_arcmin':w['window']['outer_threshold_arcmin'],
          'minimum':w['window']['minimum'], 'outer_offsets_ghatika':roots,
          'outer_duration_minutes':(roots[-1]-roots[0])*24 if len(roots)==2 else None,
          'inner_offsets_ghatika':w['window']['inner_totality_offsets_ghatika'],
          'qualification':w['qualification']}
    return dict(date=date,swiss_type=row['swiss_type'],ss_source_type=row['ss_type'],ss_opposition_jd=tsrc,swiss_opposition_jd=tref,
      ss_minus_swiss_opposition_minutes=(tsrc-tref)*1440,
      source_at_source_opposition=atsource,source_at_swiss_opposition=atreference,
      swiss_latitude_at_swiss_opposition_arcmin=rbeta*60,
      own_opposition_latitude_difference_arcmin=atsource['latitude_arcmin']-rbeta*60,
      reference_maximum_jd=tmax,source_at_reference_maximum=atmax,reference_maximum_component_diagnostic=diag,
      source_window_motions=windows,published_catalog=cat,source_minus_published_umbra_radius_arcmin=atmax['umbra_radius_arcmin']-cat['umbra_radius_arcmin'],
      source_minus_published_moon_radius_arcmin=atmax['moon_radius_arcmin']-cat['moon_radius_arcmin'],
      iv12_original_fixed_latitude_duration=original,iv12_reference_latitude_counterfactual=ref_fixed,
      qualification='Different-opposition latitude comparison and reference substitutions are conditional diagnostics, not observations or inputs to SS. Published shadow is a modeled reference with its own atmospheric convention.')

def run(lib,ephe,csvpath):
    sw=Swiss(lib,ephe);core=ss.Core('UNVE_R94_DECLARED',manda_witness='UNVE_R94_DECLARED')
    wanted={'1981-07-17','2025-03-14'}
    matches={}
    with open(csvpath,newline='',encoding='utf8') as f:
        for row in csv.DictReader(f):
            date=f"{int(row['year']):04d}-{int(row['month']):02d}-{int(row['day']):02d}"
            if date in wanted:
                if date in matches:raise ValueError('duplicate reference event date: '+date)
                matches[date]=row
    if set(matches)!=wanted:raise ValueError('both reference event dates required')
    out=[trace(sw,core,matches[d],d) for d in sorted(wanted)]
    for a in out:LOG.info('event=%s phase_min=%+.4f own_opposition_lat_diff=%+.4f umbra_radius_diff=%+.4f',a['date'],a['ss_minus_swiss_opposition_minutes'],a['own_opposition_latitude_difference_arcmin'],a['source_minus_published_umbra_radius_arcmin'])
    return {'events':out,'ss_constants_changed':False,'baseline_changed':False,'ss_seeded_by_swiss':False,
      'sources':{'1981_photo':'https://www.rasc.ca/sites/default/files/publications/nn-1981-12.pdf','1981_catalog':'https://www.eclipsewise.com/lunar/LEprime/1901-2000/LE1981Jul17Pprime.html','2025_observation':'https://alpo-astronomy.org/content/Eclipse/Reports/2026-08-28/ALPO_Lunar_Eclipse_Report_Robert_H_Hays_Jr_2025-03-14.pdf','2025_catalog':'https://eclipsewise.com/lunar/LEprime/2001-2100/LE2025Mar14Tprime.html'},
      'limitations':'1981 photograph has no exact exposure time in caption; 2025 visual timings lack uncertainty. Source nominal clock=UT and frame alignment are assumptions. Published radii are calculated, not measured. Fixed-latitude chord counterfactual is not a prediction or implemented correction; moving latitude and timing effects remain.'}
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--library',required=True);p.add_argument('--ephe-dir',required=True);p.add_argument('--events',required=True);p.add_argument('--output',required=True);p.add_argument('--log',required=True);p.add_argument('--debug',action='store_true');a=p.parse_args();logging.basicConfig(filename=a.log,filemode='x',level=logging.DEBUG if a.debug else logging.INFO,format='%(asctime)s %(levelname)s %(message)s');result=run(a.library,a.ephe_dir,a.events);open(a.output,'w',encoding='utf8').write(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
