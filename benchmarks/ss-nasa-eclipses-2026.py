#!/usr/bin/env python3
"""SS-only source-model trace versus NASA's 2026 eclipse catalogue.

NASA inputs are published *predictions*, not measured contacts. The source
clock is nominal. A solar envelope is a necessary bound, not an eclipse or
observer-visibility decision. No external ephemeris library is used.
"""
import argparse
import json
import logging
import math
from datetime import datetime,timedelta,timezone
from fractions import Fraction
from pathlib import Path
from scipy.optimize import brentq,minimize_scalar
from ss_accuracy import r94_workflows as r,eclipse_intersections as ei,diagnostics as diag
from ss_recovered import ss_source_eclipse_rules as iv
from ss_recovered.ss_geometry_disks import disks

LOG=logging.getLogger('ss.audit.nasa2026')
FIXTURES=Path(__file__).resolve().parents[1]/'research/ss-accuracy/NASA_ECLIPSE_2026_INPUT.json'


def julian(text):
    dt=datetime.fromisoformat(text)
    if dt.tzinfo is not None:
        dt=dt.astimezone(timezone.utc).replace(tzinfo=None)
    seconds=dt.hour*3600+dt.minute*60+dt.second
    return Fraction(dt.toordinal()*2+3442849,2)+Fraction(seconds,86400)+Fraction(dt.microsecond,86400000000)


def iso(j):
    # Absolute Gregorian labels; rounded to nearest second, no timezone model.
    ordinal=math.floor(float(j)-1721424.5)
    dt=datetime.fromordinal(ordinal)+timedelta(days=float(j)-1721424.5-ordinal)
    return (dt+timedelta(microseconds=500000)).isoformat(timespec='seconds')+'Z'


def point(core,t,kind):
    sun_state=core.corrected(t,'Sun');moon_state=core.corrected(t,'Moon')
    sun=sun_state['longitude_deg'];moon=moon_state['longitude_deg'];node=core.corrected(t,'Rahu')['longitude_deg']
    mean=core.reduced(t)
    dx=((moon-sun-(0 if kind=='SOLAR' else 180)+180)%360-180)*60
    beta=iv.lunar_latitude_for_core(core,moon,node)
    vs=core.speed(t,'Sun');vm=core.speed(t,'Moon')
    if not 0<vs<vm:raise ValueError('source motions must be positive and ordered')
    d=disks(vs/float(r.RATES['Sun']),vm/float(r.RATES['Moon']))
    md=d['moon_deg']*60;sd=d['sun_deg']*60;ud=d['umbra_deg']*60
    sep=math.hypot(dx,beta)
    out=dict(source_longitudinal_offset_arcmin=dx,source_lunar_latitude_arcmin=beta,
             source_center_separation_arcmin=sep,source_moon_diameter_arcmin=md,
             source_sun_mean_longitude_deg=mean['Sun'],source_sun_true_longitude_deg=sun,
             source_moon_mean_longitude_deg=mean['Moon'],source_moon_true_longitude_deg=moon,
             source_moon_mandocca_deg=moon_state['apsis_deg'],source_moon_manda_deg=moon_state['manda_deg'],
             source_lunar_node_deg=node,source_moon_minus_node_deg=(moon-node)%360)
    if kind=='LUNAR':
        out['source_umbra_diameter_arcmin']=ud
        out['source_planar_stage']=ei._lunar_classification(sep,md,ud).removesuffix('_AT_OPPOSITION')
    else:
        bound=(md+sd)/2+float((r.RATES['Moon']-r.RATES['Sun'])*60/15)
        out['source_necessary_bound_clearance_arcmin']=sep-bound
        out['source_necessary_bound_status']='EXCLUDED' if sep>bound else 'NOT_EXCLUDED'
    return out


def contact_roots(samples, values, margin):
    """Sign-changing brackets and exact sampled roots; off-grid tangencies may be missed."""
    if len(samples)!=len(values):raise ValueError('sample and value lengths differ')
    roots=[x for x,v in zip(samples,values) if v==0]
    roots.extend(brentq(margin,a,b,xtol=1e-9)
                 for a,b,x,y in zip(samples,samples[1:],values,values[1:]) if x*y<0)
    return sorted(roots)


def lunar_contacts(core,center):
    center=float(center)
    # Search ±4 h using 5-minute brackets; tangencies may not change sign.
    samples=[center+i/288 for i in range(-48,49)]
    def margin(x,inner):
        q=point(core,Fraction(str(x)),'LUNAR');m=q['source_moon_diameter_arcmin'];u=q['source_umbra_diameter_arcmin']
        if inner and u<m:return 1.0
        radius=(u-m if inner else u+m)/2
        return q['source_center_separation_arcmin']-radius
    out={}
    for inner,key in ((False,'outer_umbral'),(True,'inner_totality')):
        vals=[margin(v,inner) for v in samples]
        roots=contact_roots(samples,vals,lambda z:margin(z,inner))
        out[key]=[iso(v) for v in roots]
        if diag.LOG.isEnabledFor(logging.DEBUG):
            diag.event('eclipse.contact.search',logging.DEBUG,contact=key,
                       window_hours=8,sample_interval_minutes=5,roots=len(roots),
                       root_times_nominal_ut=out[key][:32],
                       root_residuals_arcmin=[margin(v,inner) for v in roots[:32]],
                       recorded_roots_truncated=len(roots)>32,
                       exact_zero_samples=sum(v==0 for v in vals),
                       exact_sample_roots_included=True,tangencies_may_be_missed=True)
    # Optimize an offset, not an absolute Julian date: scipy's relative
    # stopping tolerance otherwise scales with a ~2.46-million-day origin.
    optimum=minimize_scalar(lambda offset:point(core,Fraction(str(center+offset)),'LUNAR')['source_center_separation_arcmin'],
                            bounds=(-.125,.125),method='bounded',options={'xatol':1e-9})
    if not optimum.success:raise RuntimeError('source minimum search failed')
    out['minimum_source_center_separation_utc_nominal']=iso(center+optimum.x)
    diag.event('eclipse.contact.minimum',logging.DEBUG,jd_nominal=str(center+optimum.x),
               offset_minutes=optimum.x*1440,search_window_hours=6)
    return out


