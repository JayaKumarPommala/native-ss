"""External test only. Swiss does not enter karna_motion or supply fitted constants."""
import csv
import hashlib
import json
import logging
import math
from pathlib import Path

import karna_motion as km
from diagnostics import event, main, require, stage
from ss_accuracy import lunar_phases as ph

HERE = Path(__file__).resolve().parent


def project(swe, dates):
    flags = swe.FLG_MOSEPH | swe.FLG_TRUEPOS | swe.FLG_NONUT | swe.FLG_SPEED
    def position(t):
        p, status = swe.calc_ut(t,swe.MOON,flags)
        require(status>=0 and status & flags == flags,'BACKEND',status=status,jd=t)
        require(p[2]>0 and p[3]>0 and all(math.isfinite(x) for x in p[:4]),'INVALID_POSITION',jd=t)
        return p
    samples = {'triangle':[], 'motion':[]}
    angles = {'M':[], 'E':[]}
    speed_error = 0.
    for i,jd in enumerate(dates):
        t = float(jd)
        p = position(t)
        if i%96==0:
            h = 1/1024
            v = ((position(t+h)[0]-position(t-h)[0]+180)%360-180)/(2*h)
            speed_error = max(speed_error,abs(v-p[3]))
            require(abs(v-p[3])<0.001,'SPEED_CHECK',jd=t,reported=p[3],numerical=v)
        m,_,_,e = km.prev.at_date(jd)
        mean = float((ph.L*(jd-ph.AXIS+ph.ep.KALI_DAYS))%360)
        arc = math.radians((p[0]-mean+180)%360-180)
        samples['triangle'].append(complex(math.log(p[2]),arc))
        samples['motion'].append(complex(-math.log(p[3]/km.MEAN),arc))
        angles['M'].append(math.radians(m))
        angles['E'].append(math.radians(e))
    out = dict(samples=len(angles['M']),max_speed_error_deg_day=speed_error)
    for key,phases in angles.items():
        out[key] = dict(distance=km.pair(samples['triangle'],phases,True),
                        inverse_speed=km.pair(samples['motion'],phases,True),
                        closure=km.closure(samples,phases,True))
    return out


def daily(swe):
    from verify_swiss import beginning
    with (HERE.parent/'ss-lunar-inverse/decades.csv').open() as f:
        prior = list(csv.DictReader(f))
    require([int(x['year']) for x in prior]==[*range(1500,2010,10),2021],'SCHEDULE')
    rows = []
    errors = []
    for old in prior:
        y = int(old['year'])
        start = beginning(y)
        n = int(beginning(y+10)-start)
        require(n==int(old['samples']),'COUNT',year=y)
        row = project(swe,(start+i for i in range(n)))
        data = row['E']['distance']
        plus,minus = (complex(*data[k]) for k in ('positive','negative'))
        for key,z in [('radius',plus+minus.conjugate()),('longitude',(plus-minus.conjugate())/1j)]:
            err = abs(z-complex(float(old[key+'_real']),float(old[key+'_imag'])))
            require(err<1e-10,'ARCHIVE_DRIFT',year=y,channel=key,error=err)
            errors.append(err)
        event('SWISS',year=y,samples=n,closure_M=row['M']['closure'],closure_E=row['E']['closure'],
              speed_check=row['max_speed_error_deg_day'])
        rows.append(row)
    def avg(values):
        return math.fsum(values)/len(rows)
    out = dict(decades=len(rows),samples=sum(r['samples'] for r in rows),max_archive_error=max(errors),
               max_speed_error_deg_day=max(r['max_speed_error_deg_day'] for r in rows))
    for key in ('M','E'):
        out[key] = dict(mean_closure=avg(r[key]['closure'] for r in rows),
                        min_closure=min(r[key]['closure'] for r in rows),
                        max_closure=max(r[key]['closure'] for r in rows))
        for model in ('distance','inverse_speed'):
            out[key][model] = {field:avg(r[key][model][field] for r in rows)
                               for field in ('positive_size','negative_size','longitude_deg','log_range')}
    return out


def compare():
    import swisseph as swe
    path = HERE/'native.json'
    raw = path.read_bytes()
    native = json.loads(raw)
    require(native['base']==json.loads((HERE.parent/'ss-mandocca/freeze.json').read_text())['commit'],
            'STALE_INPUT')
    paired = {}
    prior = json.loads((HERE.parent/'ss-joint-apsis/comparison.json').read_text())['paired']
    for year,window in native['windows'].items():
        with stage('paired',year=year):
            row = project(swe,(jd for jd,_ in km.rs.grid(int(year))))
            require(row['samples']==window['samples'],'WINDOW_COUNT',year=year)
            for sign in ('positive','negative'):
                error = abs(complex(*row['E']['distance'][sign])-complex(*prior[year]['swiss'][sign]))
                require(error<1e-10,'PAIRED_DRIFT',year=year,sign=sign,error=error)
            event('MOTION_DISTANCE_GAP',logging.WARNING,year=year,swiss=row['E']['closure'],
                  ss=window['E']['closure'])
            paired[year] = row
    with stage('daily'):
        result = daily(swe)
    require(raw==path.read_bytes(),'NATIVE_CHANGED')
    return dict(swiss=swe.version,backend='Moshier',native_sha256=hashlib.sha256(raw).hexdigest(),
                daily=result,paired=paired)


if __name__=='__main__':
    main(compare)
