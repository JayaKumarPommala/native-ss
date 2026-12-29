"""R92: explicit SS chapter V rule bindings, separate from R91 scalar contacts.

The received V.1, 3–12 meridian reading and alternate commentator/geometric
reading remain distinct. Source V.13 reuses IV.12–15 for latitude-only
half-durations. V.14–17 then separately iterates longitudinal parallax,
anchored at true tithyanta ± the frozen latitude-only half-duration.
No double-coupled refinement, sky observations or fitted parameters.
"""
import math
from fractions import Fraction as F
from . import classical_parallax as cp

QUALIFICATION='SS V.13–17 two-stage half-duration iteration; nominal native geometry; no visibility, grazing-completeness or observational certification'
PROFILES=('SS_RECEIVED_CONTINUOUS','SS_RECEIVED_JYA','SS_SMOOTH_JYA','SS_HISTORICAL_BIJA')
def _reply(**kw):return {'status':'COMPUTED',**kw}
def _finite(*values):
    if not all(math.isfinite(x) for x in values):raise ValueError('finite scalar inputs required')
def _unit(x):
    _finite(x)
    if abs(x)>1+1e-12:raise ValueError('normalized sine outside [-1,1]')
    return max(-1.,min(1.,x))
def _tol(x):
    _finite(x)
    if x<=0:raise ValueError('positive tolerance required')
    return x
def _options(tolerance_seconds,max_iterations,window_days):
    _tol(tolerance_seconds);_finite(window_days)
    if type(max_iterations) is not int or not 1<=max_iterations<=10000 or not 0<window_days<=1:
        raise ValueError('bounded iteration count and (0,1] day window required')

def zero_longitude(sun_deg,meridian_deg,*,tolerance_deg=1e-12):
    """P01: textual sufficient condition, not a converse."""
    _finite(sun_deg,meridian_deg);_tol(tolerance_deg)
    distance=cp._wrap(sun_deg-meridian_deg);yes=abs(distance)<=tolerance_deg
    return _reply(applicable=yes,longitude_interval_deg=distance,expected_lambana_ghatika=0. if yes else None)

def zero_latitude(latitude_deg,meridian_declination_deg,*,tolerance_deg=1e-12):
    """P02: textual sufficient condition, using signed latitude/declination."""
    _finite(latitude_deg,meridian_declination_deg);_tol(tolerance_deg)
    if not all(-90<=p<=90 for p in (latitude_deg,meridian_declination_deg)):raise ValueError('invalid latitude or declination')
    d=meridian_declination_deg-latitude_deg;yes=abs(d)<=tolerance_deg
    return _reply(applicable=yes,meridian_latitude_difference_deg=d,expected_avanati_deg=0. if yes else None)

def orient_sine(lagna_deg,latitude_deg,obliquity_deg=24.):
    """P03 V.3, unit-radius orient-sine u."""
    _finite(lagna_deg,latitude_deg,obliquity_deg)
    if not -90<=latitude_deg<=90 or not 0<=obliquity_deg<90:raise ValueError('invalid observer geometry')
    denominator=cp._cos(latitude_deg)
    if abs(denominator)<1e-14:return cp._unknown('orient-sine undefined at pole')
    u=cp._sin(lagna_deg)*cp._sin(obliquity_deg)/denominator
    if abs(u)>1+1e-12:return cp._unknown('lagna does not define valid orient-sine')
    return _reply(orient_sine=_unit(u))

def meridian_sine(lst_deg,latitude_deg,obliquity_deg=24.):
    """P04 V.4–5; upper meridian crossing ecliptic longitude solved via RA."""
    _finite(lst_deg,latitude_deg,obliquity_deg)
    if not -90<=latitude_deg<=90 or not 0<=obliquity_deg<90:raise ValueError('invalid observer geometry')
    l=cp._atan2(cp._sin(lst_deg),cp._cos(obliquity_deg)*cp._cos(lst_deg))%360
    d=cp._asin(cp._sin(obliquity_deg)*cp._sin(l))
    return _reply(meridian_tropical_deg=l,meridian_declination_deg=d,meridian_sine_signed=cp._sin(d-latitude_deg))

