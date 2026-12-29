"""Separate scalar solar-eclipse reconstruction, Sūrya Siddhānta V.3–13.

Sources: Burgess (1860) ch. V pp. 288–298, Wilkinson/Sastri (1861) ch. V:
https://pustakalaya-org.github.io/rare-texts/surya-siddhanta-wilkinson-text/part-i-the-surya-siddhanta.html

No new epoch or fitted coefficient. MERIDIAN_TEXT preserves the meridian
reference of the received wording and the V.3–6 approximate dṛkkṣepa;
MERIDIAN_SHORTCUT uses V.7. NONAGESIMAL_GEOMETRIC is an explicitly separate
continuous spherical reconstruction of the commentator's nonagesimal reading,
using exact zenith projection instead of V.3–6 approximate dṛkkṣepa.
V.11 alternative latitude approximations are available, using R=3438.
V.14–17 literal half-duration iteration and eclipse projection are NOT
reconstructed here: sampled bracketed contacts are a tangent-plane extension.
Below-horizon results are not classified as visible eclipses.
"""
import math
from fractions import Fraction as F
from functools import lru_cache

VARIANTS=('MERIDIAN_TEXT','MERIDIAN_SHORTCUT','NONAGESIMAL_GEOMETRIC')
LATITUDE_RULES=('MEAN_MOTION','DIVIDE_70','MULTIPLY_49')
R=3438
QUALIFICATION='SS V.3–12 source-qualified scalar reconstruction; nominal rotation, continuous spherical trigonometry; separate from vector parallax'
def _sin(x):return math.sin(math.radians(x))
def _cos(x):return math.cos(math.radians(x))
def _atan2(y,x):return math.degrees(math.atan2(y,x))
def _asin(x):return math.degrees(math.asin(max(-1.,min(1.,x))))
def _wrap(x):return (x+180)%360-180
def _q(x):return x if isinstance(x,F) else F(str(x))
def _unknown(reason,**kw):return {'status':'UNKNOWN','reason':reason,**kw}
def _options(variant,latitude_rule):
    if variant not in VARIANTS:raise ValueError('unknown classical parallax variant')
    if latitude_rule not in LATITUDE_RULES:raise ValueError('unknown classical latitude rule')

