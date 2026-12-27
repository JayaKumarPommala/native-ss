"""Score already generated SS trials. Nothing here is imported by predict.py."""
import cmath
import csv
import json
import math
from pathlib import Path
import statistics

HERE = Path(__file__).resolve().parent
INVERSE = HERE.parent/'ss-lunar-inverse'


def split(radius,longitude):
    """Coefficients of exp(+iE) and exp(-iE) in log r + i (lambda-L)."""
    return (radius+1j*longitude)/2,(radius-1j*longitude).conjugate()/2


def degrees(z):
    return math.degrees(cmath.phase(z))


def ledger():
    with (INVERSE/'decades.csv').open() as f:
        for row in csv.DictReader(f):
            def value(name):
                return complex(float(row[name+'_real']),float(row[name+'_imag']))
            r,l = value('radius'),value('longitude')
            plus,minus = split(r,l)
            yield dict(year=int(row['year']),samples=int(row['samples']),
                       log_range=abs(r),evection_deg=math.degrees(abs(l)),
                       gain=abs(l/r),gain_phase_deg=degrees(l/r),
                       positive_turn=abs(plus),negative_turn=abs(minus),
                       main_tangent=abs(value('main')),lower_tangent=abs(value('lower')),
                       lower_fraction=abs(value('lower')/value('main')),
                       upper_tangent=abs(value('upper')),pole_deg=math.degrees(abs(value('pole'))))


def ordinary(samples):
    from invert import coefficient,ph
    from carrier import describe
    angles,offsets,ranges = [],[],[]
    for jd,lon,lat,radius,pole in samples:
        l,_,m,_ = ph.angles(jd)
        angles.append(math.radians(m))
        offsets.append(math.radians((lon-l+180)%360-180))
        ranges.append(math.log(radius))
    return describe(coefficient(offsets,angles),coefficient(ranges,angles))


def paired(native,year):
    from invert import archive,measure
    origin = int(year)
    inputs = [row for start in (origin,origin+10) for row in archive(start,'swiss')]
    swiss = measure(inputs)
    prior = json.loads((HERE.parent/'ss-lunar-coupling/summary.json').read_text())['windows'][year]
    for name,channel in [('evection_deg','evection'),('pole_deg','inclination')]:
        if abs(prior['ss']['angular_deg'][channel]-native['received'][name])>1e-10:
            raise ArithmeticError('SS control changed')
    ref = prior['swiss']['angular_deg']
    out = dict(samples=len(inputs),swiss_evection_deg=ref['evection'],swiss_pole_deg=ref['inclination'])
    baseline = [row for start in (origin,origin+10) for row in archive(start,'ss')]
    if [r[0] for r in inputs] != [r[0] for r in baseline]:
        raise ValueError('SS and Swiss dates differ')
    out['ordinary'] = dict(ss=ordinary(baseline),swiss=ordinary(inputs))
    for trial,values in native.items():
        if len(inputs)!=values['samples']:
            raise ValueError('inconsistent sample count')
        scores = {}
        for target,field,channel in [('longitude','evection_deg','evection'),('pole','pole_deg','inclination')]:
            z = complex(*values[target])
            scores[target] = dict(amplitude_deg=values[field],
                                  magnitude_ratio=values[field]/ref[channel],
                                  phase_error_deg=degrees(z/swiss[target]) if abs(z)>1e-5 else None,
                                  vector_error_deg=math.degrees(abs(z-swiss[target])))
        out[trial] = scores
    return out


def run():
    native = json.loads((HERE/'ss.json').read_text())
    rows = list(ledger())
    with (HERE/'turns.csv').open('w',newline='') as f:
        writer = csv.DictWriter(f,fieldnames=rows[0].keys(),lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
    stats = {}
    for key in list(rows[0])[2:]:
        xs = [row[key] for row in rows]
        stats[key] = dict(min=min(xs),mean=statistics.fmean(xs),max=max(xs))
    summary = dict(decades=len(rows),daily_samples=sum(row['samples'] for row in rows),
                   swiss=stats,paired={y:paired(w,y) for y,w in native['windows'].items()})
    (HERE/'comparison.json').write_text(json.dumps(summary,indent=2,allow_nan=False)+'\n')


if __name__=='__main__':
    run()
