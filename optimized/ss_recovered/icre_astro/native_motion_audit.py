"""Strictly native Sūrya Siddhānta longitude and motion diagnostics.

No Swiss/JPL, Kepler elements, or fitted constants. This is a numerical
post-processor of the traditional sphuta function, NOT a claim that the exact
II.47–51 analytic motion rules have been reconstructed.
"""
from __future__ import annotations
from dataclasses import dataclass, asdict
from math import isfinite, ceil
from scipy.optimize import brentq, minimize_scalar
from .surya_siddhanta import wrap180

@dataclass(frozen=True)
class NativeMotionEvidence:
    body: str
    ahargana: float
    speed_deg_day: float
    uncertainty_estimate_deg_day: float
    source: str = 'SS_SPHUTA_NUMERICAL_DIFFERENTIATION'
    analytic_II_47_51_verified: bool = False
    def json(self): return asdict(self)

def native_speed(ss,body,t,h=0.05):
    """4th-order centered derivative of unwrapped local SS sphuta longitude.

    Richardson comparison estimates discretization sensitivity; not physical error.
    """
    if not (isfinite(t) and 1e-5 <= h <= 0.5):raise ValueError('invalid t/h')
    def central(step):
        a=ss.position(body,t-step,with_velocity=False).true_longitude
        b=ss.position(body,t+step,with_velocity=False).true_longitude
        return wrap180(b-a)/(2*step)
    d1=central(h);d2=central(h/2);d3=central(h/4)
    rich=(4*d2-d1)/3
    rich2=(4*d3-d2)/3
    return NativeMotionEvidence(body,t,rich2,abs(rich2-rich))

def native_station_events(ss,body,start,end,step=1.,speed_h=0.05,near_zero=0.03):
    """Find SS speed-zero roots including sampled tangencies.

    Adaptive-to-local-minimum detection helps but cannot guarantee completeness
    without independently established speed/curvature bounds.
    """
    if not (end>start and step>0 and end-start<1_000_000):raise ValueError('invalid interval')
    count=ceil((end-start)/step)
    if count>300000:raise ValueError('too many intervals')
    times=[start+(end-start)*i/count for i in range(count+1)]
    def f(t):return native_speed(ss,body,t,speed_h).speed_deg_day
    vals=[f(x) for x in times]
    roots=[]
    for i in range(count):
        a,b=times[i:i+2];u,v=vals[i:i+2]
        if abs(u)<1e-8:roots.append(a)
        if u*v<0:roots.append(brentq(f,a,b,xtol=1e-9))
        if i>0 and abs(u)<near_zero and abs(u)<=abs(vals[i-1]) and abs(u)<=abs(v):
            m=minimize_scalar(lambda x:abs(f(x)),bounds=(times[i-1],b),method='bounded',options={'xatol':1e-9})
            if m.fun<1e-7:roots.append(m.x)
    if abs(vals[-1])<1e-8:roots.append(end)
    unique=[]
    for t in sorted(roots):
        if not unique or t-unique[-1]>1e-5:unique.append(t)
    return [{'body':body,'ahargana':t,'speed_deg_day':f(t),
             'motion_before':'DIRECT' if f(t-0.05)>0 else 'RETROGRADE',
             'motion_after':'DIRECT' if f(t+0.05)>0 else 'RETROGRADE',
             'native_formula_source':'SS_SPHUTA',
             'exact_verse_station_certified':False} for t in unique]
