"""Optional fresh Swiss replay using a direct complex sum, independent of split()."""
import cmath
import csv
from datetime import date
from fractions import Fraction as Q
import json
import logging
import math
from pathlib import Path

from ss_accuracy import epoch_rules as ep

HERE = Path(__file__).resolve().parent


def beginning(year):
    return Q('1721425.5')+date(year,1,1).toordinal()-1


def direct(year,swe,flags):
    start = beginning(year)
    count = int(beginning(year+10)-start)
    values = []
    for j in range(count):
        jd = start+j
        t = jd-ep.AXES['R94_NOMINAL_JD']+ep.KALI_DAYS
        l,s,a = (ep.phase_from_creation(body,t) for body in ('MOON','SUN','MOON_APOGEE'))
        position,status = swe.calc_ut(float(jd),swe.MOON,flags)
        if status<0 or status & flags != flags:
            raise ValueError(f'unexpected Swiss flags at {jd}')
        z = complex(math.log(position[2]),math.radians((position[0]-float(l)+180)%360-180))
        turn = cmath.exp(1j*math.radians((l-2*s+a+180)%360))
        values.append((math.sin(math.pi*j/(count-1))**2,z,turn))
    norm = math.fsum(w for w,z,u in values)
    center = sum(w*z for w,z,u in values)/norm
    return (count,sum(w*(z-center)*u.conjugate() for w,z,u in values)/norm,
            sum(w*(z-center)*u for w,z,u in values)/norm)


def run():
    import swisseph as swe
    flags = swe.FLG_MOSEPH | swe.FLG_TRUEPOS | swe.FLG_NONUT
    with (HERE.parent/'ss-lunar-inverse/decades.csv').open() as f:
        rows = list(csv.DictReader(f))
    if [int(row['year']) for row in rows]!=[*range(1500,2010,10),2021]:
        raise ValueError('unexpected years')
    errors,samples = [],0
    for row in rows:
        y = int(row['year'])
        n,plus,minus = direct(y,swe,flags)
        if n!=int(row['samples']):
            raise ValueError(f'unexpected date count in {y}')
        for k,z in [('radius',plus+minus.conjugate()),('longitude',(plus-minus.conjugate())/1j)]:
            reference = complex(float(row[k+'_real']),float(row[k+'_imag']))
            err = abs(z-reference)
            if not err<1e-10:
                raise ArithmeticError(f'coefficient mismatch for {k} in {y}')
            errors.append(err)
        samples += n
        logging.info('SS_ROTATION_REPLAY year=%d n=%d max_error=%.4g',y,n,max(errors[-2:]))
    return dict(swiss=swe.version,backend='Moshier',flags=flags,decades=len(rows),
                daily_samples=samples,complex_coefficients=len(errors),max_abs_error=max(errors))


if __name__=='__main__':
    logging.basicConfig(level=logging.INFO)
    print(json.dumps(run(),indent=2,allow_nan=False))
