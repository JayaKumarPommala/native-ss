"""Bounded SS regression loop. Check for a signal before any comparison or refinement."""
from datetime import date
from fractions import Fraction as Q
import logging
import math
import os

from diagnostics import event,main,require,stage
import instant_speed as speed
import velocity
from ss_accuracy import lunar_phases as ph, manda_karna as mk, ss_only as ss

TOL = 1e-12
CHANNELS = ('received','projected','integrated','scaled','inverse_speed')


def check_cells(witness):
    """Use the frozen rational table as an oracle at and on both sides of every knot."""
    key = ss.wkey(witness)
    table = mk.exact.TABLES[key]
    max_rate = max_velocity = 0.
    checks = 0
    for i in range(96):
        for eps in (Q(0),Q(-1,10**8),Q(1,10**8)):
            m = Q(i*15,4)+eps
            u = (180-m)%360
            sample = mk.exact.sine_sample(u,key)
            index = sample['segment_index']
            diff = table[index+1]-table[index]
            circ = mk.rules.correction('MOON','MANDA',0,u,key)['epicycle_deg']
            for profile in mk.COUNTS:
                l,_,a,_ = mk.rates(profile)
                sign = 1 if 90<=u<270 else -1
                exact = sign*(l-a)*diff*circ/(225*360)
                for turn in (-360,0,360):
                    _,rate = speed.local(math.radians(m+turn),table,math.radians(l-a))
                    error = abs(math.degrees(rate)-float(exact))*60
                    require(error<1e-9,'WRONG_CELL',m=str(m),turn=turn,profile=profile,witness=witness,error=error)
                    checks += 1
                    max_rate = max(max_rate,error)
            if not eps:
                # Verify the full complex derivative from the chosen side of the knot.
                h = Q(-1 if u%180<=90 else 1,10000)
                z0,z1,z2 = [speed.prev.signal(m+j*h,witness) for j in range(3)]
                slope = (4*z1-3*z0-z2)/(2*math.radians(h))
                z,dz = velocity.curve(math.radians(m),table)
                require(abs(z-z0)<TOL and abs(dz-slope)<1e-8,'VELOCITY_CELL',m=str(m),witness=witness)
                max_velocity = max(max_velocity,abs(dz-slope))
    return dict(rate_checks=checks,velocity_checks=96,max_rate_error_arcmin_day=max_rate,
                max_derivative_error=max_velocity)


def groups(year,profile='REPOSITORY',bins=48,cycles=265):
    """Keep M exactly fixed within each group using rational civil days."""
    require(bins>=4 and cycles>=8,'SHORT_SCHEDULE')
    start = Q('1721424.5')+date(year,1,1).toordinal()
    stop = Q('1721424.5')+date(year+20,1,1).toordinal()
    l,s,a,_ = mk.rates(profile)
    month = 360/(l-a)
    for i in range(bins):
        group = []
        for k in range(cycles):
            jd = start+month*(k+Q(2*i+1,2*bins))
            require(start<=jd<stop,'OUTSIDE_WINDOW',year=year)
            t = jd-ph.AXIS+ph.ep.KALI_DAYS
            mean = (l*t)%360
            m = ((l-a)*t-180)%360
            e = (2*(mean-s*t)-m)%360
            require(not group or group[0][2]==m,'ANOMALY_DRIFT',year=year)
            group.append((jd,mean,m,e))
        yield group


def location(point):
    return dict(zip(('jd_ut','mean_deg','m_deg','evection_deg'),map(str,point),strict=True))


def readings(point,witness,profile,*,trace=False):
    jd,mean,m,e = point
    state = mk.state(jd-ph.AXIS,profile,witness)
    require(state['evection_phase']==e and state['argument_deg']==(180-m)%360,'PHASE')
    correction = (state['longitude_deg']-mean+180)%360-180
    log_r = math.log(state['karna']/mk.R)
    l,_,a,_ = mk.rates(profile)
    f,excess,g = speed._terms(math.radians(m),mk.exact.TABLES[ss.wkey(witness)],math.radians(l-a))
    if trace:
        event('FORMULA_TRACE',**location(point),witness=witness,profile=profile,
              **{k:float(state[k]) for k in ('argument_deg','bhujaphala','kotiphala','karna',
                                             'manda_deg','projected_manda_deg','longitude_deg')},
              integrated_rad=f,excess_rad_day=excess,scaled_rad=g)
    return (complex(log_r,math.radians(correction)),
            complex(log_r,math.radians(state['projected_manda_deg'])),
            1j*f,1j*g,complex(-math.log1p(excess/math.radians(l)),f))


def classify(change):
    require(math.isfinite(change) and change>=0,'BAD_RESPONSE')
    return 'NO_ANGULAR_RESPONSE' if change<=TOL else 'REVIEW_REQUIRED'