def drkksepa(meridian_sine_signed,orient_sine_value,*,variant='MERIDIAN_TEXT',zenith_ecliptic_sine=None):
    """P05 V.5–6, and V.7 shortcut; geometric option needs explicit z."""
    m,u=_unit(meridian_sine_signed),_unit(orient_sine_value)
    if variant=='MERIDIAN_TEXT':k=m*math.sqrt(max(0.,1-u*u))
    elif variant=='MERIDIAN_SHORTCUT':k=m
    elif variant=='NONAGESIMAL_GEOMETRIC':
        if zenith_ecliptic_sine is None:return cp._unknown('geometric variant needs zenith ecliptic sine')
        k=-_unit(zenith_ecliptic_sine)
    else:raise ValueError('unknown source variant')
    return _reply(drkksepa_signed=k,variant=variant)

def drggati(drkksepa_signed):
    """P06 V.6–7, normalized cosine of ecliptic zenith distance."""
    k=_unit(drkksepa_signed)
    return _reply(drggati=math.sqrt(max(0.,1-k*k)))

def lambana(sun_deg,reference_deg,drggati_value):
    """P07 V.7–8 signed longitude parallax in ghatis, and V.9 time polarity."""
    _finite(sun_deg,reference_deg,drggati_value)
    if not 0<=drggati_value<=1+1e-12:raise ValueError('invalid drggati')
    g=min(1.,drggati_value);delta=cp._wrap(sun_deg-reference_deg)
    L=4*g*cp._sin(delta)
    return _reply(lambana_ghatika_signed=L,time_shift_days=-L/60,interval_deg=delta,
                  normalized_divisor=None if g==0 else .25/g,
                  divisor_status='INFINITE_LIMIT' if g==0 else 'FINITE')

def avanati(drkksepa_signed,mean_relative_rate_deg_day,*,latitude_rule='MEAN_MOTION'):
    """P09 V.10–11 with explicit 3 source coefficient options."""
    k=_unit(drkksepa_signed);_finite(mean_relative_rate_deg_day)
    if mean_relative_rate_deg_day<=0:raise ValueError('positive mean relative motion required')
    cp._options('MERIDIAN_TEXT',latitude_rule)
    scale={'MEAN_MOTION':mean_relative_rate_deg_day/15,'DIVIDE_70':3438/70/60,'MULTIPLY_49':49/60}[latitude_rule]
    return _reply(avanati_deg=k*scale,latitude_rule=latitude_rule)

def apparent_lunar_latitude(true_latitude_deg,avanati_deg):
    """P10 V.12, signed add (same direction) or subtract (opposite)."""
    _finite(true_latitude_deg,avanati_deg)
    return _reply(apparent_latitude_deg=true_latitude_deg+avanati_deg)

def eclipse_with_apparent_latitude(sun_radius_deg,moon_radius_deg,apparent_latitude_deg,true_relative_rate_deg_day):
    """P11 V.13 / IV.10–13 initial middle and half-duration geometry.
    Source does not give a distinct annular rule (record as partial+flag).
    """
    a,b,beta,v=sun_radius_deg,moon_radius_deg,apparent_latitude_deg,true_relative_rate_deg_day
    _finite(a,b,beta,v)
    if min(a,b,v)<=0:raise ValueError('positive radii and true relative daily motion required')
    latitude=abs(beta);sumr=a+b;diffr=b-a
    obscuration=max(0.,sumr-latitude)
    def half(radius):
        delta=radius*radius-latitude*latitude
        return math.sqrt(max(0.,delta))/v if delta>=0 else None
    external=half(sumr);total=half(diffr) if diffr>0 else None
    state='NONE_AT_CONJUNCTION' if external is None else 'GRAZING_UNRESOLVED' if external==0 else 'TOTAL_CANDIDATE' if total is not None and total>0 else 'PARTIAL_CANDIDATE'
    return _reply(candidate=state,apparent_latitude_deg=beta,sun_radius_deg=a,moon_radius_deg=b,
                  relative_rate_deg_day=v,obscuration_chord_deg=obscuration,
                  covered_diameter_deg=min(2*a,obscuration),
                  external_initial_half_days=external,total_initial_half_days=total,
                  annular_geometry_not_source_classification=(a>b and latitude<a-b))

