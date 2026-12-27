"""Independent SS joint-displacement diagnostics. No ephemeris imports or calibration."""
from bisect import bisect_left
import cmath
from fractions import Fraction as Q
import logging
import math

from diagnostics import event,main,require,stage
import displacement as prev
from ss_accuracy import lunar_axes, manda_karna as mk, lunar_resampling as rs, ss_only as ss

TAU = math.tau
STEP = TAU/96
R = float(mk.R)
HI,LO = [float(Q(v)/360) for v in mk.rules.MP['MOON']]
PARALLAX = lunar_axes.CIRCUITS['moon']/lunar_axes.CIRCUITS['sun']
TRIALS = ('received','angle','radial','joint','lunar_axis_ss','lunar_axis_joint')
AXIS = ('lunar_axis_ss','lunar_axis_joint')


def jy(a,table):
    """Signed linear SS table, in radians at the boundary of this experiment."""
    t = (a/STEP)%96
    sign = -1 if t>=48 else 1
    t %= 48
    t = min(t,48-t)
    i = min(23,int(t))
    return sign*(table[i]+(table[i+1]-table[i])*(t-i))/R


def arc(b,table):
    v = abs(b)*R
    require(v<=R,'INVERSE_DOMAIN',jya=v)
    i = max(0,bisect_left(table,v)-1)
    return math.copysign(STEP*(i+(v-table[i])/(table[i+1]-table[i])),b)


def triangle(m,scale,table):
    """m is measured from perigee. Recompute both components after every shift."""
    require(scale>0 and math.isfinite(scale),'BAD_RADIAL_SCALE',scale=str(scale))
    a = math.pi-m
    j,k = jy(a,table),jy(a+math.pi/2,table)
    rho = scale*(HI-(HI-LO)*abs(j))
    b,c = rho*j,rho*k
    return complex(math.log(math.hypot(1+c,b)),arc(b,table)),rho


def trial(m,x,w,h,kind,sign=1,limit=24):
    require(kind in TRIALS and sign in (1,-1) and 0<=h<1,'BAD_TRIAL',trial=kind,sign=sign)
    table = mk.exact.TABLES[ss.wkey(w)]
    if kind=='received':
        value,rho = triangle(m,1.,table)
        return value,rho,0.,0
    current = x
    for i in range(1,limit+1):
        vector = 1-sign*h*cmath.exp(2j*current)
        delta = 0. if kind=='radial' else cmath.phase(vector)
        scale = 1. if kind in ('angle','lunar_axis_ss') else abs(vector)
        z,rho = triangle(m-delta,scale,table)
        if kind not in AXIS:
            return z,rho,delta,i
        # In the solar frame the Moon has argument L-S+delta_manda.
        d = m+math.pi-x
        updated = x+cmath.phase(1-PARALLAX*cmath.exp(z+1j*d))
        if abs(updated-current)<1e-13:
            return z,rho,delta,i
        current = updated
    require(False,'AXIS_NONCONVERGENCE',trial=kind,m=m,x=x,iterations=limit)


def bounds(w):
    """Conservative geometric bounds. No empirical coefficient enters either."""
    table = mk.exact.TABLES[ss.wkey(w)]
    slopes = [(b-a)/(R*STEP) for a,b in zip(table,table[1:])]
    inv = 1/min(s for a,s in zip(table,slopes) if a<=R*HI)
    lipschitz = math.hypot(math.sqrt(2)/(1-HI),inv)
    width = (HI-LO)/2
    carrier = prev.carrier(w)
    radial = lipschitz*width
    angular = HI*max(slopes)*lipschitz
    return dict(carrier_upper=carrier['positive_upper'],radial_half_bound=radial,
                solar_angle_positive_limit=carrier['positive_upper']+2*radial,
                angular_lipschitz=angular,peak_shift_rad=math.asin(prev.angular_response('REPOSITORY')),
                reference_joint_norm_limit=radial+angular*math.asin(prev.angular_response('REPOSITORY')))


def evaluate(points,w,profile,trials,window=False,sign=1):
    h = prev.angular_response(profile)
    data = {k:[] for k in trials}
    es = []
    stats = {k:dict(outside=0,iterations=0,rho_min=1.,rho_max=0.,peak_shift_deg=0.) for k in trials}
    for m,x in points:
        es.append(m-2*x)
        for name in trials:
            z,rho,delta,iters = trial(m,x,w,h,name,sign)
            item = stats[name]
            item['rho_min'] = min(item['rho_min'],rho)
            item['rho_max'] = max(item['rho_max'],rho)
            item['outside'] += int(rho<LO-1e-14 or rho>HI+1e-14)
            item['peak_shift_deg'] = max(item['peak_shift_deg'],math.degrees(abs(delta)))
            item['iterations'] = max(item['iterations'],iters)
            data[name].append(z)
    for name,values in data.items():
        a,b = prev.modes(values,es,window=window)
        stats[name].update(prev.pack(a,b),samples=len(es))
        if name in ('received','angle','lunar_axis_ss'):
            require(stats[name]['outside']==0,'SS_SIZE_RANGE',trial=name)
    return stats


def balanced(n,w=mk.TABLE,profile='REPOSITORY',sign=1,trials=TRIALS):
    require(type(n) is int and n>=24 and n%4==0,'BAD_GRID',n=n)
    return evaluate(((TAU*i/n,TAU*j/n) for i in range(n) for j in range(n)),
                    w,profile,trials,sign=sign)


def dates(year):
    for jd,d in rs.grid(year):
        m,elongation,x,e = prev.at_date(jd)
        require(d==elongation,'PHASE_DATE',year=year,jd=str(jd))
        yield math.radians(m),math.radians(x)


def predict():
    results = dict(historical_amplitudes=None,ratio=PARALLAX,h=prev.angular_response('REPOSITORY'),
                   bounds={},grids={},windows={})
    for w in ss.WITNESSES:
        with stage('bounds',witness=w):
            results['bounds'][w] = bounds(w)
        for profile in mk.COUNTS:
            key = w+'_'+profile
            with stage('balanced',profile=profile,witness=w):
                pair = results['grids'][key] = {}
                for n in ([96,192,384] if w==mk.TABLE and profile=='REPOSITORY' else [96,192]):
                    pair[str(n)] = balanced(n,w,profile)
                    event('GRID',n=n,profile=profile,witness=w,max_iterations=max(t['iterations'] for t in pair[str(n)].values()))
    results['reversed'] = balanced(192,sign=-1)
    for y in rs.YEARS:
        with stage('dated',year=y):
            win = evaluate(dates(y),mk.TABLE,'REPOSITORY',TRIALS,window=True)
            results['windows'][str(y)] = win
            for name,row in win.items():
                event('SS_WINDOW',year=y,trial=name,positive=row['positive_size'],negative=row['negative_size'],
                      outside=row['outside'],samples=row['samples'])
    for name,row in results['grids'][mk.TABLE+'_REPOSITORY']['384'].items():
        if row['outside']:
            event('EXPERIMENT_ONLY',logging.WARNING,trial=name,outside=row['outside'],samples=row['samples'])
    return results


if __name__=='__main__':
    main(predict)
