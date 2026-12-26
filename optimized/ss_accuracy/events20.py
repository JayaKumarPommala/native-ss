"""Native SS-only event and horizon diagnostics. No external time conversion.

All searches state their sampling interval. Bracketed crossings, not exhaustive
global event catalogues: tangencies or multiple events within a step may be
missed. Source traditional contact algorithms are retained independently.
"""
from fractions import Fraction as Q
from functools import lru_cache
from . import ss_only as s, planet_rules as p, epoch_rules as ep, ss_v5 as v5, exact as ex
from . import kinematics20 as kin

def q(x):return ep.rational(x)
def sign(x):return (x>0)-(x<0)
def wrap(x):return (x+180)%360-180

def grid(start,end,step):
    a,b,h=map(q,(start,end,step))
    if not a<b or not 0<h<=1 or (b-a)/h>30000:
        raise ValueError('increasing interval, step in (0,1], at most 30000 intervals')
    yield a
    while a<b:
        a=min(b,a+h);yield a

def _bracket(fn,a,b,tol):
    u,v=fn(a),fn(b)
    if u==0:return a,a,u,u
    if v==0:return b,b,v,v
    if sign(u)==sign(v):raise ValueError('not a sign bracket')
    while b-a>tol:
        m=(a+b)/2;z=fn(m)
        if z==0:return m,m,z,z
        if sign(z)==sign(u):a,u=m,z
        else:b,v=m,z
    return a,b,u,v

def _limits(tolerance_days):
    tol=q(tolerance_days)
    if not Q(1,10**15)<=tol<=Q(1,1000):raise ValueError('tolerance must be within 1e-15..1e-3 days')
    return tol

