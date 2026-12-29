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
from datetime import datetime,timedelta
from fractions import Fraction
from pathlib import Path
from scipy.optimize import brentq,minimize_scalar
from ss_accuracy import r94_workflows as r,eclipse_intersections as ei
from ss_recovered import ss_source_eclipse_rules as iv
from ss_recovered.ss_geometry_disks import disks

LOG=logging.getLogger('ss.audit.nasa2026')
FIXTURES=Path(__file__).resolve().parents[1]/'research/ss-accuracy/NASA_ECLIPSE_2026_INPUT.json'


def julian(text):
    dt=datetime.fromisoformat(text)
    seconds=dt.hour*3600+dt.minute*60+dt.second
    return Fraction(dt.toordinal()*2+3442849,2)+Fraction(seconds,86400)


def iso(j):
    # Absolute Gregorian labels; rounded to nearest second, no timezone model.
    ordinal=math.floor(float(j)-1721424.5)
    dt=datetime.fromordinal(ordinal)+timedelta(days=float(j)-1721424.5-ordinal)
    return (dt+timedelta(microseconds=500000)).isoformat(timespec='seconds')+'Z'


def point(core,t,kind):
    sun=core.corrected(t,'Sun')['longitude_deg'];moon=core.corrected(t,'Moon')['longitude_deg'];node=core.corrected(t,'Rahu')['longitude_deg']
    dx=((moon-sun-(0 if kind=='SOLAR' else 180)+180)%360-180)*60
    beta=iv.lunar_latitude_for_core(core,moon,node)
    vs=core.speed(t,'Sun');vm=core.speed(t,'Moon')
    if not 0<vs<vm:raise ValueError('source motions must be positive and ordered')
    d=disks(vs/float(r.RATES['Sun']),vm/float(r.RATES['Moon']))
    md=d['moon_deg']*60;sd=d['sun_deg']*60;ud=d['umbra_deg']*60
    sep=math.hypot(dx,beta)
    out=dict(source_longitudinal_offset_arcmin=dx,source_lunar_latitude_arcmin=beta,
             source_center_separation_arcmin=sep,source_moon_diameter_arcmin=md)
    if kind=='LUNAR':
        out['source_umbra_diameter_arcmin']=ud
        out['source_planar_stage']=ei._lunar_classification(sep,md,ud).removesuffix('_AT_OPPOSITION')
    else:
        bound=(md+sd)/2+float((r.RATES['Moon']-r.RATES['Sun'])*60/15)
        out['source_necessary_bound_clearance_arcmin']=sep-bound
        out['source_necessary_bound_status']='EXCLUDED' if sep>bound else 'NOT_EXCLUDED'
    return out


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
        roots=[brentq(lambda z:margin(z,inner),a,b,xtol=1e-9) for a,b,x,y in zip(samples,samples[1:],vals,vals[1:]) if x*y<0]
        out[key]=[iso(v) for v in roots]
    # Optimize an offset, not an absolute Julian date: scipy's relative
    # stopping tolerance otherwise scales with a ~2.46-million-day origin.
    optimum=minimize_scalar(lambda offset:point(core,Fraction(str(center+offset)),'LUNAR')['source_center_separation_arcmin'],
                            bounds=(-.125,.125),method='bounded',options={'xatol':1e-9})
    if not optimum.success:raise RuntimeError('source minimum search failed')
    out['minimum_source_center_separation_utc_nominal']=iso(center+optimum.x)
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
