"""External velocity audit. Native calculations are sealed before this program runs."""
import csv
import hashlib
import json
import logging
import math
from pathlib import Path

from diagnostics import event,main,require,stage
import velocity as v

HERE = Path(__file__).resolve().parent


def measure(swe,dates):
    flags = swe.FLG_MOSEPH | swe.FLG_TRUEPOS | swe.FLG_NONUT | swe.FLG_SPEED
    def position(t):
        p,status = swe.calc_ut(t,swe.MOON,flags)
        require(status>=0 and status & flags==flags,'SWISS_FLAGS',jd=t,status=status)
        require(len(p)==6 and all(map(math.isfinite,p)) and p[2]>0,'SWISS_POSITION',jd=t)
        return p
    data = []
    step = dates[1]-dates[0]
    require(all(b-a==step for a,b in zip(dates,dates[1:])),'SWISS_CADENCE')
    error = 0.
    for i,jd in enumerate(dates):
        t = float(jd)
        p = position(t)
        l,_,m,e = v.clocks(jd)
        rate,lat_rate = map(math.radians,p[3:5])
        radial = p[5]/p[2]
        if i%96==0:
            h = 1/1024
            lo,hi = position(t-h),position(t+h)
            errors = [math.radians((hi[0]-lo[0]+180)%360-180)/(2*h)-rate,
                      math.radians(hi[1]-lo[1])/(2*h)-lat_rate,
                      math.log(hi[2]/lo[2])/(2*h)-radial]
            error = max(error,*map(abs,errors))
            require(error<2e-5,'SWISS_SPEED',jd=t,errors=errors)
        z = complex(math.log(p[2]),(math.radians(p[0])-l+math.pi)%math.tau-math.pi)
        dz = complex(radial,rate-v.MEAN)
        data.append((m,e,z,dz,v.components(z.real,radial,rate,math.radians(p[1]),lat_rate)))
    row = v.spectrum(data,float(step))
    row['max_speed_error'] = error
    return row


def summarize(rows):
    result = dict(samples=sum(r['samples'] for r in rows),decades=len(rows),
                  max_speed_error=max(r['max_speed_error'] for r in rows))
    def mean(xs):
        return math.fsum(xs)/len(rows)
    for key in v.FREQ:
        series = [r[key] for r in rows]
        block = result[key] = {term:mean(r[term] for r in series) for term in
            ('inverse_gap','latitude_term','radial_term','path_speed_term','projection_term','constant_path_log_range')}
        block['max_rate_error'] = max(r['rate_error'] for r in series)
        block['min_path_speed_term'] = min(r['path_speed_term'] for r in series)
        block['max_projection_term'] = max(r['projection_term'] for r in series)
        for source in ('position','velocity'):
            block[source] = {field:mean(r[source][field] for r in series)
                             for field in ('positive_size','negative_size','log_range','longitude_deg')}
        event('PATH_VARIATION',logging.WARNING,clock=key,projection=block['projection_term'],
              speed=block['path_speed_term'],max_rate_error=block['max_rate_error'])
    return result


def compare():
    import swisseph as swe
    from verify_swiss import beginning
    path = HERE/'native.json'
    raw = path.read_bytes()
    native = json.loads(raw)
    prior = json.loads((HERE.parent/'ss-karna-motion/comparison.json').read_text())
    require(native['base']==prior['base'],'REFERENCE_REVISION')
    paired = {}
    for year,window in native['windows'].items():
        with stage('paired',year=year):
            row = measure(swe,[jd for jd,_ in v.rs.grid(int(year))])
            require(row['samples']==window['samples'],'WINDOW_COUNT',year=year)
            for key in v.FREQ:
                ref = prior['paired'][year][key]
                require(abs(row[key]['inverse_gap']-ref['closure'])<1e-10,'INVERSE_DRIFT',year=year)
                for sign in ('positive','negative'):
                    z = complex(*row[key]['position'][sign])
                    require(abs(z-complex(*ref['distance'][sign]))<1e-10,'PAIRED_DRIFT',year=year)
            paired[year] = row
    with (HERE.parent/'ss-lunar-inverse/decades.csv').open() as f:
        archive = list(csv.DictReader(f))
    require([int(r['year']) for r in archive]==[*range(1500,2010,10),2021],'SCHEDULE')
    rows = []
    for ref in archive:
        y = int(ref['year'])
        start = beginning(y)
        count = int(beginning(y+10)-start)
        require(count==int(ref['samples']),'COUNT',year=y)
        row = measure(swe,[start+i for i in range(count)])
        p = row['E']['position']
        a,b = (complex(*p[k]) for k in ('positive','negative'))
        for name,z in [('radius',a+b.conjugate()),('longitude',(a-b.conjugate())/1j)]:
            diff = abs(z-complex(float(ref[name+'_real']),float(ref[name+'_imag'])))
            require(diff<1e-10,'ARCHIVE_DRIFT',year=y,error=diff)
        event('DECADE',year=y,count=count,speed_error=row['max_speed_error'],
              path_M=row['M']['path_speed_term'],path_E=row['E']['path_speed_term'],
              projection_M=row['M']['projection_term'],projection_E=row['E']['projection_term'])
        rows.append(row)
    require(raw==path.read_bytes(),'NATIVE_CHANGED')
    return dict(swiss=swe.version,backend='Moshier',native_sha256=hashlib.sha256(raw).hexdigest(),
                daily=summarize(rows),paired=paired)


if __name__=='__main__':
    main(compare)
