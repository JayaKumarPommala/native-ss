"""SS mandocca displacement experiment. No ephemeris inputs or calibrated values."""
import cmath
from fractions import Fraction as Q
import logging
import math

from ss_accuracy import lunar_phases as ph, lunar_resampling as rs, manda_karna as mk
from ss_accuracy import ss_only as ss
from diagnostics import event,finite,main,require,stage

RAD = math.pi/180
SIGNS = {'received':0,'along':1,'across':-1}


def angle_phase(m,d,x):
    # x is Sun minus apogee, not Sun minus perigee. Compare the two E identities.
    err = float((2*d-m-(m-2*x)+180)%360-180)
    require(abs(err)<1e-9,'E_PHASE_MISMATCH',error_deg=err)
    return (m-2*x)%360


def shift(x,sign,h):
    require(sign in (-1,0,1) and abs(h)<1,'INVALID_DISPLACEMENT',sign=sign,h=h)
    return cmath.phase(1-sign*h*cmath.exp(2j*x))


def angular_response(profile):
    l,s,a,_ = mk.rates(profile)
    require(2*s>a>0 and l>a,'INVALID_APSIS_RATE',profile=profile)
    return float(a/(2*s-a))


def signal(m,w):
    g = mk.geometry(180-m,w)
    r = float(g['karna']/mk.R)
    require(r>0 and math.isfinite(r),'INVALID_RANGE',m_deg=float(m),witness=w)
    return complex(math.log(r),finite(math.radians(g['manda_deg']),'manda_deg'))


def pack(a,b):
    return dict(positive=[a.real,a.imag],negative=[b.real,b.imag],
                positive_size=abs(a),negative_size=abs(b),
                longitude_deg=abs(a-b.conjugate())/RAD,
                log_range=abs(a+b.conjugate()))


def modes(values,angles,window=False):
    n = len(values)
    require(n==len(angles) and n>=4,'INVALID_GRID',points=n,angles=len(angles))
    weights = [math.sin(math.pi*j/(n-1))**2 for j in range(n)] if window else [1.]*n
    norm = math.fsum(weights)
    avg = sum(w*v for w,v in zip(weights,values))/norm if window else 0
    a = b = 0j
    for j,(v,angle,w) in enumerate(zip(values,angles,weights)):
        finite(abs(v),'joint_signal',row=j)
        u = cmath.exp(1j*finite(angle,'phase',row=j))
        a += w*(v-avg)*u.conjugate()
        b += w*(v-avg)*u
    return a/norm,b/norm


def quadrature_error(w,n):
    """Conservative Lipschitz error of either discrete first coefficient."""
    table = mk.exact.TABLES[ss.wkey(w)]
    hi,lo = [float(Q(v)/360) for v in mk.rules.MP['MOON']]
    r = float(mk.R)
    step = math.pi/48
    slopes = [(b-a)/(step*r) for a,b in zip(table,table[1:])]
    jprime = max(slopes)
    invprime = 1/min(k for a,k in zip(table,slopes) if a<=hi*r)
    component = (hi+hi-lo)*jprime
    radial = math.sqrt(2)*component/(1-hi)
    derivative = math.hypot(radial,invprime*component)
    maxlog = max(-math.log1p(-hi),math.log1p(math.sqrt(2)*hi))
    size = math.hypot(maxlog,invprime*hi)
    return (derivative+size)*math.pi/(2*n)


def carrier(w,n=3840):
    require(type(n) is int and n>=96 and n%96==0,'INVALID_GRID',points=n)
    points = [Q(360*j,n) for j in range(n)]
    a,b = modes([signal(m,w) for m in points],[math.radians(m) for m in points])
    err = quadrature_error(w,n)
    require(abs(a.imag)<1e-12 and abs(b.imag)<1e-12,'CARRIER_SYMMETRY',witness=w)
    return dict(samples=n,**pack(a,b),quadrature_bound=err,positive_upper=abs(a)+err,
                negative_upper=abs(b)+err,rotation_ratio=abs(a/b))


def transfer(f,n=960):
    """Uniform relative angle x=S-A. f(x) is an apogee shift in radians."""
    samples = [math.tau*j/n for j in range(n)]
    shifts = [finite(f(x),'displacement',row=j) for j,x in enumerate(samples)]
    h = sum(cmath.exp(1j*(2*x-y)) for x,y in zip(samples,shifts))/n
    require(abs(h)<=1+1e-12,'TRANSFER_NORM',magnitude=abs(h))
    return h


def theory(w,c,profile):
    a,b = (complex(*c[k]) for k in ('positive','negative'))
    l,s,apsis,_ = mk.rates(profile)
    h = angular_response(profile)
    result = {}
    for name,sign in SIGNS.items():
        g = transfer(lambda x:shift(x,sign,h))
        if not sign:
            require(abs(g)<1e-12,'UNSHIFTED_LEAK',magnitude=abs(g))
            g = 0j
        result[name] = dict(transfer=[g.real,g.imag],peak_shift_deg=math.asin(abs(sign*h))/RAD,
                            **pack(a*g,b*g.conjugate()))
    return dict(witness=w,profile=profile,axis_days=float(180/(s-apsis)),
                evection_days=float(360/(l-2*s+apsis)),h=h,trials=result)