def scalar_parallax(sun_deg,latitude_deg,lst_deg,mean_relative_rate_deg_day,*,obliquity_deg=24.,variant='MERIDIAN_TEXT',latitude_rule='MEAN_MOTION'):
    """Angles in degrees; unit-radius sines. Positive longitude displacement
    advances Moon relative to Sun; positive time shift delays conjunction.
    Positive latitude displacement is northward. V.8 divisor is sin²30°
    divided by normalized dṛggati: lambana_nadi = 4*dṛggati*sin(interval).
    """
    _options(variant,latitude_rule)
    if not all(map(math.isfinite,(sun_deg,latitude_deg,lst_deg,mean_relative_rate_deg_day,obliquity_deg))) or not (-90<=latitude_deg<=90 and 0<=obliquity_deg<90 and mean_relative_rate_deg_day>0):
        raise ValueError('finite angles and positive mean relative motion required')
    cp,sp=_cos(latitude_deg),_sin(latitude_deg)
    ce,se=_cos(obliquity_deg),_sin(obliquity_deg)
    sh,ch=_sin(lst_deg),_cos(lst_deg)
    # Unit zenith in ecliptic frame:
    x,y,z=cp*ch,cp*sh*ce+sp*se,sp*ce-cp*sh*se
    drggati_exact=math.hypot(x,y)
    if abs(cp)<1e-14 or drggati_exact<1e-14:
        return _unknown('pole or coincident ecliptic/horizon degeneracy',variant=variant)
    nonagesimal=_atan2(y,x)%360
    # Meridian ecliptic point: its RA equals LST.
    meridian=_atan2(sh,ce*ch)%360
    declination=_asin(se*_sin(meridian))
    # Signed altitude of ecliptic point relative to zenith along meridian:
    madhyajya_signed=_sin(declination-latitude_deg)
    # Lagna: eastern ecliptic/horizon intersection, with eastern sign check.
    lagna=_atan2(-x,y)
    east=-sh*_cos(lagna)+ch*ce*_sin(lagna)
    if abs(east)<1e-14:return _unknown('horizon tangency',variant=variant)
    if east<0:lagna+=180
    lagna%=360
    # V.3 orient-sine, not an angle. At tangent limits, reject invalid
    # source geometry instead of inventing an orient-sine.
    orient=se*_sin(lagna)/cp
    if abs(orient)>1+1e-12:return _unknown('source orient-sine out of range',variant=variant)
    orient=max(-1.,min(1.,orient))
    if variant=='NONAGESIMAL_GEOMETRIC':
        dks=-z
        dgg=drggati_exact
        base=nonagesimal
    elif variant=='MERIDIAN_SHORTCUT':
        dks=madhyajya_signed
        dgg=math.sqrt(max(0.,1-dks*dks))
        base=meridian
    else:
        dks=madhyajya_signed*math.sqrt(max(0.,1-orient*orient))
        dgg=math.sqrt(max(0.,1-dks*dks))
        base=meridian
    # V.7–9. Divide the interval sine by the reciprocal divisor; this also
    # handles a vanishing dṛggati without division by zero.
    interval=_wrap(sun_deg-base)
    lambana_ghatika=4*dgg*_sin(interval)
    delta_days=-lambana_ghatika/60
    beta_scale={'MEAN_MOTION':mean_relative_rate_deg_day/15,
                'DIVIDE_70':R/70/60,'MULTIPLY_49':49/60}[latitude_rule]
    return {'status':'COMPUTED','variant':variant,'latitude_rule':latitude_rule,
            'lagna_tropical_deg':lagna,'meridian_tropical_deg':meridian,
            'nonagesimal_tropical_deg':nonagesimal,'reference_tropical_deg':base,
            'meridian_declination_deg':declination,'orient_sine':orient,
            'meridian_sine_signed':madhyajya_signed,'drkksepa_signed':dks,'drggati':dgg,
            'longitude_interval_deg':interval,'lambana_ghatika_signed':lambana_ghatika,
            'time_shift_days':delta_days,'longitude_parallax_mean_deg':-delta_days*mean_relative_rate_deg_day,
            'avanati_deg':dks*beta_scale,'qualification':QUALIFICATION}

def _compatible(core,observer):
    return (core.engine.profile in ('SS_RECEIVED_CONTINUOUS','SS_RECEIVED_JYA','SS_SMOOTH_JYA','SS_HISTORICAL_BIJA')
            and observer is not None and observer.model in ('SS_NATIVE_PARALLAX','SS_NOMINAL'))

def parallax(core,t,observer,*,variant='MERIDIAN_TEXT',latitude_rule='MEAN_MOTION'):
    """Adapter to existing corrected native luminaries and nominal SS orientation."""
    _options(variant,latitude_rule)
    if not _compatible(core,observer):return _unknown('corrected SS profile and explicit SS observer required',variant=variant)
    t=_q(t)
    s=core.corrected(t,'Sun')['longitude_deg'];m=core.corrected(t,'Moon')['longitude_deg']
    n=core.corrected(t,'Rahu')['longitude_deg'];aya=core.ayana(t)
    lst=(core.reduced(t)['Sun']+aya+360*float(t%1)+observer.longitude)%360
    mean_relative_rate=float((core.kernel.laws['Moon'].rate-core.kernel.laws['Sun'].rate)/3600)
    out=scalar_parallax(s+aya,observer.latitude,lst,mean_relative_rate,variant=variant,latitude_rule=latitude_rule)
    if out['status']!='COMPUTED':return {**out,'jd':t}
    from .ss_source_eclipse_rules import lunar_latitude_for_core
    beta=lunar_latitude_for_core(core,m,n)/60
    return {**out,'jd':t,'mean_relative_rate_deg_day':mean_relative_rate,
            'true_latitude_deg':beta,'apparent_latitude_deg':beta+out['avanati_deg'],'observer_model':observer.model}