def longitude_half_adjustment(side,half_days,middle_shift_days,contact_shift_days):
    """V.15–17 signed half-duration correction. side=-1 contact, +1 separation.
    Opposite-sign parallax corrections give a sum for east→west passage.
    Reverse crossing conflicts with the unconditional verse-17 addition:
    return UNKNOWN rather than silently violating either text or anchor.
    """
    if side not in (-1,1):raise ValueError('side ±1 required')
    _finite(half_days,middle_shift_days,contact_shift_days)
    if half_days<0:raise ValueError('nonnegative half duration required')
    diff=side*(contact_shift_days-middle_shift_days)
    opposite=middle_shift_days*contact_shift_days<0
    if opposite and diff<0:return cp._unknown('reverse hemisphere crossing: source sum conflicts with signed anchor',signed_correction_days=diff)
    rule='SS_V17_OPPOSITE_HEMISPHERES_SUM' if opposite else 'SS_V15_16_SIGNED_DIFFERENCE'
    if half_days+diff<0:return cp._unknown('longitude correction moves contact across conjunction')
    return _reply(rule=rule,corrected_half_days=half_days+diff,signed_correction_days=diff)

def _frozen_context(core,conj):
    from .ss_geometry_disks import disks
    t=conj['apparent_conjunction_jd'];vs=core.speed(t,'Sun');vm=core.speed(t,'Moon');vn=core.speed(t,'Rahu')
    if not all(map(math.isfinite,(vs,vm,vn))) or min(vs,vm,vm-vs)<=0:return cp._unknown('positive true luminary and relative motion required')
    ds=disks(vs/float(core.kernel.laws['Sun'].rate/3600),vm/float(core.kernel.laws['Moon'].rate/3600))
    moon=core.corrected(t,'Moon')['longitude_deg'];node=core.corrected(t,'Rahu')['longitude_deg']
    return _reply(middle=t,true_middle=conj['true_conjunction_jd'],moon=moon,node=node,moon_rate=vm,node_rate=vn,true_relative_rate=vm-vs,
                  sun_radius=ds['sun_deg']/2,moon_radius=ds['moon_deg']/2)

def _latitude_half(core,observer,ctx,initial,side,radius,*,opts,tolerance_seconds,max_iterations,window_days):
    """V.13 referencing IV.14–15. Apply fixed daily-motion increments to
    Moon/node for latitude, re-evaluate parallax at current candidate.
    Moon latitude amplitude follows inherited R91 proxy.
    """
    mid=ctx['middle'];v=ctx['true_relative_rate'];h=initial;tol=tolerance_seconds/86400
    def evaluate(hours):
        if not 0<=hours<=window_days:return cp._unknown('latitude-only half-duration outside bounded window')
        t=mid+cp._q(side*hours)
        if abs(float(t-ctx['true_middle']))>window_days:return cp._unknown('latitude phase outside true conjunction window')
        p=cp.parallax(core,t,observer,**opts)
        if p['status']!='COMPUTED':return p
        phase=(ctx['moon']-ctx['node'])+side*hours*(ctx['moon_rate']-ctx['node_rate'])
        from .ss_source_eclipse_rules import lunar_latitude_for_core
        beta=lunar_latitude_for_core(core,phase,0)/60+p['avanati_deg']
        z=radius*radius-beta*beta
        if z<0:return cp._unknown('latitude-only iteration leaves contact triangle',apparent_latitude_deg=beta)
        return _reply(half_days=math.sqrt(z)/v,apparent_latitude_deg=beta)
    for i in range(1,max_iterations+1):
        p=evaluate(h)
        if p['status']!='COMPUTED':return {**p,'stage':'latitude','iterations':i}
        current=p['half_days']
        if abs(current-h)<=tol:
            check=evaluate(current)
            if check['status']!='COMPUTED':return {**check,'stage':'latitude','iterations':i}
            residual=abs(current-check['half_days'])*86400
            if residual<=tolerance_seconds:
                if current<=0:return cp._unknown('grazing latitude-only half-duration',stage='latitude',iterations=i)
                return _reply(stage='latitude',half_days=current,iterations=i,residual_seconds=residual,
                              candidate_jd=mid+cp._q(side*current),apparent_latitude_deg=check['apparent_latitude_deg'])
        h=current
    return cp._unknown('latitude-only half-duration did not converge',stage='latitude',iterations=max_iterations)

