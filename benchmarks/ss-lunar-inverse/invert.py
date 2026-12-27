"""Diagnostic only. Infer individual harmonics, never feed Swiss data into SS."""
import cmath
import csv
from datetime import date
from fractions import Fraction as Q
import json
import logging
import math
from pathlib import Path

from ss_accuracy import lunar_phases as ph

HERE = Path(__file__).resolve().parent
LOG = logging.getLogger('ss.lunar.inverse')
RAD = math.pi/180
TRAIN = 2011
TEST = (*range(1500,2010,10),2021)
RATE = float(1-ph.S/ph.L)
SQUARE = float(2*ph.L/(ph.L-2*ph.S+ph.A))


def start(year):
    return Q('1721425.5')+date(year,1,1).toordinal()-1


def archive(year, source):
    origin = 2011 if year >= 2011 else 1800 if year >= 1800 else 1500
    lo,hi = start(year),start(year+10)
    prefix = HERE.parent
    with (prefix/f'ss-lunar-phases/resampled-{origin}.csv').open() as a, \
         (prefix/f'ss-lunar-coupling/geometry-{origin}.csv').open() as b:
        for x,y in zip(csv.DictReader(a),csv.DictReader(b),strict=True):
            jd = Q(x['jd_ut_fraction'])
            if jd != Q(y['jd_ut_fraction']):
                raise ValueError('date mismatch between direction and geometry')
            if lo <= jd < hi:
                r = y['ss_karna_over_R' if source=='ss' else 'swiss_au']
                yield (jd,float(x[source+'_lon']),float(y[source+'_lat_deg']),
                       float(r),float(x[source+'_pole']))


def daily(year,swe):
    """Direction and distance as inputs, Cartesian velocity pole for scoring."""
    flags = swe.FLG_MOSEPH | swe.FLG_TRUEPOS | swe.FLG_NONUT
    velocity = flags | swe.FLG_XYZ | swe.FLG_SPEED
    origin = start(year)
    for j in range(int(start(year+10)-origin)):
        jd = origin+j
        position,ps = swe.calc_ut(float(jd),swe.MOON,flags)
        state,vs = swe.calc_ut(float(jd),swe.MOON,velocity)
        if ps<0 or vs<0 or ps & flags != flags or vs & velocity != velocity:
            raise ArithmeticError(f'wrong Swiss flags at {jd}')
        x,y,z,u,v,w = state
        tilt = math.degrees(math.atan2(math.hypot(y*w-z*v,z*u-x*w),abs(x*v-y*u)))
        yield jd,*position[:3],tilt


def coefficient(values,angles):
    """Real series = Re(C exp(i angle)). Inputs in radians, evenly spaced dates."""
    n = len(values)
    weights = [1-math.cos(math.tau*j/(n-1)) for j in range(n)]
    norm = math.fsum(weights)
    avg = math.fsum(w*x for w,x in zip(weights,values,strict=True))/norm
    z = sum(w*(x-avg)*cmath.exp(-1j*a)
            for w,x,a in zip(weights,values,angles,strict=True))
    return 2*z/norm


def latitude_modes(u,t,b):
    """Fit tan(latitude) at u, u-T, u+T simultaneously with reorthogonalized QR."""
    columns = []
    for sign in (0,-1,1):
        for fn in (math.sin,math.cos):
            columns.append([fn(x+sign*y) for x,y in zip(u,t,strict=True)])

    def dot(x,y):
        return math.fsum(a*b for a,b in zip(x,y,strict=True))

    q,r = [],[[0.]*6 for _ in range(6)]
    for j,v in enumerate(columns):
        for _ in range(2):
            for i,basis in enumerate(q):
                d = dot(v,basis)
                r[i][j] += d
                v = [x-d*y for x,y in zip(v,basis)]
        norm = r[j][j] = math.sqrt(dot(v,v))
        if norm <= 1e-8*math.sqrt(len(v)):
            raise ValueError('latitude modes cannot be separated')
        q.append([x/norm for x in v])
    x = [0.]*6
    for i in reversed(range(6)):
        x[i] = (dot(q[i],b)-dot(r[i],x))/r[i][i]
    return tuple(complex(a,b) for a,b in zip(x[::2],x[1::2]))