def conjunction(core,mid,observer,*,variant='MERIDIAN_TEXT',latitude_rule='MEAN_MOTION',tolerance_seconds=.001,max_iterations=96):
    """V.9 fixed-point iteration: apply each new correction to the original
    geocentric tithyanta, never cumulatively to the previous iterate.

    Numerical convergence is checked against the update equation, not against
    actual observations. Caller must supply a true geocentric new-moon root.
    """
    _options(variant,latitude_rule)
    if not math.isfinite(tolerance_seconds) or tolerance_seconds<=0 or not isinstance(max_iterations,int) or not 1<=max_iterations<=10000:
        raise ValueError('invalid convergence requirements')
    if not _compatible(core,observer):return _unknown('corrected SS profile and explicit SS observer required',variant=variant)
    mid=_q(mid)
    phase=_wrap(core.corrected(mid,'Moon')['longitude_deg']-core.corrected(mid,'Sun')['longitude_deg'])
    if abs(phase)>1e-5:return _unknown('geocentric tithyanta root required',true_conjunction_jd=mid,phase_residual_deg=phase)
    t=mid;tol=tolerance_seconds/86400
    opts=dict(variant=variant,latitude_rule=latitude_rule)
    for i in range(1,max_iterations+1):
        p=parallax(core,t,observer,**opts)
        if p['status']!='COMPUTED':return {**p,'true_conjunction_jd':mid,'iterations':i}
        updated=mid+_q(p['time_shift_days'])
        if abs(float(updated-t))<=tol:
            check=parallax(core,updated,observer,**opts)
            if check['status']!='COMPUTED':return {**check,'true_conjunction_jd':mid,'iterations':i}
            residual=abs(float(updated-mid)-check['time_shift_days'])*86400
            if residual<=tolerance_seconds:
                return {'status':'COMPUTED','true_conjunction_jd':mid,'apparent_conjunction_jd':updated,
                        'iterations':i,'residual_seconds':residual,'parallax':check,
                        'qualification':'V.9 original-tithyanta anchored approximation; numerical residual only'}
        t=updated
    return _unknown('fixed-point iteration did not converge',true_conjunction_jd=mid,iterations=max_iterations,variant=variant)

