"""SS II source-scoped tabular trace with explicit arithmetic and source choices.

Reuses V1 exact interpolator and source phase laws; the square root in śīghra
is rounded once to a declared 60-digit Decimal approximation, not exact.
The resulting full model is an alternative, not a V4 default replacement.
"""
from decimal import Decimal,localcontext
from fractions import Fraction as Q
from . import exact as e
from .epoch_rules import phase_state, BODIES, INNER, PLANETS

MP={'SUN':(14,Q(41,3)),'MOON':(32,Q(95,3)),'MARS':(75,72),'MERCURY':(30,28),
    'JUPITER':(33,32),'VENUS':(12,11),'SATURN':(49,48)}
SP={'MARS':(235,232),'MERCURY':(133,132),'JUPITER':(70,72),'VENUS':(262,260),'SATURN':(39,40)}
BETA={'SUN':0,'MOON':270,'MERCURY':120,'VENUS':120,'MARS':90,'JUPITER':60,'SATURN':120}
THRESH={'MERCURY':144,'VENUS':163,'MARS':164,'JUPITER':130,'SATURN':115}

def root(q):
    with localcontext() as c:
        c.prec=60
        return Q((Decimal(q.numerator)/Decimal(q.denominator)).sqrt())
def sine(a,w):return e.sine_sample(a,w)['jya']
def inv(x,w):return e.inverse_sine_jya(x,w)['principal_arc_degrees']
def wrap(a):return (a+180)%360-180

def correction(body,kind,position_deg,reference_deg,witness):
    if kind not in ('MANDA','SIGHRA'):raise ValueError('explicit correction kind required')
    p=MP if kind=='MANDA' else SP
    if body not in p:raise ValueError('body unsupported by correction kind')
    a,b=map(e.q,(position_deg,reference_deg));k=(b-a)%360
    s=e.sine_sample(k,witness);j,ko=s['jya'],s['kojya']
    ev,od=p[body];circ=ev+(od-ev)*abs(j)/e.RADIUS
    # all jyā lengths on trijyā=3438 radius.
    bhuj=j*circ/360
    koti=ko*circ/360
    result={'kind':kind,'body':body,'witness':witness,'argument_deg':k,'jya':j,'kojya':ko,
            'epicycle_deg':circ,'bhujaphala_jya':bhuj,'kotiphala_jya':koti}
    if kind=='MANDA':
        result.update(equation_deg=inv(bhuj,witness),arithmetic='EXACT_RATIONAL_INTERPOLATION')
    else:
        side=e.RADIUS+koti
        sq=side*side+bhuj*bhuj;h=root(sq)
        # These circles never have a zero or negative radius side.
        if side<=0 or h<=0:raise ArithmeticError('invalid source triangle')
        value=bhuj*e.RADIUS/h
        result.update(hypotenuse_squared=sq,hypotenuse_approx=h,
                      equation_deg=inv(value,witness),arithmetic='60_DIGIT_DECIMAL_SQRT_THEN_RATIONAL_INTERPOLATION')
    result['sign']='ADD' if result['equation_deg']>0 else 'SUBTRACT' if result['equation_deg']<0 else 'ZERO'
    return result

def latitude_from_stage(body,longitude_deg,node_deg,witness,*,sighrocca_deg=None,manda_equation_deg=None,sighra_equation_deg=None,final_hypotenuse=None):
    # II.56–57 explicit final-stage inputs, no phase or hypotenuse inference.
    if body not in BODIES:raise ValueError('unsupported body')
    L=e.q(longitude_deg)
    if body=='SUN':
        if any(x is not None for x in (node_deg,sighrocca_deg,manda_equation_deg,sighra_equation_deg,final_hypotenuse)):
            raise ValueError('solar latitude is zero; non-solar parameters not applicable')
        return {'corrected_node_deg':None,'latitude_argument_deg':None,'latitude_arcmin':Q(0),'direction':'ZERO'}
    N=e.q(node_deg)
    if body=='MOON':
        if any(x is not None for x in (sighrocca_deg,manda_equation_deg,sighra_equation_deg,final_hypotenuse)):
            raise ValueError('Moon has no śīghra correction; use trijyā')
        rect=N%360;arg=L-rect;h=e.RADIUS
    elif body in INNER:
        if sighra_equation_deg is not None:raise ValueError('inner node uses third manda, not final sighra')
        rect=(N-e.q(manda_equation_deg))%360;arg=e.q(sighrocca_deg)-rect;h=e.q(final_hypotenuse)
    else:
        if sighrocca_deg is not None or manda_equation_deg is not None:raise ValueError('outer node uses fourth sighra')
        rect=(N+e.q(sighra_equation_deg))%360;arg=L-rect;h=e.q(final_hypotenuse)
    if h<=0:raise ValueError('positive source hypotenuse required')
    beta=sine(arg,witness)*BETA[body]/h
    return {'corrected_node_deg':rect,'latitude_argument_deg':arg%360,'latitude_arcmin':beta,
            'direction':'NORTH' if beta>0 else 'SOUTH' if beta<0 else 'ZERO',
            'verse_ids':['SS.2.56','SS.2.57'],
            'qualification':'Exact arithmetic on declared final-stage inputs; not physical latitude.'}

