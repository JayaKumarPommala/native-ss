"""Sparse lunar observation analysis. No ephemeris imports or fitted engine inputs."""
from fractions import Fraction as Q
import math

from . import epoch_rules as ep, manda_karna as mk, ss_only as ss
from .lunar_amplitudes import number

AXIS = ep.AXES["R94_NOMINAL_JD"]
L,S,A,N = mk.rates("REPOSITORY")


def half_disk():
    """X.9, 14–15. Width on the 12-digit drawing scale, not a dated observation."""
    return {d:(r["portion_kind"],int(r["portion_width_digits"]))
            for d in (90,270) for r in [ss.moon_bright(d,12)]}


def schedule(start,end):
    """Exact SS mean elongation octants in [start,end), using nominal JD."""
    start,end = number(start),number(end)
    step = 45/(L-S)
    origin = AXIS-ep.KALI_DAYS
    for k in range(math.ceil((start-origin)/step), math.ceil((end-origin)/step)):
        yield origin+k*step, k%8*45


def angles(jd):
    t = number(jd)-AXIS+ep.KALI_DAYS
    return tuple(float((speed*t+offset)%360) for speed,offset in
                 ((L,0),(L-S,0),(L-A,180),(2*(S-N),0)))


def direction(lon,lat):
    l,b = map(lambda x:float(number(x)),(lon,lat))
    if not 0 <= l < 360 or not -90 < b < 90:
        raise ValueError("expected geocentric degrees")
    l,b = math.radians(l),math.radians(b)
    return math.cos(l)*math.cos(b),math.sin(l)*math.cos(b),math.sin(b)


def pole(before,center,after):
    """Acute ecliptic tilt from three directions equally spaced in time."""
    a,(x,y,z),b = [direction(*d) for d in (before,center,after)]
    u,v,w = (q-p for p,q in zip(a,b))
    nx,ny,nz = y*w-z*v,z*u-x*w,x*v-y*u
    if nz <= 0:
        raise ValueError("need distinct eastward lunar directions")
    return math.degrees(math.atan2(math.hypot(nx,ny),nz))


def pair(angle):
    a = math.radians(angle)
    return math.cos(a),math.sin(a)


def solve(rows,values):
    """Small QR decomposition with reorthogonalization. Decline singular designs."""
    def dot(x,y):
        return math.fsum(a*b for a,b in zip(x,y))
    n = len(rows[0])
    if len(rows) <= n or len(values) != len(rows):
        return None
    basis = []
    r = [[0.]*n for _ in range(n)]
    for j,column in enumerate(zip(*rows)):
        v = list(column)
        for _ in range(2):
            for i,q in enumerate(basis):
                c = dot(v,q)
                r[i][j] += c
                v = [a-c*b for a,b in zip(v,q)]
        norm = math.sqrt(dot(v,v))
        if norm < 1e-8*math.sqrt(len(v)):
            return None
        r[j][j] = norm
        basis.append([x/norm for x in v])
    x = [0.]*n
    for i in reversed(range(n)):
        x[i] = (dot(basis[i],values)-dot(r[i],x))/r[i][i]
    rms = math.sqrt(math.fsum((dot(row,x)-v)**2 for row,v in zip(rows,values))/len(values))
    return dict(amplitude_deg=math.hypot(*x[-2:]), residual_rms_deg=rms)


def estimate(samples,*,sidebands=True):
    """(nominal JD, geocentric longitude, local pole tilt or None) in one frame.

    The two targets are last in each design. A missing or aliased channel stays null.
    """
    if not samples:
        return dict(samples=0,evection=None,inclination=None)
    time = [number(row[0]) for row in samples]
    if any(b <= a for a,b in zip(time,time[1:])):
        raise ValueError("need distinct increasing dates")
    span = time[-1]-time[0] or 1
    lon_rows,tilt_rows,residuals,tilts = [],[],[],[]
    for jd,(_,lon,tilt) in zip(time,samples):
        l,d,m,t = angles(jd)
        base = [1.,float((jd-time[0])/span)]
        lon = float(number(lon))
        if not 0 <= lon < 360:
            raise ValueError("longitude outside [0,360)")
        residuals.append((lon-l+180)%360-180)
        lon_rows.append(base+list(pair(m))+list(pair(2*d+m) if sidebands else ())+list(pair(2*d-m)))
        if tilt is not None:
            tilt = float(number(tilt))
            if not 0 <= tilt <= 90:
                raise ValueError("invalid pole angle")
            tilts.append(tilt)
            tilt_rows.append(base+list(pair(2*d+t))+list(pair(2*d-t) if sidebands else ())+list(pair(t)))
    if max(residuals)-min(residuals) >= 180:
        raise ValueError("longitude residual crosses branch cut or spans half a turn")
    return dict(samples=len(samples),evection=solve(lon_rows,residuals),
                inclination=solve(tilt_rows,tilts) if tilt_rows else None)