def _longitude_half(core,observer,conj,half,side,*,opts,tolerance_seconds,max_iterations,window_days):
    """V.14–17. Recompute parallax at each candidate, never shift previous
    candidate cumulatively. Anchor = original geocentric tithyanta ± frozen h.
    """
    mid=conj['true_conjunction_jd'];m=conj['apparent_conjunction_jd'];middle_shift=float(m-mid)
    h=half['half_days'];anchor=mid+cp._q(side*h);t=anchor;tol=tolerance_seconds/86400
    for i in range(1,max_iterations+1):
        if abs(float(t-mid))>window_days:return cp._unknown('longitude iteration outside bounded window',stage='longitude',iterations=i)
        p=cp.parallax(core,t,observer,**opts)
        if p['status']!='COMPUTED':return {**p,'stage':'longitude','iterations':i}
        updated=anchor+cp._q(p['time_shift_days'])
        if abs(float(updated-mid))>window_days:return cp._unknown('longitude iteration outside bounded window',stage='longitude',iterations=i)
        if abs(float(updated-t))<=tol:
            check=cp.parallax(core,updated,observer,**opts)
            if check['status']!='COMPUTED':return {**check,'stage':'longitude','iterations':i}
            residual=abs(float(updated-anchor)-check['time_shift_days'])*86400
            if residual<=tolerance_seconds:
                # Use actual converged shift (within residual tolerance) for
                # exact anchor reconstruction; retain checked model shift.
                shift=float(updated-anchor)
                adjusted=longitude_half_adjustment(side,h,middle_shift,shift)
                if adjusted['status']!='COMPUTED':return {**adjusted,'stage':'longitude','iterations':i}
                return _reply(stage='longitude',jd=updated,geocentric_anchor_jd=anchor,
                              contact_shift_days=shift,middle_shift_days=middle_shift,
                              checked_time_shift_days=check['time_shift_days'],side=side,
                              iterations=i,residual_seconds=residual,latitude_stage=half,adjustment=adjusted)
        t=updated
    return cp._unknown('longitude half-duration did not converge',stage='longitude',iterations=max_iterations)