def run(events,manda):
    results=[]
    for e in events:
        maximum=julian(e['nasa_greatest_ut']);kind=e['kind']
        session=r.Session(str(maximum-1),str(maximum+1),'UNVE_R94_DECLARED',manda_witness=manda)
        phase=session.events('NEW_MOON' if kind=='SOLAR' else 'FULL_MOON')
        if phase['status']!='COMPUTED' or len(phase['events'])!=1:raise RuntimeError('unexpected phase count')
        center=phase['events'][0]['jd']; core=session.core
        row=dict(id=e['id'],kind=kind,nasa_type=e['nasa_type'],nasa_greatest_ut=e['nasa_greatest_ut']+'Z',
                 source_longitude_syzygy_utc_nominal=iso(center),
                 source_at_syzygy=point(core,center,kind),source_at_nasa_greatest=point(core,maximum,kind))
        if kind=='LUNAR':
            row['nasa_umbral_contacts_ut']=e['nasa_umbral_contacts_ut']
            row['source_lunar_contacts']=lunar_contacts(core,center)
        source=row['source_at_syzygy']
        diag.event('nasa.source_comparison',logging.DEBUG,event_id=e['id'],kind=kind,
                   nasa_type=e['nasa_type'],source_syzygy_nominal_ut=row['source_longitude_syzygy_utc_nominal'],
                   nasa_greatest_ut=row['nasa_greatest_ut'],
                   source_latitude_arcmin=source['source_lunar_latitude_arcmin'],
                   source_separation_arcmin=source['source_center_separation_arcmin'],
                   source_moon_diameter_arcmin=source['source_moon_diameter_arcmin'],
                   classification=source.get('source_planar_stage',source.get('source_necessary_bound_status')),
                   nasa_reference='PREDICTION_NOT_MEASUREMENT')
        diag.event('nasa.source_node_latitude',logging.DEBUG,event_id=e['id'],
                   node_deg=source['source_lunar_node_deg'],moon_deg=source['source_moon_true_longitude_deg'],
                   moon_minus_node_deg=source['source_moon_minus_node_deg'],
                   mandocca_deg=source['source_moon_mandocca_deg'],
                   manda_deg=source['source_moon_manda_deg'],latitude_arcmin=source['source_lunar_latitude_arcmin'])
        if kind=='LUNAR' and e['nasa_type']=='PARTIAL' and source['source_planar_stage']=='TOTAL_UMBRAL_OVERLAP':
            diag.event('nasa.reference_discrepancy',logging.DEBUG,event_id=e['id'],
                       category='TOTALITY_VS_PARTIAL_REFERENCE',
                       classification='MODEL_REFERENCE_DISAGREEMENT_NOT_PROVEN_BUG',
                       nasa_reference='PREDICTION_NOT_MEASUREMENT')
        if diag.LOG.isEnabledFor(logging.DEBUG):
            try:
                diag.event('eclipse.motion_and_disks',logging.DEBUG,event_id=e['id'],
                           sun_true_motion_deg_day=core.speed(center,'Sun'),
                           moon_true_motion_deg_day=core.speed(center,'Moon'),
                           sun_mean_motion_deg_day=float(r.RATES['Sun']),
                           moon_mean_motion_deg_day=float(r.RATES['Moon']),
                           moon_diameter_arcmin=source['source_moon_diameter_arcmin'],
                           umbra_diameter_arcmin=source.get('source_umbra_diameter_arcmin'),
                           latitude_arcmin=source['source_lunar_latitude_arcmin'])
            except Exception as exc:
                diag.event('eclipse.instrumentation_limit',logging.DEBUG,event_id=e['id'],error=type(exc).__name__)
        LOG.debug('event=%s source_syzygy=%s nasa_max=%s',e['id'],iso(center),e['nasa_greatest_ut'])
        results.append(row)
    return results


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--debug',action='store_true');args=parser.parse_args()
    logging.basicConfig(level=logging.DEBUG if args.debug else logging.WARNING)
    fixtures=json.loads(FIXTURES.read_text(encoding='utf8'))
    print(json.dumps(dict(status='NASA_CATALOG_COMPARISON',reference=fixtures['source'],reference_type='PREDICTED_NOT_MEASURED',
        qualification='Source nominal UTC labels; solar envelope is necessary only, not a global eclipse or visibility classification.',
        location_used=False,external_ephemeris_used=False,
        runs={'continuous_baseline':run(fixtures['events'],None),'jya_manda':run(fixtures['events'],'UNVE_R94_DECLARED')}),indent=2))

if __name__=='__main__':main()
