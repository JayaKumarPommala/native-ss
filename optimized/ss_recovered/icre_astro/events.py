"""Root search supporting both direction reversals and source-defined coordinates."""
import math
from .surya_siddhanta import wrap180

def _bisect(fn,low,high,iterations=55):
    fl=fn(low)
    for _ in range(iterations):
        mid=(low+high)/2; fm=fn(mid)
        if abs(fm)<1e-11 or high-low<1e-9: return mid
        if (fl<0)==(fm<0): low,fl=mid,fm
        else: high=mid
    return (low+high)/2

def _adaptive_roots(fn,start,end,step,max_bisect=12,depth=0):
    """Bracket sign changes and probe midpoint where the root may be hidden.
    No claim of unconditional root completeness or tangential exact roots.
    """
    ts=[start+i*(end-start)/math.ceil((end-start)/step) for i in range(math.ceil((end-start)/step)+1)]
    found=[]
    for a,b in zip(ts,ts[1:]):
        fa,fb=fn(a),fn(b); m=(a+b)/2;fm=fn(m)
        for lo,hi,flo,fhi in ((a,m,fa,fm),(m,b,fm,fb)):
            if abs(flo)<1e-9: found.append(lo)
            elif flo*fhi<0: found.append(_bisect(fn,lo,hi))
    return sorted({round(x,9) for x in found})

def stationary_points(engine,body,start,end,step=2):
    return _adaptive_roots(lambda d:engine.speed(body,d),start,end,step)

def longitude_crossings(engine,body,target,start,end,step=2):
    """Only TRUE roots; wrap discontinuities near opposite longitude are rejected."""
    f=lambda d: wrap180(engine.position(body,d,with_velocity=False).true_longitude-target)
    roots=_adaptive_roots(f,start,end,step)
    return [{'days':d,'longitude':engine.position(body,d).true_longitude,'motion':engine.position(body,d).motion,'body':body,'target':target,'root_kind':'LONGITUDE_CROSSING'} for d in roots if abs(f(d))<1e-4]

def moon_sun_phase_roots(engine,target,start,end,step=1):
    f=lambda d:wrap180(engine.position('MOON',d,with_velocity=False).true_longitude-engine.position('SUN',d,with_velocity=False).true_longitude-target)
    return [d for d in _adaptive_roots(f,start,end,step) if abs(f(d))<1e-4]