def source_contacts(core,mid,observer,*,variant='MERIDIAN_TEXT',latitude_rule='MEAN_MOTION',tolerance_seconds=.001,max_iterations=96,window_days=1.):
    """Execute V.8–17 source-based contact algorithm for one true new-moon.
    Geometry is fixed-duration formula at middle with independent IV.14–15
    daily motion latitude corrections and V.14–17 time shifts for each side.
    """
    _options(tolerance_seconds,max_iterations,window_days);cp._options(variant,latitude_rule)
    mid=cp._q(mid);opts=dict(variant=variant,latitude_rule=latitude_rule)
    c=cp.conjunction(core,mid,observer,**opts,tolerance_seconds=tolerance_seconds,max_iterations=max_iterations)
    if c['status']!='COMPUTED':return {**c,'contacts':{},'visibility_status':'UNKNOWN'}
    if abs(float(c['apparent_conjunction_jd']-mid))>window_days:return cp._unknown('apparent middle outside bounded window',contacts={},conjunction=c,visibility_status='UNKNOWN')
    ctx=_frozen_context(core,c)
    if ctx['status']!='COMPUTED':return {**ctx,'conjunction':c,'contacts':{},'visibility_status':'UNKNOWN'}
    initial=eclipse_with_apparent_latitude(ctx['sun_radius'],ctx['moon_radius'],c['parallax']['apparent_latitude_deg'],ctx['true_relative_rate'])
    base={'variant':variant,'latitude_rule':latitude_rule,'syzygy':mid,
          'apparent_conjunction_jd':c['apparent_conjunction_jd'],'conjunction':c,
          'middle_conditions':initial,'visibility_status':'UNKNOWN','qualification':QUALIFICATION}
    if initial['candidate']=='NONE_AT_CONJUNCTION':
        return _reply(**base,classification='NONE_AT_CONJUNCTION',contacts={},details={})
    if initial['candidate']=='GRAZING_UNRESOLVED':
        return cp._unknown('grazing at middle; contact iteration not certified',**base,contacts={},details={})
    contacts={};details={};unresolved=[]
    levels=[('external',initial['external_initial_half_days'],ctx['sun_radius']+ctx['moon_radius'])]
    if initial['candidate']=='TOTAL_CANDIDATE':levels.append(('total',initial['total_initial_half_days'],ctx['moon_radius']-ctx['sun_radius']))
    elif initial['total_initial_half_days']==0:unresolved.append({'level':'total','reason':'grazing total at middle'})
    for name,first,radius in levels:
        ds=[]
        for side in (-1,1):
            p=_latitude_half(core,observer,ctx,first,side,radius,opts=opts,tolerance_seconds=tolerance_seconds,max_iterations=max_iterations,window_days=window_days)
            if p['status']=='COMPUTED':
                p=_longitude_half(core,observer,c,p,side,opts=opts,tolerance_seconds=tolerance_seconds,max_iterations=max_iterations,window_days=window_days)
            if p['status']!='COMPUTED':unresolved.append({'level':name,'side':side,**p})
            ds.append(p)
        details[name]=ds
        if all(x['status']=='COMPUTED' for x in ds):
            l,r=(x['jd'] for x in ds)
            if l<c['apparent_conjunction_jd']<r:contacts[name]=[l,r]
            else:unresolved.append({'level':name,'reason':'contact order around middle inconsistent'})
        if name=='external' and 'external' not in contacts:break
    if 'total' in contacts and not (contacts['external'][0]<=contacts['total'][0]<contacts['total'][1]<=contacts['external'][1]):
        del contacts['total'];unresolved.append({'level':'total','reason':'total contacts not contained in external'})
    classification='UNKNOWN' if 'external' not in contacts or unresolved else 'total' if 'total' in contacts else 'partial'
    return {'status':'PARTIAL' if unresolved else 'COMPUTED',**base, 'contacts':contacts,'details':details,
            'classification':classification,'unresolved':unresolved}

def source_external_contacts(core,mid,observer,**options):
    """P12 V.14–17 external contact result with complete audit trail."""
    return source_contacts(core,mid,observer,**options)

def source_total_contacts(core,mid,observer,**options):
    """P13 V.17 uses same signed iteration for total-obscuration half-times.
    Non-total events or unclosed total contacts are distinct statuses.
    """
    r=source_contacts(core,mid,observer,**options)
    if r['status']!='COMPUTED':return r
    return {**r,'total_applicable':'total' in r['contacts']}

def source_solar_eclipses(session,observer=None,**options):
    """Separate bounded source-contact series, never invokes R91 tangent-plane track."""
    if session.e.profile not in PROFILES or observer is None or observer.model not in ('SS_NOMINAL','SS_NATIVE_PARALLAX'):
        return cp._unknown('corrected SS profile and explicit SS observer required',events=[])
    w=options.get('window_days',1.)
    _options(options.get('tolerance_seconds',.001),options.get('max_iterations',96),w)
    cp._options(options.get('variant','MERIDIAN_TEXT'),options.get('latitude_rule','MEAN_MOTION'))
    syzygies=session.events('NEW_MOON')
    if syzygies['status']!='COMPUTED':return cp._unknown('new-moon stream unavailable',events=[])
    out=[];missing=[];skipped=[]
    for z in syzygies['events']:
        mid=z['jd']
        if mid-cp._q(w)<session.lo or mid+cp._q(w)>session.hi:
            missing.append({'syzygy':mid,'reason':'incomplete source-contact window'});continue
        r=source_contacts(session.e.native_core(),mid,observer,**options)
        if r['status']!='COMPUTED':missing.append(r)
        if r.get('classification')=='NONE_AT_CONJUNCTION':skipped.append(mid)
        elif 'external' in r.get('contacts',{}):out.append({'kind':'solar',**r})
    reverse=session.start>session.end
    return {'status':'PARTIAL' if missing else 'COMPUTED','events':sorted(out,key=lambda x:x['syzygy'],reverse=reverse),
            'unresolved':missing,'no_overlap_at_conjunction':skipped,'qualification':QUALIFICATION}