def solar_eclipses(session,observer=None,*,variant='MERIDIAN_TEXT',latitude_rule='MEAN_MOTION'):
    """Bounded local scalar contacts. Source V.10–13 for latitude correction,
    SS IV inherited true-motion disks, tangent-plane sampled margin roots.
    Not a literal V.14–17 contact algorithm or a visibility calculation.
    """
    from scipy.optimize import brentq,minimize_scalar
    from ss_geometry import disks
    _options(variant,latitude_rule)
    core=session.e.native_core() if session.e.profile in ('SS_RECEIVED_CONTINUOUS','SS_RECEIVED_JYA','SS_SMOOTH_JYA','SS_HISTORICAL_BIJA') else None
    if core is None or not _compatible(core,observer):return _unknown('corrected SS profile and explicit SS observer required',events=[])
    syzygies=session.events('NEW_MOON')
    if syzygies['status']!='COMPUTED':return _unknown('new-moon stream unavailable',events=[])
    opts=dict(variant=variant,latitude_rule=latitude_rule)
    out=[];unresolved=[]
    for z in syzygies['events']:
        mid=z['jd'];lo=mid-1;hi=mid+1
        if lo<session.lo or hi>session.hi:
            unresolved.append({'syzygy':mid,'reason':'incomplete contact window'});continue
        c=conjunction(core,mid,observer,**opts)
        if c['status']!='COMPUTED':
            unresolved.append({'syzygy':mid,'reason':c['reason']});continue
        @lru_cache(maxsize=512)
        def geom(x):
            t=lo+_q(x)
            p=parallax(core,t,observer,**opts)
            if p['status']!='COMPUTED':raise ArithmeticError(p['reason'])
            # Signed longitude-time correction applied to original tithyanta.
            # Integrate the existing true phase over the time displacement,
            # ensuring the resulting tangent-plane x=0 at the V.9 root.
            anchor=mid+_q(p['time_shift_days'])
            phase=lambda q:_wrap(core.corrected(q,'Moon')['longitude_deg']-core.corrected(q,'Sun')['longitude_deg'])
            lon=_wrap(phase(t)-phase(anchor))
            sep=math.hypot(lon,p['apparent_latitude_deg'])
            ds=disks(core.speed(t,'Sun')/float(core.kernel.laws['Sun'].rate/3600),
                     core.speed(t,'Moon')/float(core.kernel.laws['Moon'].rate/3600))
            a,b=ds['sun_deg']/2,ds['moon_deg']/2
            return sep,a+b,abs(a-b),b-a
        def margin(x,i):
            a=geom(x);return a[0]-a[i]
        contacts={};best=None;bad=False
        try:
            grid=[i/48 for i in range(97)]
            for i,name in ((1,'external'),(2,'internal')):
                vals=[margin(x,i) for x in grid];j=min(range(len(vals)),key=vals.__getitem__)
                if j in (0,len(grid)-1):
                    unresolved.append({'syzygy':mid,'level':name,'reason':'sampled minimum unbracketed'});bad=True;break
                m=minimize_scalar(lambda x:margin(x,i),bounds=(grid[j-1],grid[j+1]),method='bounded',options={'xatol':1e-10})
                if not m.success:
                    unresolved.append({'syzygy':mid,'level':name,'reason':'contact minimum unresolved'});bad=True;break
                if m.fun>=0:break
                # A sampled multi-interval margin is unresolved, not silently
                # reported as a single contiguous event.
                neg=[k for k,v in enumerate(vals) if v<0]
                if neg and neg[-1]-neg[0]+1!=len(neg):
                    unresolved.append({'syzygy':mid,'level':name,'reason':'multiple sampled overlap intervals'});bad=True;break
                if vals[0]<=0 or vals[-1]<=0:
                    unresolved.append({'syzygy':mid,'level':name,'reason':'contact boundary unbracketed'});bad=True;break
                contacts[name]=[lo+_q(brentq(lambda x:margin(x,i),a,b,xtol=1e-10)) for a,b in ((0,m.x),(m.x,2))]
                if i==1:best=m.x
        except (ArithmeticError,ValueError) as exc:
            unresolved.append({'syzygy':mid,'reason':str(exc)});bad=True
        if bad or best is None:continue
        # Use a modern descriptive label for annularity; not a claim of
        # an annular-eclipse rule in the source text.
        clas='partial' if 'internal' not in contacts else 'total' if geom(best)[3]>0 else 'annular'
        if 'internal' in contacts and not (contacts['external'][0]<=contacts['internal'][0]<=contacts['internal'][1]<=contacts['external'][1]):
            unresolved.append({'syzygy':mid,'reason':'contact ordering inconsistent'});continue
        out.append({'kind':'solar','syzygy':mid,'apparent_conjunction_jd':c['apparent_conjunction_jd'],
                    'minimum_external_margin_jd':lo+_q(best),'classification':clas,'contacts':contacts,
                    'visibility_status':'UNKNOWN','center_above_geometric_horizon':None,'conjunction':c})
    return {'status':'PARTIAL' if unresolved else 'COMPUTED','events':sorted(out,key=lambda x:x['syzygy'],reverse=session.start>session.end),
            'unresolved':unresolved,'variant':variant,'latitude_rule':latitude_rule,
            'qualification':QUALIFICATION+'; SS IV disk radii; numerical tangent-plane contacts; grazing, literal V.14–17 and visibility not certified'}
