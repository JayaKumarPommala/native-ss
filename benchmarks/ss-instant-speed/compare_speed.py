"""Fresh Swiss test after the SS speed integral has been frozen."""
import csv
import hashlib
import json
import math
from pathlib import Path

from diagnostics import event,main,require,stage
import instant_speed as ss

HERE = Path(__file__).resolve().parent


def angular_step(a,b):
    return (b-a+180)%360-180


def compare_window(dates,swe):
    flags = swe.FLG_MOSEPH | swe.FLG_TRUEPOS | swe.FLG_NONUT | swe.FLG_SPEED
    def at(jd):
        p,status = swe.calc_ut(float(jd),swe.MOON,flags)
        require(status>=0 and status & flags==flags,'SWISS_FLAGS',status=status,jd=str(jd))
        require(p[2]>0 and p[3]>0 and all(map(math.isfinite,p)),'SWISS_STATE',jd=str(jd))
        return p
    angles = {k:[] for k in ss.FREQ}
    series,positions,paths = [],[],[]
    next_jd = tomorrow = None
    for jd in dates:
        p = tomorrow if next_jd==jd else at(jd)
        next_jd = jd+1
        tomorrow = at(next_jd)
        m,_,_,e = ss.prev.at_date(jd)
        angles['M'].append(math.radians(m))
        angles['E'].append(math.radians(e))
        mean = float((ss.prev.ph.L*(jd-ss.prev.ph.AXIS+ss.prev.ph.ep.KALI_DAYS))%360)
        residual = math.radians(angular_step(mean,p[0]))
        step = math.radians(angular_step(p[0],tomorrow[0]))
        rate = math.radians(p[3])
        series.append((rate-ss.N,step-ss.N,residual))
        positions.append(complex(math.log(p[2]),residual))
        paths.append(math.log(math.hypot(p[5],p[2]*math.radians(p[4]),
                                         p[2]*rate*math.cos(math.radians(p[1])))))
    result = dict(samples=len(dates),min_deg_day=math.degrees(min(x[0] for x in series)+ss.N),
                  max_deg_day=math.degrees(max(x[0] for x in series)+ss.N))
    for key,t in angles.items():
        a,b = ss.prev.modes(positions,t,True)
        row = ss.spectral(series,t)
        u,v = (complex(*row['mean_circle'][s]) for s in ('positive','negative'))
        # Any log-distance contribution is (q, conjugate(q)).
        err = abs((a-b.conjugate())-(u-v.conjugate()))
        require(err<1e-11,'ROTATION_IDENTITY',clock=key,error=err)
        inst = ss.prev.modes([z[0] for z in series],t,True)[0]
        daily = ss.prev.modes([z[1] for z in series],t,True)[0]
        result[key] = dict(**row,joint=ss.prev.pack(a,b),
                           phase_deg=math.degrees(math.atan2((daily/inst).imag,(daily/inst).real)),
                           log_path_speed=2*abs(ss.prev.modes(paths,t,True)[0]),
                           minimum_pair_error_if_zero_angle=abs(a-b.conjugate())/math.sqrt(2))
    return result


def summarize(rows):
    def average(x):
        return math.fsum(x)/len(rows)
    out = dict(samples=sum(r['samples'] for r in rows),decades=len(rows),
               min_deg_day=min(r['min_deg_day'] for r in rows),
               max_deg_day=max(r['max_deg_day'] for r in rows))
    for key in ss.FREQ:
        data = [r[key] for r in rows]
        result = out[key] = {k:average(r[k] for r in data)
                             for k in ('local_deg_day','day_deg_day','phase_deg','log_path_speed')}
        for name in ('mean_circle','joint'):
            result[name] = {k:average(r[name][k] for r in data)
                            for k in ('positive_size','negative_size','longitude_deg','log_range')}
        result['smallest_zero_angle_error'] = min(r['minimum_pair_error_if_zero_angle'] for r in data)
    return out


def compare():
    import swisseph as swe
    from verify_swiss import beginning
    path = HERE/'native.json'
    raw = path.read_bytes()
    native = json.loads(raw)
    archive = json.loads((HERE.parent/'ss-lunar-velocity/comparison.json').read_text())
    require(native['base']==archive['base'],'STALE_INPUT')
    paired,rows = {},[]
    with stage('paired'):
        for y,ref in native['windows'].items():
            row = compare_window([jd for jd,_ in ss.rs.grid(int(y))],swe)
            require(row['samples']==ref['samples'],'WINDOW_COUNT',year=y)
            for k in ss.FREQ:
                for sign in ('positive','negative'):
                    expected = complex(*archive['paired'][y][k]['position'][sign])
                    require(abs(complex(*row[k]['joint'][sign])-expected)<1e-10,'WINDOW_DRIFT',year=y)
            paired[y] = row
    with (HERE.parent/'ss-lunar-inverse/decades.csv').open() as f:
        schedule = list(csv.DictReader(f))
    require([int(r['year']) for r in schedule]==[*range(1500,2010,10),2021],'DECADES')
    with stage('daily'):
        for ref in schedule:
            y = int(ref['year'])
            start = beginning(y)
            n = int(beginning(y+10)-start)
            require(n==int(ref['samples']),'COUNT',year=y)
            row = compare_window([start+i for i in range(n)],swe)
            a,b = (complex(*row['E']['joint'][k]) for k in ('positive','negative'))
            for k,z in [('radius',a+b.conjugate()),('longitude',(a-b.conjugate())/1j)]:
                prior = complex(float(ref[k+'_real']),float(ref[k+'_imag']))
                require(abs(z-prior)<1e-10,'ARCHIVE_DRIFT',year=y,field=k)
            event('SPEED',year=y,count=n,ordinary=row['M']['local_deg_day'],
                  evection=row['E']['local_deg_day'],phase=row['M']['phase_deg'])
            rows.append(row)
    daily = summarize(rows)
    for k in ss.FREQ:
        require(abs(daily[k]['log_path_speed']-archive['daily'][k]['path_speed_term'])<1e-10,
                'PATH_DRIFT',clock=k)
    require(path.read_bytes()==raw,'NATIVE_CHANGED')
    return dict(native_sha256=hashlib.sha256(raw).hexdigest(),swiss=swe.version,
                backend='Moshier',paired=paired,daily=daily)


if __name__=='__main__':
    main(compare)