def declination(longitude_deg,ayanamsa_deg,latitude_arcmin,witness):
    lon,aya,b=map(e.q,(longitude_deg,ayanamsa_deg,latitude_arcmin))
    if abs(b)>5400:raise ValueError('latitude outside angular domain')
    dj=sine(lon+aya,witness)*1397/e.RADIUS
    base=inv(dj,witness)
    return {'ayanamsa_corrected_longitude_deg':(lon+aya)%360,'declination_jya':dj,
            'ecliptic_declination_deg':base,'signed_latitude_arcmin':b,
            'source_true_declination_deg':base+b/60,
            'verse_ids':['SS.2.28','SS.2.58'],
            'qualification':'Signed addition of vikṣepa is the source approximation, not a full 3D rotation.'}

def planet_trace(value,axis,body,witness,*,motion_radius,_legacy_diagnostic=True):
    if body not in BODIES:raise ValueError('seven source bodies only; nodes are phase_state outputs')
    if motion_radius not in ('TRIJYA','COSINE_FINAL_SIGHRA'):raise ValueError('explicit II.50–51 radius branch required')
    phase=phase_state(value,axis)['grahas'][body]
    L,A,N,C=(phase[k] for k in ('mean_longitude_deg','apsis_deg','node_deg','sighrocca_deg'))
    if body in PLANETS:
        s1=correction(body,'SIGHRA',L,C,witness);l1=L+s1['equation_deg']/2
        m1=correction(body,'MANDA',l1,A,witness);l2=l1+m1['equation_deg']/2
        m2=correction(body,'MANDA',l2,A,witness);l3=L+m2['equation_deg']
        s2=correction(body,'SIGHRA',l3,C,witness);lon=(l3+s2['equation_deg'])%360
        h=s2['hypotenuse_approx']
        lat_args={'sighrocca_deg':C,'manda_equation_deg':m2['equation_deg']} if body in INNER else {'sighra_equation_deg':s2['equation_deg']}
        lat=latitude_from_stage(body,lon,N,witness,final_hypotenuse=h,**lat_args)
        rect=lat['corrected_node_deg'];arg=lat['latitude_argument_deg'];beta=lat['latitude_arcmin']
        stages={'first_sighra':s1,'first_manda':m1,'half_corrected_longitude_deg':l2%360,
                'third_manda':m2,'manda_corrected_longitude_deg':l3%360,'fourth_sighra':s2}
        vref=e.mean_motion(body+'_SIGHROCCA' if body in INNER else 'SUN')['daily_motion_degrees']*60
    else:
        m2=correction(body,'MANDA',L,A,witness);lon=(L+m2['equation_deg'])%360
        h=None;lat=latitude_from_stage(body,lon,N,witness)
        rect=lat['corrected_node_deg'];arg=lat['latitude_argument_deg'];beta=lat['latitude_arcmin']
        stages={'single_manda':m2};vref=None
    # II.47: subtract apsis daily rate for Moon only; slow apsides otherwise
    # neglected in the source method. Existing ICRE literal operator reused.
    an=m2['argument_deg'];s=e.sine_sample(an,witness)
    i=s['segment_index'];table=e.TABLES[witness]
    v=e.mean_motion(body+'_MEAN' if body in INNER else body)['daily_motion_degrees']*60
    va=e.mean_motion('MOON_APOGEE')['daily_motion_degrees']*60 if body=='MOON' else Q(0)
    radius=e.RADIUS if h is None or motion_radius=='TRIJYA' else sine(90+s2['equation_deg'],witness)
    kwargs={'mean_motion_arcmin_day':float(v),'mandocca_motion_arcmin_day':float(va),
            'gata_sine':table[i],'gamya_sine':table[i+1],
            'manda_epicycle_degrees':float(m2['epicycle_deg']),'manda_anomaly_degrees':float(an)}
    if h is not None:
        kwargs.update(sighrocca_motion_arcmin_day=float(vref),final_sighra_hypotenuse=float(h),
                      effective_second_radius=float(radius) if motion_radius=='COSINE_FINAL_SIGHRA' else None)
    if _legacy_diagnostic:
        from ss_recovered.icre_astro.ss_ch2_verse_motion import verse_true_daily_motion
        motion=verse_true_daily_motion(**kwargs)
    # Independent rational replay of the same declared radius choice.
    delta=Q(table[i+1]-table[i],225)*(v-va)*m2['epicycle_deg']/360
    manda_v=v+(delta if 90<=an<270 else -delta)
    true_v=manda_v if h is None else manda_v+(vref-manda_v)*(h-radius)/h
    threshold=None if h is None else THRESH[body]
    retro=None if h is None else threshold<=s2['argument_deg']<=360-threshold
    return {'body':body,'axis':axis,'witness':witness,'mean_state':phase,'stages':stages,
            'true_longitude_deg':lon,'corrected_node_deg':rect,
            'latitude_argument_deg':None if arg is None else arg%360,'latitude_arcmin':beta,
            'latitude_direction':'NORTH' if beta>0 else 'SOUTH' if beta<0 else 'ZERO',
            'motion_radius':motion_radius,'motion_radius_jya':None if h is None else radius,
            'traditional_motion_arcmin_day':true_v,'traditional_manda_motion_arcmin_day':manda_v,
            **({'icre_literal_motion_float64':motion} if _legacy_diagnostic else {}),'motion_direction':'DIRECT' if true_v>0 else 'RETROGRADE' if true_v<0 else 'STATIONARY',
            'commutation_threshold_deg':threshold,'threshold_retrograde':retro,
            'verse_ids':['SS.2.29–45','SS.2.47–58'],
            'qualification':'Explicit pure-tabular reconstruction; sqrt approximated to 60 digits; traditional bhukti and literal commutation separate from numerical derivative and observation.'}

OPERATORS={f.__name__:f for f in (correction,declination,latitude_from_stage,planet_trace)}
