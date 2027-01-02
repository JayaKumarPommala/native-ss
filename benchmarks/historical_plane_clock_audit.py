#!/usr/bin/env python3
"""Audit plane conventions and whether one clock translation fits contacts.

Measurements are independent inputs, Swiss is a comparison, and hypothetical
clock translations are never applied to SS. UT/UTC realization remains assumed.
"""
import argparse,ctypes,json,logging,math
from fractions import Fraction
from eclipse_drift_1500 import Swiss,wrap,ss
from reconcile_node_clock import pos,contact_check
LOG=logging.getLogger('ss.history.clock_plane')

def uniform_clock_interval(samples):
    """Each row has observed minus predicted and a supplied ± bound, minutes."""
    if not samples:raise ValueError('nonempty contact samples required')
    lows=[]; highs=[]
    for x in samples:
        offset=float(x['observed_minus_modeled_minutes']);error=float(x['tolerance_minutes'])
        if not math.isfinite(offset) or not math.isfinite(error) or error<0:raise ValueError('finite offsets and nonnegative bounds required')
        lows.append(offset-error);highs.append(offset+error)
    lo=max(lows);hi=min(highs)
    return {'status':'OVERLAP' if lo<=hi else 'DISJOINT','intersection_minutes':[lo,hi] if lo<=hi else None,'gap_minutes':max(0.,lo-hi)}

def eq_halfwidth_required(samples):
    if not samples:raise ValueError('nonempty contacts required')
    offsets=[float(s['observed_minus_modeled_minutes']) for s in samples]
    if not all(math.isfinite(x) for x in offsets):raise ValueError('finite offsets required')
    return (max(offsets)-min(offsets))/2

def plane_sample(sw,year):
    t=sw.julday(year)+80
    flags_date=2|64;flags_j2000=flags_date|32
    sun_d,_=pos(sw,t,0,flags_date);moon_d,_=pos(sw,t,1,flags_date);node_d,_=pos(sw,t,10,flags_date)
    sun_j,_=pos(sw,t,0,flags_j2000);moon_j,_=pos(sw,t,1,flags_j2000);node_j,_=pos(sw,t,10,flags_j2000)
    d=wrap(moon_d[0]-node_d[0]);j=wrap(moon_j[0]-node_j[0])
    return dict(year=year,jd_ut=t,sun_lat_of_date_arcmin=sun_d[1]*60,sun_lat_j2000_arcmin=sun_j[1]*60,
      moon_lat_of_date_arcmin=moon_d[1]*60,moon_lat_j2000_arcmin=moon_j[1]*60,
      moon_minus_mean_node_of_date_deg=d,moon_minus_mean_node_j2000_deg=j,
      moon_node_arc_j2000_minus_date_deg=wrap(j-d),qualification='Swiss frame choices only; neither is asserted to be the historical SS plane.')

def moon_2019(sw):
    from datetime import datetime,timezone
    d=datetime(2019,1,21,4,41,38,90000,tzinfo=timezone.utc)
    t=2440587.5+d.timestamp()/86400
    x,_=pos(sw,t,1,2|32|64|2048)
    # J2000 apparent equatorial (Swiss returns RA in degrees); source fit RA is hours.
    observed_ra_deg=8.16674*15; observed_dec=20.43615
    return dict(ut='2019-01-21T04:41:38.09',jd_ut=t,observed_derived_ra_hours=8.16674,observed_derived_dec_deg=observed_dec,
      swiss_j2000_ra_hours=x[0]/15,swiss_j2000_dec_deg=x[1],
      swiss_minus_fit_ra_coordinate_arcsec=wrap(x[0]-observed_ra_deg)*3600,
      swiss_minus_fit_dec_arcsec=(x[1]-observed_dec)*3600,
      qualification='Image-derived Moon-centre fit; source does not provide full covariance or a complete apparent-place comparison. Not a direct node, time offset, or historical SS-plane measurement.')

def run(library,ephe,events):
    sw=Swiss(library,ephe)
    from csv import DictReader
    with open(events,encoding='utf8',newline='') as f:
        rows=[r for r in DictReader(f) if (r['year'],r['month'],r['day'])==('2025','3','14')]
    if len(rows)!=1:raise ValueError('exactly one 2025-03-14 row needed')
    check=contact_check(rows[0]); modes={}
    for mode,v in check.items():
        c=v['contacts'];u1=-c['U1']['ss_minus_reported_minutes'];u4=-c['U4']['ss_minus_reported_minutes']
        if c['U2']['ss_nominal_jd'] is not None or c['U3']['ss_nominal_jd'] is not None:raise ValueError('expected missing sampled inner contacts')
        # Separate timing discrepancies, not an applied fitting operation.
        samples=[{'contact':'U1','observed_minus_modeled_minutes':u1,'tolerance_minutes':0},
                 {'contact':'U4','observed_minus_modeled_minutes':u4,'tolerance_minutes':0}]
        half=eq_halfwidth_required(samples)
        modes[mode]={'required_shift_U1_minutes':u1,'required_shift_U4_minutes':u4,
          'difference_minutes':u4-u1,'source_minus_observed_duration_minutes':u1-u4,
          'minimum_equal_residual_allowance_minutes':half,
          'zero_tolerance_overlap':uniform_clock_interval(samples),
          'halfwidth_is_actual_uncertainty':False,'inner_contacts_detected':v['inner_contact_count'],
          'min_source_separation_arcmin':v['sampled_minimum_arcmin'],'inner_threshold_arcmin':v['inner_threshold_arcmin']}
        LOG.info('contact feasibility %s %s',mode,json.dumps(modes[mode]))
    planes=[plane_sample(sw,y) for y in (1500,1600,1700,1800,1900,2000,2026)]
    for row in planes:LOG.debug('plane comparison %s',json.dumps(row))
    return {'modes':modes,'plane_samples':planes,'independent_2019_lunar_fit':moon_2019(sw),
      'ss_constants_changed':False,'baseline_changed':False,'ss_seeded_by_swiss':False,
      'limitations':'Clock intervals are numerical consistency checks, not inferred observational uncertainties or promoted corrections. Eclipse visual timing and shadow-edge uncertainty unknown. Swiss ecliptic-of-date/J2000 examples do not authenticate the SS plane. The 2019 position is an image-derived fit with incomplete covariance. A clock translation cannot produce an inner contact absent in the same fixed modeled window.'}
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--library',required=True);p.add_argument('--ephe-dir',required=True);p.add_argument('--events',required=True);p.add_argument('--output',required=True);p.add_argument('--log',required=True);p.add_argument('--debug',action='store_true');a=p.parse_args();logging.basicConfig(filename=a.log,filemode='x',level=logging.DEBUG if a.debug else logging.INFO,format='%(asctime)s %(levelname)s %(message)s');result=run(a.library,a.ephe_dir,a.events);open(a.output,'w',encoding='utf8').write(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