def at_date(jd):
    t = jd-ph.AXIS+ph.ep.KALI_DAYS
    l,s,a = [(rate*t)%360 for rate in (ph.L,ph.S,ph.A)]
    m,d,x = (l-a-180)%360,(l-s)%360,(s-a)%360
    e = angle_phase(m,d,x)
    require(e==(l-2*s+a+180)%360,'E_EPOCH_MISMATCH',jd=str(jd))
    return m,d,x,e


def harmonic(rows):
    """Least squares with intercept. Output is the amplitude at the fixed SS clock."""
    values = [(math.cos(r['axis_deg']*RAD),math.sin(r['axis_deg']*RAD),r['offset_deg']) for r in rows]
    require(len(values)>=4,'APOGEE_COUNT',count=len(values))
    def center(xs):
        avg = math.fsum(xs)/len(xs)
        return [x-avg for x in xs]
    x,y,z = [center(xs) for xs in zip(*values)]
    def dot(a,b):
        return math.fsum(u*v for u,v in zip(a,b))
    xx,xy,yy,xz,yz = dot(x,x),dot(x,y),dot(y,y),dot(x,z),dot(y,z)
    det = xx*yy-xy*xy
    require(det>1e-10*len(rows)**2,'APOGEE_RANK',det=det)
    c,s = (yy*xz-xy*yz)/det,(xx*yz-xy*xz)/det
    rms = math.sqrt(math.fsum((v-c*p-s*q)**2 for p,q,v in zip(x,y,z))/len(rows))
    return dict(count=len(rows),cos_deg=c,sin_deg=s,amplitude_deg=math.hypot(c,s),residual_rms_deg=rms)


def native_peaks(year,sign,h):
    """At a distance maximum the shifted apogee and mean Moon coincide."""
    from datetime import date
    origin = ph.AXIS-ph.ep.KALI_DAYS
    start = date(year,1,1).toordinal()+Q('1721424.5')-origin
    stop = date(year+20,1,1).toordinal()+Q('1721424.5')-origin
    speed = ph.L-ph.A
    require(float(speed)>2*float(ph.S-ph.A)*abs(h)/(1-abs(h)),'NONMONOTONE_ANOMALY')
    events = []
    for k in range(math.floor(start*speed/360),math.ceil(stop*speed/360)+1):
        center = 360*k/speed
        x0 = float(((ph.S-ph.A)*center)%360)
        def x_at(dt):
            return x0+float(ph.S-ph.A)*dt
        def residual(dt):
            return float(speed)*dt-shift(x_at(dt)*RAD,sign,h)/RAD
        lo,hi = -1.,1.
        require(residual(lo)<0<residual(hi),'APOGEE_BRACKET',cycle=k)
        for _ in range(50):
            mid = (lo+hi)/2
            if residual(mid)>0:
                hi = mid
            else:
                lo = mid
        dt = (lo+hi)/2
        require(abs(residual(dt))<1e-10,'APOGEE_ROOT',cycle=k)
        if start<=center+Q(str(dt))<stop:
            events.append(dict(axis_deg=(2*x_at(dt))%360,offset_deg=shift(x_at(dt)*RAD,sign,h)/RAD))
    return harmonic(events)


def series(year):
    h = angular_response('REPOSITORY')
    values = {name:[] for name in SIGNS}
    es,xs,shifts = [],[],{name:[] for name in SIGNS}
    for j,(jd,d_grid) in enumerate(rs.grid(year)):
        try:
            m,d,x,e = at_date(jd)
            require(d==d_grid,'DATE_PHASE_MISMATCH',jd=str(jd))
            es.append(math.radians(e))
            xs.append(2*math.radians(x))
            for name,sign in SIGNS.items():
                delta = shift(math.radians(x),sign,h)
                shifts[name].append(complex(delta))
                values[name].append(signal((m-Q(str(delta/RAD)))%360,mk.TABLE))
        except Exception:
            event('SAMPLE_FAILED',logging.ERROR,year=year,jd=str(jd),row=j)
            raise
    result = {}
    for name,rows in values.items():
        a,b = modes(rows,es,window=True)
        rotation = 2*modes(shifts[name],xs,window=True)[0]
        result[name] = dict(**pack(a,b),apse_harmonic_deg=abs(rotation)/RAD,
                            apogees=native_peaks(year,SIGNS[name],h))
        event('WINDOW',year=year,trial=name,samples=len(rows),positive=abs(a),negative=abs(b))
    return dict(samples=len(es),trials=result)


def predict():
    carriers,tests,windows = {},{},{}
    for w in ss.WITNESSES:
        with stage('carrier',witness=w):
            c = carriers[w] = carrier(w)
            tests[w] = {p:theory(w,c,p) for p in mk.COUNTS}
            event('BOUND',witness=w,upper=c['positive_upper'],ratio=c['rotation_ratio'])
    for year in rs.YEARS:
        with stage('dated_ss',year=year):
            windows[str(year)] = series(year)
    return dict(carriers=carriers,balanced=tests,windows=windows,historical_amplitudes=None)


if __name__=='__main__':
    main(predict)
