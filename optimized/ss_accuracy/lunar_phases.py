"""Sparse lunar observation analysis. No ephemeris imports or fitted engine inputs."""
import logging
import math

from . import epoch_rules as ep, manda_karna as mk, ss_only as ss
from .lunar_amplitudes import number

LOG = logging.getLogger(__name__)
AXIS = ep.AXES["R94_NOMINAL_JD"]
L,S,A,N = mk.rates("REPOSITORY")


def _reject(reason, **context):
    LOG.error("SS_LUNAR_INVALID reason=%s %s", reason,
              " ".join(f"{k}={v}" for k,v in context.items()))
    raise ValueError(reason)


def _numeric(x,field,index):
    try:
        return number(x)
    except (ValueError,OverflowError):
        _reject("expected finite number",field=field,index=index)


def half_disk():
    """X.9, 14–15. Width on the 12-digit drawing scale, not a dated observation."""
    return {d:(r["portion_kind"],int(r["portion_width_digits"]))
            for d in (90,270) for r in [ss.moon_bright(d,12)]}


def schedule(start,end):
    """Exact SS mean elongation octants in [start,end), using nominal JD."""
    start,end = _numeric(start,"start",0),_numeric(end,"end",1)
    if start > end:
        _reject("reversed schedule")
    step = 45/(L-S)
    origin = AXIS-ep.KALI_DAYS
    for k in range(math.ceil((start-origin)/step), math.ceil((end-origin)/step)):
        yield origin+k*step, k%8*45


def angles(jd):
    t = number(jd)-AXIS+ep.KALI_DAYS
    return tuple(float((speed*t+offset)%360) for speed,offset in
                 ((L,0),(L-S,0),(L-A,180),(2*(S-N),0)))


def direction(lon,lat):
    l,b = float(_numeric(lon,"longitude",0)),float(_numeric(lat,"latitude",1))
    if not 0 <= l < 360 or not -90 < b < 90:
        _reject("expected geocentric degrees")
    l,b = math.radians(l),math.radians(b)
    return math.cos(l)*math.cos(b),math.sin(l)*math.cos(b),math.sin(b)


def pole(before,center,after):
    """Acute ecliptic tilt from three directions equally spaced in time."""
    try:
        points = [tuple(d) for d in (before,center,after)]
        a,(x,y,z),b = [direction(*d) for d in points]
    except TypeError:
        _reject("expected three longitude and latitude pairs")
    for i,(left,right) in enumerate(zip(points,points[1:])):
        if not 0 < (float(right[0])-float(left[0]))%360 < 180:
            _reject("need distinct eastward lunar directions",interval=i)
    u,v,w = (q-p for p,q in zip(a,b))
    nx,ny,nz = y*w-z*v,z*u-x*w,x*v-y*u
    if nz <= 0:
        _reject("degenerate lunar pole")
    return math.degrees(math.atan2(math.hypot(nx,ny),nz))


def pair(angle):
    a = math.radians(angle)
    return math.cos(a),math.sin(a)


