"""SS II and IV distance audit. All tabular inputs are independent of Swiss."""
import cmath
from fractions import Fraction as Q
import logging
import math

from diagnostics import event, main, require, stage
import displacement as prev
from ss_accuracy import manda_karna as mk, ss_only as ss, lunar_resampling as rs

MODELS = ('triangle', 'projected', 'motion', 'derivative')
MEAN = float(mk.rates('REPOSITORY')[0])


def state(m, witness=mk.TABLE, profile='REPOSITORY'):
    """m in degrees from perigee. The inherited segment convention applies at knots."""
    l, _, a, _ = mk.rates(profile)
    u = (180-m) % 360
    w = ss.wkey(witness)
    g = mk.geometry(u, witness)
    sample = mk.exact.sine_sample(u, w)
    i = sample['segment_index']
    table = mk.exact.TABLES[w]
    hi, lo = [Q(p)/360 for p in mk.rules.MP['MOON']]
    j = sample['normalized_sine']
    rho = hi-(hi-lo)*abs(j)
    step = Q(table[i+1]-table[i], 225)
    signed = step if 90 <= u < 270 else -step
    # II.47–49 uses one difference and the current circumference.
    v = 1 + (l-a)/l * signed * rho
    # Local derivative of the tabulated II.39 arc, for diagnosis only.
    # Use the same folded segment at a knot. The derivative there is ambiguous.
    inverse = next(k for k in range(24) if abs(g['bhujaphala']) <= table[k+1])
    gain = Q(225, table[inverse+1]-table[inverse])
    dv = 1 + (l-a)/l * signed * (hi-2*(hi-lo)*abs(j)) * gain
    k = g['karna']/mk.R
    require(min(k,v,dv)>0, 'NONPOSITIVE_RATIO', anomaly=str(u))
    arc = math.radians(g['manda_deg'])
    projected = math.radians(g['projected_manda_deg'])
    return dict(k=float(k), speed=float(v), local_speed=float(dv), arc=arc, projected=projected,
                disk_k=float(g['disk_arcmin']), disk_speed=float(mk.iv.M0*v))


def signals(s):
    """Separately evaluate both commentary readings and two sensitivity checks."""
    r = math.log(s['k'])
    return dict(triangle=complex(r,s['arc']), projected=complex(r,s['projected']),
                motion=complex(-math.log(s['speed']),s['arc']),
                derivative=complex(-math.log(s['local_speed']),s['arc']))


def pair(values, phases, window=False):
    """Two direct complex sums cross-checked by independent real sine/cosine projections."""
    plus, minus = prev.modes(values, phases, window=window)
    n = len(values)
    weights = [math.sin(math.pi*i/(n-1))**2 for i in range(n)] if window else [1.]*n
    total = math.fsum(weights)
    def scalar(data):
        center = math.fsum(w*v for w,v in zip(weights,data))/total if window else 0.
        def project(fn):
            return 2*math.fsum(w*(v-center)*fn(t) for w,v,t in zip(weights,data,phases))/total
        return complex(project(math.cos), -project(math.sin))
    r = scalar([z.real for z in values])
    b = scalar([z.imag for z in values])
    error = max(abs(plus-(r+1j*b)/2), abs(minus-(r-1j*b).conjugate()/2))
    require(error<1e-12, 'ROTATION_MISMATCH', error=error)
    return dict(**prev.pack(plus,minus), scalar_error=error)


def closure(values, phases, window=False):
    # In speed-derived distance units, the real-part difference is log(k * v).
    diff = [complex(x.real-y.real,0.) for x,y in zip(values['triangle'],values['motion'],strict=True)]
    return pair(diff,phases,window)['log_range']


def sample(n, witness=mk.TABLE, profile='REPOSITORY'):
    require(type(n) is int and n>=96 and n%96==0, 'GRID_SIZE', n=n)
    # Midpoints keep quadrantal choices and tabular knots out of the uniform integral.
    ms = [Q(180*(2*i+1),n) for i in range(n)]
    states = [state(m,witness,profile) for m in ms]
    series = [signals(s) for s in states]
    values = {k:[s[k] for s in series] for k in MODELS}
    m = [math.radians(t) for t in ms]
    maxima = {}
    for key,fn in (
        ('disk_gap_arcmin',lambda s:s['disk_speed']-s['disk_k']),
        ('angular_gap_arcmin',lambda s:math.degrees(s['projected']-s['arc'])*60),
        ('relative_gap',lambda s:s['speed']*s['k']-1),
        ('speed_gap_arcmin_day',lambda s:(s['local_speed']-s['speed'])*float(mk.rates(profile)[0])*60)):
        gaps = [fn(s) for s in states]
        idx = max(range(n),key=lambda i:abs(gaps[i]))
        maxima[key] = dict(signed_peak=gaps[idx], m_deg=float(ms[idx]),
                           rms=math.sqrt(math.fsum(x*x for x in gaps)/n))
    # Separate the product measure. At fixed M all four signals are invariant in D.
    d = [math.tau*i/96 for i in range(96)]
    averages = [sum(cmath.exp(sign*2j*x) for x in d)/len(d) for sign in (-1,1)]
    modes = {}
    for key,z in values.items():
        primary = pair(z,m)
        # E=2D-M reverses the M sign in each exponent.
        a = complex(*primary['negative'])*averages[0]
        b = complex(*primary['positive'])*averages[1]
        require(max(abs(a),abs(b))<1e-14,'SOLAR_LEAK',model=key)
        modes[key] = dict(M=primary,E=prev.pack(a,b))
    return dict(n=n,elongations=len(d),delta=maxima,models=modes,closure_M=closure(values,m))


def dated(year):
    samples = {k:[] for k in MODELS}
    angles = {'M':[], 'E':[]}
    for jd,elongation in rs.grid(year):
        m,d,_,e = prev.at_date(jd)
        require(d==elongation,'PHASE_DATE',jd=str(jd))
        angles['M'].append(math.radians(m))
        angles['E'].append(math.radians(e))
        for key,z in signals(state(m)).items():
            samples[key].append(z)
    result = dict(samples=len(angles['M']))
    for key,phases in angles.items():
        result[key] = {model:pair(z,phases,True) for model,z in samples.items()}
        result[key]['closure'] = closure(samples,phases,True)
    return result


def predict():
    grids, windows = {}, {}
    for witness in ss.WITNESSES:
        for profile in mk.COUNTS:
            with stage('independent',witness=witness,profile=profile):
                rows = grids[witness+'_'+profile] = {}
                for n in (960,3840):
                    r = rows[str(n)] = sample(n,witness,profile)
                    event('DISTANCE_GAP',logging.WARNING,witness=witness,profile=profile,
                          n=n,**r['delta']['disk_gap_arcmin'])
    for y in rs.YEARS:
        with stage('dated',year=y):
            r = windows[str(y)] = dated(y)
            event('WINDOW',year=y,samples=r['samples'],closure_M=r['M']['closure'],closure_E=r['E']['closure'])
    anchors = {str(m):state(Q(m)) for m in (0,45,90,135,180,225,270,315)}
    return dict(grids=grids,windows=windows,anchors=anchors,historical_amplitudes=None)


if __name__=='__main__':
    main(predict)
