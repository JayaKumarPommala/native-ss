"""SS II motion and two-direction diagnostics. No ephemeris or calibration input."""
import cmath
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction as Q
import json
import logging
import math

from ss_accuracy import gati, lunar_phases as ph, manda_karna as mk
from ss_accuracy import planet_rules as p, ss_only as ss

LOG = logging.getLogger('ss.turns')
R = mk.R
CLASSES = ('VAKRĀ','ATIVAKRĀ','VIKALĀ','MANDĀ','MANDATARĀ','SAMĀ','ŚĪGHRATARĀ','ŚĪGHRĀ')
EXPERIMENTS = ('B_only','C_only','both','projected_arc')


def split(r,l):
    """r,l = complex coefficients with real signal Re(c exp(i theta))."""
    return (r+1j*l)/2,(r-1j*l).conjugate()/2


def metrics(plus,minus):
    r,l = plus+minus.conjugate(),(plus-minus.conjugate())/1j
    return dict(positive=[plus.real,plus.imag],negative=[minus.real,minus.imag],
                positive_size=abs(plus),negative_size=abs(minus),
                log_radius=abs(r),longitude_deg=math.degrees(abs(l)),
                gain=abs(l/r) if abs(r)>1e-12 else None)


class Modes:
    """Accumulate Z = log radius + i longitude in the two rotating bases."""
    def __init__(self):
        self.count = 0
        self.plus = self.minus = 0j

    def add(self,z,turn):
        self.count += 1
        self.plus += z*turn.conjugate()
        self.minus += z*turn

    def finish(self):
        if not self.count:
            raise ValueError('empty angle grid')
        return metrics(self.plus/self.count,self.minus/self.count)


def phases(n):
    if type(n) is not int or n<24 or n%4:
        raise ValueError('use at least 24 samples in full quadrants')
    return [(Q(360*i,n),cmath.exp(1j*math.tau*i/n)) for i in range(n)]


def lunar_stage(m,w):
    return p.correction('MOON','MANDA',0,180-m,ss.wkey(w))


def motion(m,w):
    """At a specified lunar anomaly, apply the existing II.47–49 rate twice per day."""
    t = (m-180)/(ph.L-ph.A)
    def rate(k):
        s = p.planet_trace(t+Q(k,2)-ph.ep.KALI_DAYS,'KALI_CIVIL_AHARGANA','MOON',
                           ss.wkey(w),motion_radius='TRIJYA')
        if s['mean_state']['sighrocca_deg'] is not None or set(s['stages'])!={'single_manda'}:
            raise AssertionError('unexpected lunar stage')
        return s['traditional_motion_arcmin_day']
    a,b,v,c,d = map(rate,range(-2,3))
    full = gati.classify(a,v,d,60*ph.L)
    half = gati.classify(b,v,c,60*ph.L)
    label = full[0] if full[0] is not None and full[0]==half[0] else 'UNRESOLVED'
    return label,v


def components(stage):
    return stage['bhujaphala_jya'],stage['kotiphala_jya']


def triangle(b,c):
    return p.root((R+c)**2+b*b)