def solve(rows,values,*,channel="target",diagnostics=None):
    """Reorthogonalized QR. The final two columns must each add one dimension."""
    def dot(x,y):
        return math.fsum(a*b for a,b in zip(x,y,strict=True))

    try:
        rows,values = [tuple(row) for row in rows],list(values)
    except TypeError:
        _reject("expected design rows and response vector",channel=channel)
    count = len(rows)
    if count != len(values):
        _reject("response count mismatch",channel=channel,rows=count,values=len(values))
    n = len(rows[0]) if count else 0
    if count and n < 2:
        _reject("missing target columns",channel=channel)
    for idx,(row,value) in enumerate(zip(rows,values)):
        if len(row) != n:
            _reject("ragged design",channel=channel,index=idx)
        try:
            valid = math.isfinite(value) and all(math.isfinite(x) for x in row)
        except (TypeError,OverflowError):
            valid = False
        if not valid:
            _reject("nonfinite fit input",channel=channel,index=idx)

    basis,active = [],[]
    r = [[0.]*n for _ in range(n)]
    nuisance = 0

    def finish(status,result=None):
        info = dict(status=status,rows=count,columns=n,rank=len(basis),
                    nuisance_rank=nuisance,target_rank=len(basis)-nuisance)
        if diagnostics is not None:
            diagnostics[channel] = info
        LOG.info("SS_LUNAR_FIT channel=%s status=%s rows=%d columns=%d rank=%d "
                 "nuisance_rank=%d target_rank=%d",channel,status,count,n,len(basis),
                 nuisance,len(basis)-nuisance)
        return result

    if not count:
        return finish("NO_SAMPLES")

    for j,column in enumerate(zip(*rows,strict=True)):
        v = list(column)
        for _ in range(2):
            for i,q in enumerate(basis):
                c = dot(v,q)
                r[i][j] += c
                v = [a-c*b for a,b in zip(v,q)]
        norm = math.sqrt(dot(v,v))
        if norm < 1e-8*math.sqrt(count):
            LOG.debug("SS_LUNAR_DEPENDENT channel=%s column=%d norm=%.8g",channel,j,norm)
            # Redundant background terms may be dropped only at rounding precision.
            # Treat a weak but potentially independent term as ambiguous.
            if norm > 64*math.ulp(1.)*math.sqrt(count):
                return finish("ILL_CONDITIONED")
            continue
        r[len(basis)][j] = norm
        basis.append([x/norm for x in v])
        active.append(j)
        if j < n-2:
            nuisance += 1

    if count <= len(basis):
        return finish("INSUFFICIENT_SAMPLES")
    if len(basis)-nuisance != 2:
        return finish("TARGET_ALIASED")
    # Keep redundant nuisance coefficients zero. Neither target coefficient
    # depends on the choice of representative for a redundant nuisance column.
    x = [0.]*n
    for i in reversed(range(len(active))):
        j = active[i]
        x[j] = (dot(basis[i],values)-dot(r[i],x))/r[i][j]
    rms = math.sqrt(math.fsum((dot(row,x)-v)**2 for row,v in zip(rows,values))/count)
    result = dict(amplitude_deg=math.hypot(*x[-2:]),residual_rms_deg=rms)
    return finish("OK" if n==len(active) else "REDUNDANT_BACKGROUND",result)


def estimate(samples,*,sidebands=True,diagnostics=None):
    """(nominal JD, geocentric longitude, local pole tilt or None) in one frame.

    Optional diagnostics receives one decision per channel. No sample data is logged.
    """
    if not isinstance(sidebands,bool):
        _reject("expected boolean sidebands")
    data = []
    try:
        iterator = iter(samples)
    except TypeError:
        _reject("expected iterable of observations")
    for i,row in enumerate(iterator):
        try:
            jd,lon,tilt = row
        except (TypeError,ValueError):
            _reject("expected date longitude and optional tilt",index=i)
        jd = _numeric(jd,"jd",i)
        if data and jd <= data[-1][0]:
            _reject("need distinct increasing dates",index=i)
        lon = float(_numeric(lon,"longitude",i))
        if not 0 <= lon < 360:
            _reject("longitude outside [0,360)",index=i)
        if tilt is not None:
            tilt = float(_numeric(tilt,"tilt",i))
            if not 0 <= tilt <= 90:
                _reject("invalid pole angle",index=i)
        data.append((jd,lon,tilt))
    lon_rows,tilt_rows,residuals,tilts = [],[],[],[]
    if data:
        start = data[0][0]
        span = data[-1][0]-start or 1
    for jd,lon,tilt in data:
        l,d,m,t = angles(jd)
        base = [1.,float((jd-start)/span)]
        residuals.append((lon-l+180)%360-180)
        lon_rows.append(base+list(pair(m))+list(pair(2*d+m) if sidebands else ())+list(pair(2*d-m)))
        if tilt is not None:
            tilts.append(tilt)
            tilt_rows.append(base+list(pair(2*d+t))+list(pair(2*d-t) if sidebands else ())+list(pair(t)))
    if residuals and max(residuals)-min(residuals) >= 180:
        _reject("longitude residual crosses branch cut or spans half a turn")
    return dict(samples=len(data),
                evection=solve(lon_rows,residuals,channel="evection",diagnostics=diagnostics),
                inclination=solve(tilt_rows,tilts,channel="inclination",diagnostics=diagnostics))
