"""External scoring only. Requires the archived data, no Swiss installation."""
import csv
import json
import math
from pathlib import Path
import statistics

from ss_turns import metrics,split,ph,mk

HERE = Path(__file__).resolve().parent


def harmonic(rows):
    from invert import coefficient
    m,e,r,l = [],[],[],[]
    for jd,lon,lat,radius,pole in rows:
        mean,d,anomaly,t = ph.angles(jd)
        m.append(math.radians(anomaly))
        e.append(math.radians(2*d-anomaly))
        r.append(math.log(radius))
        l.append(math.radians((lon-mean+180)%360-180))
    return {k:metrics(*split(coefficient(r,angles),coefficient(l,angles)))
            for k,angles in [('M',m),('E',e)]}


def dated():
    from invert import archive
    windows = {}
    for y in (1500,1800,2011):
        def data(source):
            return [r for year in (y,y+10) for r in archive(year,source)]
        ss,swiss = data('ss'),data('swiss')
        if [s[0] for s in ss]!=[s[0] for s in swiss] or len(ss)!=4947:
            raise ValueError('date mismatch')
        windows[str(y)] = dict(samples=len(ss),ss=harmonic(ss),swiss=harmonic(swiss))
    return windows


def decades():
    with (HERE.parent/'ss-lunar-inverse/decades.csv').open() as f, \
         (HERE.parent/'ss-lunar-reflection/turns.csv').open() as g:
        for raw,control in zip(csv.DictReader(f),csv.DictReader(g),strict=True):
            def value(key):
                return complex(float(raw[key+'_real']),float(raw[key+'_imag']))
            a,b = split(value('radius'),value('longitude'))
            if raw['year']!=control['year'] or abs(abs(a)-float(control['positive_turn']))>1e-12 \
                    or abs(abs(b)-float(control['negative_turn']))>1e-12:
                raise ArithmeticError('rotation replay mismatch')
            yield dict(year=int(raw['year']),samples=int(raw['samples']),positive=abs(a),
                       negative=abs(b),ratio=abs(a/b),gain=abs(value('longitude')/value('radius')))


def benchmark():
    ss = json.loads((HERE/'ss.json').read_text())
    upper = json.loads((HERE/'limits.json').read_text())[mk.TABLE]['each_turn_upper']
    trial = ss['reflection'][mk.TABLE]['192']['both']
    rows = list(decades())
    if len(rows)!=52 or sum(row['samples'] for row in rows)!=189926:
        raise ValueError('unexpected external data coverage')
    report = dict(historical_amplitudes=None,windows=dated(),decades=len(rows),
                  daily_samples=sum(row['samples'] for row in rows),swiss={})
    for k in ('positive','negative','ratio','gain'):
        values = [r[k] for r in rows]
        item = dict(min=min(values),mean=statistics.fmean(values),max=max(values))
        if k in ('positive','negative'):
            item.update(reflection_fraction=trial[k+'_size']/item['mean'],
                        size_only_upper_fraction=upper/item['min'])
        report['swiss'][k] = item
    return report


if __name__=='__main__':
    print(json.dumps(benchmark(),indent=2,allow_nan=False))
