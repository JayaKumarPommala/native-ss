"""A kinematic hypothesis using SS inputs only. Never imported by the engine."""
import cmath
from fractions import Fraction as Q
import json
import logging
import math

from ss_accuracy import lunar_phases as ph, lunar_resampling as rs, manda_karna as mk
from ss_accuracy import planet_rules as rules, ss_only as ss


LOG = logging.getLogger('ss.reflection')
RAD = math.pi/180
# +1 is the Sun line. -1 is the perpendicular line. 0 leaves the drift alone.
TRIALS = {'received':(0,0), 'along':(1,1), 'across':(-1,-1),
          'apse_along_node_across':(1,-1), 'apse_across_node_along':(-1,1),
          'apse_only':(1,0), 'node_only':(0,1)}


def response(rate,sun):
    if 2*sun==rate:
        raise ValueError('a stationary reflected vector has no periodic primitive')
    return float(rate/(2*sun-rate))


def epicycle(angle,witness):
    g = rules.correction('MOON','MANDA',0,angle,ss.wkey(witness))
    z = complex(1+g['kotiphala_jya']/mk.R,g['bhujaphala_jya']/mk.R)
    return z,float(g['epicycle_deg']/360),g['equation_deg']


def latitude(u,witness):
    return rules.latitude_from_stage('MOON',u,0,ss.wkey(witness))['latitude_arcmin']/60


def derive(profile='REPOSITORY',witness=mk.TABLE,n=960):
    if type(n) is not int or n<=0 or n%96:
        raise ValueError('sample whole jyā intervals')
    l,s,a,node = mk.rates(profile)
    ha,hn = response(a,s),response(node,s)
    first,transfer = [],[]
    for i in range(n):
        angle = Q(360*i,n)
        z,rho,_ = epicycle(angle,witness)
        if abs(ha*rho)>=abs(z):
            raise ValueError('outside convergent logarithm expansion')
        transfer.append(rho/z)
        first.append(math.tan(float(latitude(angle,witness))*RAD)*math.sin(float(angle)*RAD))
    if abs(sum(transfer).imag/n)>1e-14:
        raise ArithmeticError('asymmetric epicycle sampling')
    b1 = 2*math.fsum(first)/n
    d = ha*math.fsum(x.real for x in transfer)/n
    b = -hn*b1
    return dict(samples=n,apse_factor=ha,node_factor=hn,latitude_carrier=b1,
                along_log_range=d,along_evection_deg=d/RAD,
                along_lower=b,along_upper=0.,along_pole_first_order_deg=b*float(1-s/l)/(1+b1*b1)/RAD,
                triangle_gain=1.,disk_speed_gain=float(l/(l-2*s+a)),
                relative_speed_gain=float((l-s)/(l-2*s+a)))


def positions(jd,model):
    """Perturb only the extra vector. Zero response recovers tabular SS exactly."""
    time = jd-ph.AXIS+ph.ep.KALI_DAYS
    l,s,a,node = [(rate*time)%360 for rate in (ph.L,ph.S,ph.A,ph.N)]
    e = (l-2*s+a+180)%360
    t = 2*(s-node)%360
    z,rho,delta = epicycle(a-l,mk.TABLE)
    added = rho*model['apse_factor']*cmath.exp(-1j*RAD*float(e))
    directions = {}
    for sign in (0,1,-1):
        turn = cmath.phase(1+sign*added/z)/RAD
        lon = (float((l+delta)%360)+turn)%360
        u = (lon-float(node))%360
        original = float(latitude((l+delta-node)%360 if not sign else Q(str(u)),mk.TABLE))
        extra = model['along_lower']*math.sin((u-float(t))*RAD)
        for key,(apse,pole) in TRIALS.items():
            if apse!=sign:
                continue
            beta = math.atan(math.tan(original*RAD)+pole*extra)/RAD if pole else original
            directions[key] = (lon,beta,abs(z+sign*added))
    return directions


def summarize(rows):
    # Same fixed-clock joint fits as the previous 20-year archive.
    fit = ph.estimate([(jd,lon,pole) for jd,lon,lat,r,pole in rows])
    from invert import measure
    z = measure(rows)
    result = dict(samples=len(rows),evection_deg=fit['evection']['amplitude_deg'],
                  pole_deg=fit['inclination']['amplitude_deg'],
                  gain=abs(z['longitude']/z['radius']) if abs(z['radius'])>1e-5 else None)
    for k in ('longitude','radius','pole','lower','upper'):
        result[k] = [z[k].real,z[k].imag]
    return result


def window(year,model):
    data = {k:[] for k in TRIALS}
    for jd,_ in rs.grid(year):
        try:
            before,center,after = (positions(jd+offset,model) for offset in (-Q(1,8),0,Q(1,8)))
            for key in data:
                pole = ph.pole(before[key][:2],center[key][:2],after[key][:2])
                data[key].append((jd,*center[key],pole))
        except Exception:
            LOG.exception('SS_REFLECTION_FAILED year=%d jd=%s',year,jd)
            raise
    LOG.info('SS_REFLECTION year=%d dates=%d',year,len(data['received']))
    return {k:summarize(v) for k,v in data.items()}


def run():
    cases = {p:{w:derive(p,w) for w in ss.WITNESSES} for p in mk.COUNTS}
    model = cases['REPOSITORY'][mk.TABLE]
    return dict(historical_amplitudes_deg=None,derivation=cases,signs=TRIALS,
                windows={str(y):window(y,model) for y in rs.YEARS})


if __name__=='__main__':
    logging.basicConfig(level=logging.INFO)
    print(json.dumps(run(),allow_nan=False,indent=2))