def phase_crossings(start_day,end_day,witness,*,kind,first_body=None,second_body=None,
                    step_days='1/4',tolerance_days='1/1000000000'):
    """Continuous longitude-level crossings in the declared tabular model."""
    tol=_limits(tolerance_days);w=s.wkey(witness)
    if kind in ('TITHI','KARANA','YOGA','SYZYGY'):
        a,b,spacing='MOON','SUN',{'TITHI':Q(12),'KARANA':Q(6),'YOGA':Q(40,3),'SYZYGY':Q(180)}[kind]
    elif kind=='NAKSHATRA':
        a,b,spacing='MOON',None,Q(40,3)
    elif kind=='SOLAR_SIGN':
        a,b,spacing='SUN',None,Q(30)
    elif kind in ('CONJUNCTION','OPPOSITION','ELONGATION_CROSSINGS'):
        if first_body not in ep.BODIES or second_body not in ep.BODIES or first_body==second_body:
            raise ValueError('two distinct bodies required')
        a,b,spacing=first_body,second_body,Q(180)
    else:raise ValueError('unknown native phase crossing kind')
    if kind not in ('CONJUNCTION','OPPOSITION','ELONGATION_CROSSINGS') and (first_body is not None or second_body is not None):
        raise ValueError('body selection only for two-body crossings')
    @lru_cache(maxsize=2048)
    def angle(t):
        x=p.planet_trace(t,s.AXIS,a,w,motion_radius='TRIJYA')['true_longitude_deg']
        y=p.planet_trace(t,s.AXIS,b,w,motion_radius='TRIJYA')['true_longitude_deg'] if b else 0
        return (x+y if kind=='YOGA' else x-y)%360
    times=iter(grid(start_day,end_day,step_days));t=next(times);u=angle(t);events=[];seen=set()
    for z in times:
        v=u+wrap(angle(z)-u)
        if u==v:t,u=z,v;continue
        low,high=sorted((u,v))
        for n in range(-((-low)//spacing),high//spacing+1):
            target=n*spacing;mod=target%360
            if kind=='CONJUNCTION' and mod!=0 or kind=='OPPOSITION' and mod!=180:continue
            def local(day):return u+wrap(angle(day)-u)-target
            aa,bb,fa,fb=_bracket(local,t,z,tol)
            key=(aa,bb,mod)
            if key in seen:continue
            seen.add(key)
            events.append(dict(day_lower=aa,day_upper=bb,day=(aa+bb)/2,target_deg=mod,
                direction='INCREASING' if v>u else 'DECREASING',residual_lower_deg=fa,residual_upper_deg=fb,
                boundary_index=int(mod/spacing),syzygy=('NEW_MOON' if mod==0 else 'FULL_MOON') if kind=='SYZYGY' else None))
        t,u=z,v
    events.sort(key=lambda z:z['day'])
    return dict(kind=kind,first_body=a,second_body=b,witness=witness,events=events,
        ownership='Closed interval; identical exact roots deduplicated',step_days=q(step_days),tolerance_days=tol,coverage='SAMPLED_SIGN_BRACKETS_NOT_EXHAUSTIVE',
        qualification='Native ahargana; equal sectors for tithi/nakshatra/sign, not actual stellar boundaries. Longitude conjunction is not disk overlap.')

def station_crossings(start_day,end_day,body,witness,*,step_days='1/8',tolerance_days='1/1000000000'):
    if body not in ep.PLANETS:raise ValueError('five star planets only')
    tol=_limits(tolerance_days);w=s.wkey(witness)
    @lru_cache(maxsize=2048)
    def at(t):
        tr=p.planet_trace(t,s.AXIS,body,w,motion_radius='TRIJYA')
        return kin.from_trace(tr,1)
    def speed(t):return at(t)[0]
    times=iter(grid(start_day,end_day,step_days));a=next(times);events=[];seen=set()
    for b in times:
        va,vb=speed(a),speed(b)
        if sign(va)!=sign(vb):
            lo,hi,vl,vh=_bracket(speed,a,b,tol)
            if (lo,hi) not in seen:
                seen.add((lo,hi))
                # Across a segment knot the speed may jump; a zero is not
                # asserted unless the bracketing slopes tend to zero.
                kl,kh=at(lo)[1],at(hi)[1]
                changed=[x for x in kl if kl[x]!=kh[x]]
                events.append(dict(day_lower=lo,day_upper=hi,day=(lo+hi)/2,
                    speed_lower_arcmin_day=vl,speed_upper_arcmin_day=vh,
                    direction_before=kin._direction(va),direction_after=kin._direction(vb),
                    changed_segments=changed,
                    classification='KNOT_SIGN_CHANGE' if changed else 'SMOOTH_ZERO_BRACKET'))
        a=b
    return dict(body=body,witness=witness,events=events,step_days=q(step_days),tolerance_days=tol,
        coverage='SAMPLED_SIGN_BRACKETS_NOT_EXHAUSTIVE',
        qualification='Derivative of declared position model; not II.53 threshold or measured station.')

def horizon_day(elapsed_days,latitude_deg,witness,*,first_correction):
    """II.28,60–63; III.9–10,33–36 and XII polar cases.
    Frozen declination at the provided epoch; local apparent hours about noon,
    not historical civil timestamps, refraction, or moving-Sun horizon solve.
    """
    t,lat=map(q,(elapsed_days,latitude_deg))
    if abs(lat)>90:raise ValueError('latitude outside sphere')
    z=s.planet_state(t,'SUN',witness,motion_radius='TRIJYA')
    ay=s.ayanamsa(t,first_correction=first_correction)['ayanamsa_deg']
    dec=s.declination(z['true_longitude_deg'],ay,0,witness)['source_true_declination_deg']
    day=v5.polar_day(lat,dec,witness)
    if 'day_prana' not in day:return dict(status='SOURCE_BOUNDARY_UNSPECIFIED',source_day=day)
    n=day['day_prana'];normal=0<n<21600
    return dict(solar_longitude_deg=z['true_longitude_deg'],ayanamsa_deg=ay,declination_deg=dec,
        solar_day_prana=n,night_prana=21600-n,
        sunrise_apparent_nadi=30-n/720 if normal else None,
        sunset_apparent_nadi=30+n/720 if normal else None,
        noon_shadow=s.noon_shadow(lat,dec,witness),
        status='ORDINARY_HORIZON' if normal else 'POLAR_DAY' if n else 'POLAR_NIGHT',
        qualification='Apparent nadi from local midnight; solar declination frozen for day, no refraction or observational accuracy claim.')

def anchored_contacts(middle_day,sun_deg,moon_deg,node_deg,sun_motion_arcmin_day,moon_motion_arcmin_day,
                      node_motion_arcmin_day,witness,*,kind,reference_deg=None,reference_motion_deg_day=None,
                      signed_drkksepa_jya=None,mean_relative_arcmin_day=None,latitude_rule=None,
                      window_days='1/2',step_days='1/288',tolerance_days='1/1000000000'):
    """Independent coupled contact equation for local IV/V geometry.
    At solar apparent conjunction x=0 including signed lambana; x and y
    are both evaluated at each contact, not frozen in sequential iterations.
    This is a diagnostic extension of source quantities, not a claim that the
    exact coupled solver is the historical staged rule.
    """
    t,S,M,N,vs,vm,vn=map(q,(middle_day,sun_deg,moon_deg,node_deg,sun_motion_arcmin_day,moon_motion_arcmin_day,node_motion_arcmin_day))
    if kind not in ('LUNAR','SOLAR') or (M-S)%360!=(180 if kind=='LUNAR' else 0):
        raise ValueError('exact declared opposition or conjunction required')
    if not 0<vs<vm or vn>0:raise ValueError('invalid motions')
    ds=s.diameters(vs,vm);v=vm-vs
    if kind=='LUNAR':
        a,b=ds['moon_arcmin'],ds['shadow']['diameter_arcmin']
        if b is None:return dict(status='NO_POSITIVE_UMBRA',contacts=[])
        if any(x is not None for x in (reference_deg,reference_motion_deg_day,signed_drkksepa_jya,mean_relative_arcmin_day,latitude_rule)):
            raise ValueError('local solar parallax inputs not applicable to lunar umbra')
    else:
        a,b=ds['sun_arcmin'],ds['moon_arcmin']
        ref,vr,k,m=map(q,(reference_deg,reference_motion_deg_day,signed_drkksepa_jya,mean_relative_arcmin_day))
        if abs(k)>3438 or m<=0 or latitude_rule not in ('MEAN_MOTION','DIVIDE_70','MULTIPLY_49'):
            raise ValueError('explicit local solar parallax geometry required')
    tol=_limits(tolerance_days);window=q(window_days);step=q(step_days)
    if not 0<window<=1:raise ValueError('window in (0,1] day required')
    outer,inner=(a+b)/2,abs(a-b)/2
    @lru_cache(maxsize=4096)
    def xy(h):
        x=v*h;y=270*s.jy(M-N+(vm-vn)*h/60,witness)/3438
        if kind=='SOLAR':
            z=v5.parallax_tabular(S+vs*h/60,ref+vr*h,k,m,witness,latitude_rule=latitude_rule)
            x+=v*(z['lambana_ghatika_lower']+z['lambana_ghatika_upper'])/120
            y+=z['avanati_arcmin']
        return x,y
    # Partition at every jyā knot, in addition to the caller's maximum cell size.
    # On each cell x,y are affine rational functions (solar radical midpoint
    # is constant for fixed k). Their squared separation is quadratic, so
    # splitting at its exact minimum detects both intersections and tangencies.
    def knots(angle,rate):
        if rate==0:return set()
        lo,hi=sorted((angle-rate*window,angle+rate*window))
        cell=Q(15,4)
        if (hi-lo)/cell>30000:raise ValueError('source contact knot budget exceeded')
        return {(i*cell-angle)/rate for i in range(-((-lo)//cell),hi//cell+1)}
    cuts=set(grid(-window,window,step))|knots(M-N,(vm-vn)/60)
    if kind=='SOLAR':cuts|=knots(S-ref,vs/60-vr)
    cuts=sorted(cuts)
    split=set(cuts)
    for lo,hi in zip(cuts,cuts[1:]):
        x,y=xy(lo);X,Y=xy(hi);dx,dy=X-x,Y-y
        A=dx*dx+dy*dy
        if A:
            u=-(x*dx+y*dy)/A
            if 0<u<1:split.add(lo+u*(hi-lo))
    cuts=sorted(split);contacts=[];flat=[]
    for name,radius in [('EXTERNAL',outer),('INTERNAL',inner)]:
        # Equal diameters have no positive internal-contact circle. The
        # exact center-coincidence condition is retained as a zero-radius case.
        def f(h):
            x,y=xy(h);return x*x+y*y-radius**2
        vals=[f(h) for h in cuts]
        for i,(lo,hi) in enumerate(zip(cuts,cuts[1:])):
            a0,a1=vals[i],vals[i+1]
            if a0==a1==0:
                if f((lo+hi)/2)==0:flat.append(dict(level=name,day_lower=t+lo,day_upper=t+hi))
            if a0*a1<0:
                l,r,fl,fr=_bracket(f,lo,hi,tol)
                contacts.append(dict(level=name,day_lower=t+l,day_upper=t+r,day=t+(l+r)/2,
                    residual_lower_arcmin_squared=fl,residual_upper_arcmin_squared=fr,
                    direction='INGRESS' if a0>0 else 'EGRESS',
                    containment=('TOTAL' if b>a else 'ANNULAR' if b<a else 'EQUAL_DISCS') if name=='INTERNAL' else None))
        for i,h in enumerate(cuts):
            if vals[i]!=0:continue
            before=sign(vals[i-1]) if i else None;after=sign(vals[i+1]) if i+1<len(vals) else None
            direction=('INGRESS' if before==1 and after==-1 else 'EGRESS' if before==-1 and after==1
                else 'TANGENT' if before==after and before in (-1,1) else 'EXACT_BOUNDARY_OR_FLAT')
            contacts.append(dict(level=name,day_lower=t+h,day_upper=t+h,day=t+h,
                residual_lower_arcmin_squared=Q(0),residual_upper_arcmin_squared=Q(0),direction=direction,
                containment=('TOTAL' if b>a else 'ANNULAR' if b<a else 'EQUAL_DISCS') if name=='INTERNAL' else None))
    contacts.sort(key=lambda x:x['day'])
    return dict(kind=kind,diameters=ds,contacts=contacts,step_days=step,window_days=window,
        status='BRACKETED_CONTACTS' if contacts else 'NO_CONTACTS_IN_WINDOW',
        flat_contact_intervals=flat,monotone_cell_count=len(cuts)-1,
        coverage='ALL_ROOTS_IN_DECLARED_PIECEWISE_QUADRATIC_WINDOW',
        actual_visibility='NOT_OBSERVATIONALLY_CERTIFIED',
        qualification='Frozen source rates/disc diameters and fixed local drkksepa. Complete for rational piecewise-quadratic diagnostic within window; solar radical midpoint is a bounded approximation. Not the staged historical rule or observed contacts.')

def native_eclipse_candidates(start_day,end_day,witness,*,kind,observer=None,step_days='1',
                              contact_step_days='1/288',tolerance_days='1/1000000000'):
    """Use native syzygy brackets and source traditional rates, then IV/V.
    No calendar/longitude fit. Solar geocentric screening is not local eclipse
    certification; a local calculation requires each explicitly supplied
    observer reference input (constant across the requested candidate interval).
    """
    if kind not in ('LUNAR','SOLAR'):raise ValueError('named eclipse kind required')
    if kind=='LUNAR' and observer is not None:raise ValueError('lunar umbra screening is geocentric')
    if observer is not None and (not isinstance(observer,dict) or set(observer)!=
            {'reference_deg','reference_motion_deg_day','signed_drkksepa_jya','mean_relative_arcmin_day','latitude_rule'}):
        raise ValueError('complete fixed local source geometry required')
    sy=phase_crossings(start_day,end_day,witness,kind='SYZYGY',step_days=step_days,tolerance_days=tolerance_days)
    w=s.wkey(witness);out=[]
    for event in sy['events']:
        if event['target_deg']!=(180 if kind=='LUNAR' else 0):continue
        t=event['day'];S=p.planet_trace(t,s.AXIS,'SUN',w,motion_radius='TRIJYA');M=p.planet_trace(t,s.AXIS,'MOON',w,motion_radius='TRIJYA')
        sl,ml=S['true_longitude_deg'],M['true_longitude_deg']
        target=(sl+event['target_deg'])%360;node=M['mean_state']['node_deg']
        vs,vm=S['traditional_motion_arcmin_day'],M['traditional_motion_arcmin_day']
        vn=ex.mean_motion('MOON_NODE')['daily_motion_degrees']*60
        # Alignment adjustment is bounded by the already-reported root bracket.
        # It changes only the anchored contact input, never the underlying state.
        ds=s.diameters(vs,vm);lat=270*s.jy(target-node,witness)/3438
        a,b=(ds['moon_arcmin'],ds['shadow']['diameter_arcmin']) if kind=='LUNAR' else (ds['sun_arcmin'],ds['moon_arcmin'])
        rec=dict(syzygy=event,longitude_alignment_adjustment_deg=wrap(target-ml),
                 latitude_arcmin=lat,diameters=ds,source_rates_arcmin_day=dict(sun=vs,moon=vm,node=vn),
                 sun_deg=sl,moon_anchor_deg=target,node_deg=node)
        if b is not None:
            rec['geocentric_middle_clearance_arcmin']=abs(lat)-(a+b)/2
        if kind=='LUNAR' or observer is not None:
            rec['local_source_contact_diagnostic']=anchored_contacts(t,sl,target,node,vs,vm,vn,witness,
                kind=kind,step_days=contact_step_days,tolerance_days=tolerance_days,**(observer or {}))
        else:rec['local_source_contact_diagnostic']=None
        out.append(rec)
    return dict(kind=kind,witness=witness,events=out,
        qualification='Source syzygy and frozen-rate IV/V diagnostics; solar local observer geometry not inferred; no sky certification.')
