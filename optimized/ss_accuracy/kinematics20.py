"""Additive SS kinematics: differentiate the declared tabular model.

Not a replacement for a textual rule, not a change to any epoch or position.
The 60-digit idealized square root derivative is used, not the derivative of
the floating/decimal rounding staircase. One-sided derivatives at knots are
reported independently. All rates are per native civil day.
"""
from bisect import bisect_left, bisect_right
from fractions import Fraction as Q
from . import exact as e, planet_rules as p, epoch_rules as ep, ss_only as s
from . import ss_v7

STEP=Q(15,4)
R=e.RADIUS

def _sign(v):return (v>0)-(v<0)

def _jya_derivative(angle,rate,w,side):
    cell=angle//STEP
    if angle%STEP==0 and side*rate<0:cell-=1
    lo=cell*STEP
    return (p.sine(lo+STEP,w)-p.sine(lo,w))*rate/STEP, int(cell%96)

def _inverse_derivative(y,dy,w,side):
    tab=e.TABLES[w]
    knots=tuple(-v for v in reversed(tab[1:]))+tuple(tab)
    i=(bisect_left(knots,y) if side*dy<0 else bisect_right(knots,y))-1
    i=max(0,min(len(knots)-2,i))
    return STEP*dy/(knots[i+1]-knots[i]),i

def _stage(stage,dk,w,side):
    k,j,c=stage['argument_deg'],stage['jya'],stage['kojya']
    circ=stage['epicycle_deg']
    a,b=(p.MP if stage['kind']=='MANDA' else p.SP)[stage['body']]
    dj,i=_jya_derivative(k,dk,w,side)
    dc,ic=_jya_derivative(k+90,dk,w,side)
    dabs=dj*_sign(j) if j else side*abs(dj)
    dr=(b-a)*dabs/(360*R)
    r=circ/360
    B=stage['bhujaphala_jya'];dB=dj*r+j*dr
    if stage['kind']=='MANDA':
        y,dy=B,dB
        ic=None
    else:
        A=R+stage['kotiphala_jya'];dA=dc*r+c*dr
        H=stage['hypotenuse_approx']
        dH=(A*dA+B*dB)/H
        y=R*B/H;dy=R*(dB/H-B*dH/H**2)
    de,ii=_inverse_derivative(y,dy,w,side)
    return de,(i,ic,ii)

def from_trace(trace,side):
    if side not in (-1,1):raise ValueError('one-sided derivative requires -1 or +1')
    b,w=trace['body'],trace['witness'];st=trace['stages']
    v=e.mean_motion(b+'_MEAN' if b in ep.INNER else b)['daily_motion_degrees']
    a=e.mean_motion('MOON_APOGEE' if b=='MOON' else b+'_APSIS')['daily_motion_degrees']
    if b not in ep.PLANETS:
        d,k=_stage(st['single_manda'],a-v,w,side)
        return (v+d)*60,{'single_manda':k}
    f=e.mean_motion(b+'_SIGHROCCA' if b in ep.INNER else 'SUN')['daily_motion_degrees']
    d1,k1=_stage(st['first_sighra'],f-v,w,side)
    d2,k2=_stage(st['first_manda'],a-v-d1/2,w,side)
    d3,k3=_stage(st['third_manda'],a-v-(d1+d2)/2,w,side)
    d4,k4=_stage(st['fourth_sighra'],f-v-d3,w,side)
    return (v+d3+d4)*60,dict(first_sighra=k1,first_manda=k2,third_manda=k3,fourth_sighra=k4)

def longitude_motion(elapsed_days,body,witness):
    """Two directional derivatives and original rules, never conflated."""
    w=s.wkey(witness);t=ep.rational(elapsed_days)
    trace=p.planet_trace(t,s.AXIS,body,w,motion_radius='TRIJYA')
    left,kl=from_trace(trace,-1);right,kr=from_trace(trace,1)
    # Half-open convention is as declared in SS_SOURCE_RULES_V4 station_rule.
    threshold=s.station_rule(body,trace['stages']['fourth_sighra']['argument_deg']) if body in ep.PLANETS else None
    return dict(body=body,witness=witness,elapsed_days=t,longitude_deg=trace['true_longitude_deg'],
        left_arcmin_day=left,right_arcmin_day=right,
        direction_left=_direction(left),direction_right=_direction(right),
        differentiable=left==right,segment_signature_left=kl,segment_signature_right=kr,
        traditional_trijya_arcmin_day=trace['traditional_motion_arcmin_day'],
        traditional_ranganatha_cosine_arcmin_day=(
            _cosine_motion(trace) if body in ep.PLANETS else trace['traditional_motion_arcmin_day']),
        commutation=threshold,
        qualification='Chain-rule derivative of declared positions; original II.47–55 rules separately reported, not observed motion.')

def _cosine_motion(trace):
    w=trace['witness'];bb=trace['body'];s4=trace['stages']['fourth_sighra']
    f=e.mean_motion(bb+'_SIGHROCCA' if bb in ep.INNER else 'SUN')['daily_motion_degrees']*60
    v=trace['traditional_manda_motion_arcmin_day'];h=s4['hypotenuse_approx']
    radius=p.sine(90+s4['equation_deg'],w)
    return v+(f-v)*(h-radius)/h

def _direction(v):return 'DIRECT' if v>0 else 'RETROGRADE' if v<0 else 'STATIONARY'

def motion_class_context(elapsed_days,body,witness,*,sample_interval_days='1/1000',
                         prior_retrograde_start_deg=None,prior_retrograde_end_deg=None,
                         longitude_unwrapped_deg=None):
    t,h=map(ep.rational,(elapsed_days,sample_interval_days))
    if h<=0:raise ValueError('positive interval required')
    a,b,c=(longitude_motion(t+x,body,witness) for x in (-h,0,h))
    mean=e.mean_motion(body+'_MEAN' if body in ep.INNER else body)['daily_motion_degrees']*60
    z=None
    if b['differentiable']:
        z=ss_v7.motion_from_samples(a['right_arcmin_day'],b['right_arcmin_day'],c['left_arcmin_day'],mean,
            previous_interval_days=h,next_interval_days=h)
    params=ss_v7.paramesvara_motion_context(b['right_arcmin_day'],longitude_unwrapped_deg=longitude_unwrapped_deg,
             prior_retrograde_start_deg=prior_retrograde_start_deg,prior_retrograde_end_deg=prior_retrograde_end_deg)
    return dict(motion=b,kamalakara=z,paramesvara=params,interval_days=h,
        qualification='Kamalākara trend classification is sampled; no invented extrema tie or Parameśvara cutoff.')