def measure(rows):
    """Return complex coefficients. No velocity or pole data enter either proxy."""
    rows = list(rows)
    if len(rows)<3:
        raise ValueError('too few samples')
    step = rows[1][0]-rows[0][0]
    if step<=0 or any(b[0]-a[0]!=step for a,b in zip(rows,rows[1:])):
        raise ValueError('expected a regular increasing time grid')
    e,t,u,dl,b,r,p = [],[],[],[],[],[],[]
    for jd,lon,lat,distance,pole in rows:
        if (not all(map(math.isfinite,(lon,lat,distance,pole))) or distance<=0 or
                not 0<=lon<360 or not -90<lat<90 or not 0<=pole<=90):
            raise ValueError(f'invalid direction, distance or pole at {jd}')
        L,D,M,T = ph.angles(jd)
        node = float((ph.N*(jd-ph.AXIS+ph.ep.KALI_DAYS))%360)
        e.append((2*D-M)*RAD)
        t.append(T*RAD)
        u.append((lon-node)*RAD)
        dl.append(((lon-L+180)%360-180)*RAD)
        b.append(math.tan(lat*RAD))
        r.append(math.log(distance))
        p.append(pole*RAD)
    if max(dl)-min(dl)>=math.pi:
        raise ValueError('longitude residual crosses the branch cut')
    main,lower,upper = latitude_modes(u,t,b)
    return dict(samples=len(rows),longitude=coefficient(dl,e),radius=coefficient(r,e),
                pole=coefficient(p,t),main=main,lower=lower,upper=upper)


def tilt(main,lower):
    if abs(main)<1e-10:
        raise ValueError('undefined node orientation')
    return RATE*lower.conjugate()*(main/abs(main))/(1+abs(main)**2)


def score(values,gain):
    lon,pole = values['longitude'],values['pole']
    radius = values['radius']
    result = dict(samples=values['samples'],evection_deg=abs(lon)/RAD,pole_deg=abs(pole)/RAD,
                  log_radius=abs(radius),lower_tangent=abs(values['lower']),
                  upper_tangent=abs(values['upper']))
    for name,predicted,actual in (
            ('range',gain*radius,lon),('square',1j*SQUARE*radius,lon),
            ('latitude',tilt(values['main'],values['lower']),pole)):
        result[name+'_deg'] = abs(predicted)/RAD
        result[name+'_vector_error_deg'] = abs(predicted-actual)/RAD
        result[name+'_amplitude_error_deg'] = abs(abs(predicted)-abs(actual))/RAD
    return result


def calibrate(values):
    if abs(values['radius'])<1e-8:
        raise ValueError('unresolved range signal')
    return values['longitude']/values['radius']


def record(year,values,gain):
    row = dict(year=year,**score(values,gain))
    for key,z in values.items():
        if key!='samples':
            row[key+'_real'],row[key+'_imag'] = z.real,z.imag
    LOG.info('SS_INVERSE year=%d count=%d E_error_deg=%.7g T_error_deg=%.7g',
             year,row['samples'],row['range_vector_error_deg'],row['latitude_vector_error_deg'])
    return row


def summarize(rows):
    report = dict(samples=sum(row['samples'] for row in rows),decades=len(rows))
    for k in ('evection_deg','pole_deg','range_deg','latitude_deg','range_amplitude_error_deg',
              'range_vector_error_deg','latitude_amplitude_error_deg','latitude_vector_error_deg',
              'square_vector_error_deg','lower_tangent','upper_tangent'):
        values = [row[k] for row in rows]
        report[k] = dict(min=min(values),max=max(values),mean=math.fsum(values)/len(values),
                         max_start=rows[values.index(max(values))]['year'])
    return report


def run():
    train = measure(archive(TRAIN,'swiss'))
    gain = calibrate(train)
    controls = (1500,1510,1800,1810,2011,2021)
    ss = [record(y,measure(archive(y,'ss')),gain) for y in controls]
    matched = [record(y,measure(archive(y,'swiss')),gain) for y in controls]
    import swisseph as swe
    tests = [record(y,measure(daily(y,swe)),gain) for y in TEST]
    report = dict(training_start=TRAIN,training_samples=train['samples'],
                  empirical_gain=dict(real=gain.real,imag=gain.imag,magnitude=abs(gain),
                                      phase_deg=math.degrees(cmath.phase(gain))),
                  historical_amplitudes_deg=None,backend=swe.version+' Moshier',
                  fixed_speed_ratio=RATE,square_control=SQUARE,
                  swiss=summarize(tests),native_control=summarize(ss),matched_swiss=summarize(matched))
    for name,rows in [('decades',tests),('native',ss),('matched',matched),('calibration',[record(TRAIN,train,gain)])]:
        with (HERE/(name+'.csv')).open('w',newline='') as f:
            writer = csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
            writer.writeheader()
            writer.writerows(rows)
    (HERE/'summary.json').write_text(json.dumps(report,indent=2,allow_nan=False)+'\n')


if __name__=='__main__':
    logging.basicConfig(level=logging.INFO)
    try:
        run()
    except Exception:
        LOG.exception('SS_INVERSE_FAILED')
        raise