# Every frozen ID has an executable function for its source rule; registry
# names remain independent from existing R91 state-derived IDs.
SOURCE_RULES={
    'SS-P01':zero_longitude,'SS-P02':zero_latitude,'SS-P03':orient_sine,
    'SS-P04':meridian_sine,'SS-P05':drkksepa,'SS-P06':drggati,
    'SS-P07':lambana,'SS-P08':cp.conjunction,'SS-P09':avanati,
    'SS-P10':apparent_lunar_latitude,'SS-P11':eclipse_with_apparent_latitude,
    'SS-P12':source_external_contacts,'SS-P13':source_total_contacts,
}
VERSE_GROUPS=dict(zip(SOURCE_RULES,('V.1','V.1–2','V.3','V.4–5','V.5–6','V.6–7','V.7–8','V.9','V.10–11','V.12','V.13','V.14–17','V.17')))
def source_rule(rule_id,*args,**kwargs):
    return SOURCE_RULES[rule_id](*args,**kwargs)

def rule_trace(core,mid,observer,**options):
    """Single source-contact execution plus trace of all thirteen frozen
    IDs. Geometry rule trace is evaluated at apparent conjunction when
    available; literal zero-condition checks use meridian even in a
    geometrically reconstructed nonagesimal variant.
    """
    r=source_contacts(core,mid,observer,**options)
    c=r.get('conjunction',r)
    t=c.get('apparent_conjunction_jd',cp._q(mid))
    v=options.get('variant','MERIDIAN_TEXT');lat_rule=options.get('latitude_rule','MEAN_MOTION')
    p=cp.parallax(core,t,observer,variant=v,latitude_rule=lat_rule)
    results={k:cp._unknown('dependency unavailable') for k in SOURCE_RULES}
    if p['status']=='COMPUTED':
        sun=core.corrected(t,'Sun')['longitude_deg']+core.ayana(t)
        lst=(core.reduced(t)['Sun']+core.ayana(t)+360*float(t%1)+observer.longitude)%360
        results.update({
            'SS-P01':zero_longitude(sun,p['meridian_tropical_deg']),
            'SS-P02':zero_latitude(observer.latitude,p['meridian_declination_deg']),
            'SS-P03':orient_sine(p['lagna_tropical_deg'],observer.latitude),
            'SS-P04':meridian_sine(lst,observer.latitude),
            'SS-P05':drkksepa(p['meridian_sine_signed'],p['orient_sine'],variant=v,
                               zenith_ecliptic_sine=-p['drkksepa_signed'] if v=='NONAGESIMAL_GEOMETRIC' else None),
            'SS-P06':drggati(p['drkksepa_signed']),
            'SS-P07':lambana(sun,p['reference_tropical_deg'],p['drggati']),
            'SS-P09':avanati(p['drkksepa_signed'],p['mean_relative_rate_deg_day'],latitude_rule=lat_rule),
            'SS-P10':apparent_lunar_latitude(p['true_latitude_deg'],p['avanati_deg']),
        })
    results['SS-P08']=c if 'apparent_conjunction_jd' in c else cp._unknown(c.get('reason','conjunction unavailable'))
    if 'middle_conditions' in r:results['SS-P11']=r['middle_conditions']
    for rid,name in (('SS-P12','external'),('SS-P13','total')):
        if name in r.get('contacts',{}):
            results[rid]=_reply(contacts=r['contacts'][name],details=r['details'][name])
        elif name in r.get('details',{}):
            results[rid]=cp._unknown('contact iteration unresolved',details=r['details'][name])
        elif r['status']=='COMPUTED':
            results[rid]={'status':'NOT_APPLICABLE','reason':'not a source '+name+' contact candidate'}
    return {'status':r['status'],'jd':t,'qualification':QUALIFICATION,
            'rules':{k:{'verses':VERSE_GROUPS[k],**results[k]} for k in SOURCE_RULES},'source_contacts':r}