def sample(point,reader,*,channel=None,**context):
    """Reject incomplete or invalid readings before they can count as zero response."""
    try:
        result = reader(point)
        if channel is None:
            require(len(result)==len(CHANNELS),'CHANNEL_COUNT',actual=len(result),expected=len(CHANNELS))
            values = zip(CHANNELS,result,strict=True)
        else:
            values = ((channel,result),)
        for channel,z in values:
            require(math.isfinite(z.real) and math.isfinite(z.imag),'NONFINITE_SAMPLE',
                    channel=channel,real=z.real,imag=z.imag)
        return result
    except Exception as exc:
        event('SAMPLE_FAILED',logging.ERROR,**location(point),**context,channel=channel,
              exception=type(exc).__name__,detail=str(exc))
        raise


def screen(witness,profile,reader=readings,*,trace=False):
    """Every candidate gets a change-of-elongation test. No parameter search."""
    maxima = [0.]*len(CHANNELS)
    count = 0
    def read(point):
        return reader(point,witness,profile)
    def traced(point):
        return readings(point,witness,profile,trace=True)
    context = dict(witness=witness,profile=profile)
    for group in groups(2011,profile,48,16):
        ref = sample(group[0],traced if trace and reader is readings else read,**context)
        for point in group[1:]:
            row = sample(point,read,**context)
            for j,(z,base) in enumerate(zip(row,ref,strict=True)):
                diff = abs(z.imag-base.imag)
                if not math.isfinite(diff):
                    require(False,'NONFINITE_ANGLE',channel=CHANNELS[j],**location(point),**context)
                maxima[j] = max(maxima[j],diff)
            count += 1
    return {name:dict(status=classify(change),max_angle_change_rad=change,comparisons=count)
            for name,change in zip(CHANNELS,maxima,strict=True)}


def remove_trend(values):
    # Remove a separate intercept and linear drift per anomaly from signal AND predictors.
    n = len(values)
    x = [i-(n-1)/2 for i in range(n)]
    y = [v-values[0] for v in values]
    avg = sum(y)/n
    slope = sum(a*b for a,b in zip(x,y))/sum(a*a for a in x)
    return [v-avg-slope*t for v,t in zip(y,x)]


def measure(schedule,reader,*,channel='control',**context):
    """Joint least squares on matched groups, with two unconstrained complex modes."""
    xx = xy = yy = 0.
    xz = yz = 0j
    count = bins = 0
    for group in schedule:
        require(len(group)>=3,'SHORT_GROUP',samples=len(group),channel=channel,**context)
        bins += 1
        count += len(group)
        angles = [math.radians(p[3]) for p in group]
        x = remove_trend([math.cos(t) for t in angles])
        y = remove_trend([math.sin(t) for t in angles])
        z = remove_trend([sample(p,reader,channel=channel,**context) for p in group])
        for c,s,r in zip(x,y,z):
            xx += c*c
            xy += c*s
            yy += s*s
            xz += c*r
            yz += s*r
    det = xx*yy-xy*xy
    require(det>1e-6*count**2,'SINGULAR_PHASE',samples=count)
    b = (xz*yy-yz*xy)/det
    d = (yz*xx-xz*xy)/det
    p,n = (b-1j*d)/2,(b+1j*d)/2
    require(math.isfinite(abs(p)+abs(n)),'NONFINITE_MODES')
    return dict(**speed.prev.pack(p,n),samples=count,groups=bins)


def controls():
    # Synthetic values only. They never enter the prediction or Swiss replay.
    p,n = .003+.004j,-.01+.008j
    def injected(point):
        jd,_,m,e = point
        t = math.radians(e)
        return math.sin(math.radians(m))+.0001j*float(jd-2451545)+p*complex(math.cos(t),math.sin(t))+n*complex(math.cos(t),-math.sin(t))
    r = measure(groups(2011,bins=8,cycles=32),injected)
    err = max(abs(complex(*r[k])-v) for k,v in [('positive',p),('negative',n)])
    require(err<TOL,'CONTROL_LOST',error=err)
    return err


def audit():
    cells,screened,windows = {},{},{}
    for witness in ss.WITNESSES:
        with stage('cells',witness=witness):
            cells[witness] = check_cells(witness)
        for profile in mk.COUNTS:
            key = witness+'_'+profile
            with stage('screen',variant=key):
                screened[key] = screen(witness,profile,trace=os.environ.get('SS_LUNAR_TRACE')=='1')
                for model,r in screened[key].items():
                    event('CANDIDATE',model=model,variant=key,**r)
    with stage('control'):
        error = controls()
    for year in speed.rs.YEARS:
        with stage('matched',year=year):
            windows[str(year)] = measure(groups(year),lambda p:readings(p,mk.TABLE,'REPOSITORY')[0],
                                         channel='received',witness=mk.TABLE,profile='REPOSITORY')
    results = [r for row in screened.values() for r in row.values()]
    rejected = sum(r['status']=='NO_ANGULAR_RESPONSE' for r in results)
    status = 'SOURCE_RULE_REQUIRED' if rejected==len(results) else 'REVIEW_REQUIRED'
    event('STOP',reason=status,rejected=rejected,checked=len(results))
    return dict(status=status,cells=cells,screened=screened,windows=windows,control_error=error,
                checked=len(results),rejected=rejected)


if __name__=='__main__':
    main(audit)
