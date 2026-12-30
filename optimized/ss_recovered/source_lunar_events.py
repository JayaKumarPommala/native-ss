"""Opt-in SS IV lunar source pipeline on unchanged native corrected states."""
import math
import logging
from fractions import Fraction as F
from . import ss_source_eclipse_rules as r
from .ss_source_parallax_rules import PROFILES
LOG = logging.getLogger('ss.eclipse.lunar')

QUALIFICATION = ('SS IV.1–17 umbral planar contact rules; inherited nominal lunar '
                 'latitude and true motions; no penumbra, site visibility, grazing '
                 'completeness or historical accuracy certification')

def source_lunar_eclipses(session, *, tolerance_ghatika=1e-7, max_iterations=96, window_days=1.,
                          motion_mode='DERIVATIVE', latitude_mode='RECOMPUTED'):
    if not math.isfinite(window_days) or not 0 < window_days <= 2:
        raise ValueError('source contact window must be positive and at most two days')
    r._iteration_control(tolerance_ghatika,max_iterations)
    if motion_mode not in ('DERIVATIVE','SS_II_47_49') or latitude_mode not in ('RECOMPUTED','SS_IV_FIXED_MOTION'):
        raise ValueError('unsupported lunar source motion or latitude mode')
    if session.e.profile not in PROFILES:
        return {'status':'UNKNOWN','events':[],'reason':'corrected SS profile required','qualification':QUALIFICATION}
    syzygies=session.events('FULL_MOON')
    if syzygies['status']!='COMPUTED':
        return {'status':'UNKNOWN','events':[],'reason':'full-moon stream unavailable','qualification':QUALIFICATION}
    c=session.e.native_core();w=F(str(window_days));out=[];unresolved=[];skipped=[]
    if motion_mode=='SS_II_47_49' and (not callable(getattr(c,'traditional_speed',None)) or getattr(c,'manda_witness',None) is None):
        raise ValueError('traditional luminary motion requires a supported core and explicit manda jyā witness')
    for z in syzygies['events']:
        mid=z['jd']
        if mid-w<session.lo or mid+w>session.hi:
            unresolved.append({'syzygy':mid,'reason':'incomplete source-contact window'});continue
        if motion_mode=='SS_II_47_49':
            s,m=(c.traditional_speed(mid,b) for b in ('Sun','Moon'))
        else:
            s,m=(c.speed(mid,b) for b in ('Sun','Moon'))
        sm,mm=(float(c.kernel.laws[b].rate/3600) for b in ('Sun','Moon'))
        if min(s,m,sm,mm)<=0 or m<=s:
            unresolved.append({'syzygy':mid,'reason':'positive direct and relative motion required'});continue
        ds=r.corrected_diameter(r.solar_diameter(),s,sm)
        dm=r.corrected_diameter(r.lunar_diameter(),m,mm)/r.YOJANA_PER_ARCMIN
        sh=r.shadow_diameter(ds,m,mm)
        if sh['status']!='COMPUTED':
            unresolved.append({'syzygy':mid,'reason':'positive source umbra unavailable','shadow':sh});continue
        if latitude_mode=='SS_IV_FIXED_MOTION':
            moon=c.corrected(mid,'Moon')['longitude_deg'];node=c.corrected(mid,'Rahu')['longitude_deg']
            retrograde=-c.speed(mid,'Rahu')
            witness=getattr(c,'latitude_witness',None)
            if witness is None and getattr(getattr(c,'engine',None),'profile',None)=='SS_RECEIVED_JYA':
                witness='V4_DECLARED'
            fixed=r.linear_motion_latitude(moon,node,m,retrograde,witness=witness)
            def lat(h):return fixed(h) if abs(F(str(h))/60)<=w else None
        else:
            def lat(h):
                dt=F(str(h))/60
                if abs(dt)>w:return None
                t=mid+dt
                return r.lunar_latitude_for_core(c,c.corrected(t,'Moon')['longitude_deg'],
                                              c.corrected(t,'Rahu')['longitude_deg'])
        beta=lat(0)
        mag=r.magnitude(dm,sh['diameter_arcmin'],beta)
        LOG.debug('syzygy=%s motion=%s latitude_mode=%s solar_rate=%s lunar_rate=%s beta=%s moon_diameter=%s shadow_diameter=%s classification=%s',
                  mid,motion_mode,latitude_mode,s,m,beta,dm,sh['diameter_arcmin'],mag['classification'])
        if mag['classification']=='none':
            skipped.append({'syzygy':mid,'latitude_arcmin':beta,'magnitude':mag});continue
        rel=(m-s)*60
        d=r.refine_durations(dm,sh['diameter_arcmin'],rel,lat,tolerance_ghatika=tolerance_ghatika,max_iterations=max_iterations)
        contacts=r.contact_times(mid,d)
        result={'kind':'lunar','syzygy':mid,'classification':mag['classification'],
                'middle_latitude_arcmin':beta,'moon_diameter_arcmin':dm,'shadow':sh,
                'relative_arcmin_per_day':rel,'magnitude':mag,'durations':d,'contacts':contacts,
                'status':contacts['status'],'classification_basis':'IV.10–11 at syzygy'}
        if motion_mode!='DERIVATIVE' or latitude_mode!='RECOMPUTED':
            result['source_readings']={'motion':motion_mode,'latitude':latitude_mode}
        if result['status']!='COMPUTED':unresolved.append(result)
        if contacts.get('external_first') is not None and contacts.get('external_last') is not None:out.append(result)
    return {'status':'PARTIAL' if unresolved else 'COMPUTED','events':out,
            'unresolved':unresolved,'no_overlap_at_syzygy':skipped,'qualification':QUALIFICATION}