def lunar_grid(w,n=960):
    """Balance each anomaly and each speed class over a whole solar phase circle."""
    ordinary,raw,arc_only,range_only = (Modes() for _ in range(4))
    strata = {k:Modes() for k in (*CLASSES,'UNRESOLVED')}
    joint,clock = Modes(),Modes()
    solar = phases(96)
    speeds = []
    # Hold one nonzero solar equation fixed as elongation varies.
    eq = p.correction('SUN','MANDA',0,90,ss.wkey(w))['equation_deg']*60
    for m,turn in phases(n):
        stage = lunar_stage(m,w)
        b,c = components(stage)
        radius = math.log(triangle(b,c)/R)
        angle = math.radians(stage['equation_deg'])
        z = complex(radius,angle)
        ordinary.add(z,turn)
        raw.add(complex(c/R,b/R),turn)
        arc_only.add(1j*angle,turn)
        range_only.add(radius,turn)
        label,speed = motion(m,w)
        speeds.append(speed/60)
        corr = ss.sr.bhujantara(0,speed,eq)['signed_correction_arcmin']/60
        corrected = z+1j*math.radians(corr)
        for _,d in solar:
            e = d*d*turn.conjugate()
            joint.add(z,e)
            clock.add(corrected,e)
            strata[label].add(z,e)
    table = p.e.TABLES[ss.wkey(w)]
    step = max(b-a for a,b in zip(table,table[1:]))
    excursion = (ph.L-ph.A)*step*max(p.MP['MOON'])/(225*360)
    if not ph.L-excursion>0 or min(speeds)<ph.L-excursion or max(speeds)>ph.L+excursion:
        raise ArithmeticError('lunar speed bound failed')
    return dict(anomalies=n,elongations=len(solar),rate_bound_deg_day=list(map(float,(ph.L-excursion,ph.L+excursion))),
                rate_sample_deg_day=list(map(float,(min(speeds),max(speeds)))),
                M=dict(raw_CB=raw.finish(),arc=arc_only.finish(),log_radius=range_only.finish(),
                       combined=ordinary.finish()),
                E=joint.finish(),time_correction_control=clock.finish(),
                by_class={k:dict(anomalies=v.count//len(solar),E=v.finish() if v.count else None)
                          for k,v in strata.items()})


def planet_stage(body,m,d,w):
    """II.43–45 at L=0. D uses this planet's own conjunction reference."""
    if body not in p.PLANETS:
        raise ValueError('four corrections are restricted to the five planets')
    key = ss.wkey(w)
    s1 = p.correction(body,'SIGHRA',0,-d,key)['equation_deg']
    l1 = s1/2
    m1 = p.correction(body,'MANDA',l1,180-m,key)['equation_deg']
    m2 = p.correction(body,'MANDA',l1+m1/2,180-m,key)['equation_deg']
    s2 = p.correction(body,'SIGHRA',m2,-d,key)
    return m2,s2['equation_deg'],s2['hypotenuse_approx']


def planet_grid(body,n,w=mk.TABLE):
    """H is the final trigonometric hypotenuse. No equivalence to lunar distance assumed."""
    angles = phases(n)
    manda,sighra,radial,total = (Modes() for _ in range(4))
    for m,u in angles:
        for d,v in angles:
            m2,s2,h = planet_stage(body,m,d,w)
            e = v*v*u.conjugate()
            a,b,c = 1j*math.radians(m2),1j*math.radians(s2),math.log(h/R)
            for mode,value in ((manda,a),(sighra,b),(radial,c),(total,a+b+c)):
                mode.add(value,e)
    return dict(steps=n,manda=manda.finish(),sighra=sighra.finish(),
                log_H=radial.finish(),combined=total.finish())


def reflected(w,n,sign=-1):
    """Experimental earlier reflection before the inverse jyā. No lunar śīghra stage."""
    if sign not in (-1,1):
        raise ValueError('choose a direction')
    h = sign*ph.A/(2*ph.S-ph.A)
    key = ss.wkey(w)
    grid = phases(n)
    circle = [(p.e.sine_sample(e,key),turn) for e,turn in grid]
    modes = {k:Modes() for k in EXPERIMENTS}
    for m,_ in grid:
        stage = lunar_stage(m,w)
        b,c = components(stage)
        k = triangle(b,c)
        delta = stage['equation_deg']
        projected = p.inv(b*R/k,key)
        size = h*stage['epicycle_deg']/360
        for j,turn in circle:
            bj,cj = b-size*j['jya'],c+size*j['kojya']
            k2 = triangle(bj,cj)
            angular = 1j*math.radians(p.inv(bj,key)-delta)
            radial = math.log(k2/k)
            modes['B_only'].add(math.log(triangle(bj,c)/k)+angular,turn)
            modes['C_only'].add(math.log(triangle(b,cj)/k),turn)
            modes['both'].add(radial+angular,turn)
            modes['projected_arc'].add(radial+1j*math.radians(p.inv(bj*R/k2,key)-projected),turn)
    return {name:mode.finish() for name,mode in modes.items()}


def job(args):
    group,name,n = args
    LOG.info('SS_TURNS_START %s %s %d',group,name,n)
    try:
        if group=='lunar':
            return lunar_grid(name,n)
        if group=='planets':
            return planet_grid(name,n)
        return reflected(name,n)
    except Exception:
        LOG.exception('SS_TURNS_FAILED %s %s %d',group,name,n)
        raise


def run():
    tasks = [('lunar',w,960) for w in ss.WITNESSES]
    tasks += [('planets',body,n) for n in (48,96) for body in p.PLANETS]
    tasks += [('reflection',w,n) for n in (96,192) for w in ss.WITNESSES]
    out = dict(lunar={},planets={},reflection={})
    with ProcessPoolExecutor(max_workers=4) as pool:
        for (group,name,n),row in zip(tasks,pool.map(job,tasks),strict=True):
            out[group].setdefault(name,{})[str(n)] = row
    return out


if __name__=='__main__':
    logging.basicConfig(level=logging.INFO)
    print(json.dumps(run(),indent=2,ensure_ascii=False,allow_nan=False))
