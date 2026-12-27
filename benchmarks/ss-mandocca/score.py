"""Read sealed native results. Swiss positions are used only in this external check."""
import csv
from datetime import date
from fractions import Fraction as Q
import json
import logging
import math
from tempfile import NamedTemporaryFile

from diagnostics import HERE,event,finite,main,require,stage
from displacement import harmonic,RAD,at_date,modes,pack,mk,ph,rs


def start(year):
    return date(year,1,1).toordinal()+Q('1721424.5')


def position(swe,jd,body):
    flags = swe.FLG_MOSEPH | swe.FLG_TRUEPOS | swe.FLG_NONUT
    result,status = swe.calc_ut(float(jd),body,flags)
    require(status>=0 and status & flags==flags,'SWISS_FLAGS',body=body,jd=str(jd),flags=status)
    require(all(map(math.isfinite,result[:3])) and 0<=result[0]<360 and result[2]>0,
            'SWISS_POSITION',body=body,jd=str(jd))
    return result


def peak(distance,left,right):
    # Unimodal bracket from a daily local maximum. Check the result independently.
    for _ in range(40):
        a,b = (2*left+right)/3,(left+2*right)/3
        if distance(a)<distance(b):
            left = a
        else:
            right = b
    t = (left+right)/2
    require(distance(t)>max(distance(t-.01),distance(t+.01)),'APOGEE_BRACKET',jd=t)
    return t


def apogees(year,swe):
    lo,hi = float(start(year)),float(start(year+20))
    def distance(jd):
        return position(swe,jd,swe.MOON)[2]
    rows = []
    a,b = distance(lo-2),distance(lo-1)
    for day in range(int(hi-lo)+2):
        c = distance(lo+day)
        if a<b>=c:
            time = peak(distance,lo+day-2,lo+day)
            if lo<=time<hi:
                lon,_,r = position(swe,time,swe.MOON)[:3]
                mean = position(swe,time,swe.MEAN_APOG)[0]
                sun = position(swe,time,swe.SUN)[0]
                axis = float(2*at_date(Q(str(time)))[2]%360)
                rows.append(dict(year=year,jd_ut=time,radius_au=r,moon_deg=lon,sun_deg=sun,
                                 mean_apogee_deg=mean,axis_deg=axis,offset_deg=(lon-mean+180)%360-180))
        a,b = b,c
    # Sampling integrity check only. No clipping or imputation.
    gaps = [y['jd_ut']-x['jd_ut'] for x,y in zip(rows,rows[1:])]
    period = float(360/(ph.L-ph.A))
    require(gaps and all(period/2<gap<period*1.5 for gap in gaps) and
            rows[0]['jd_ut']-lo<period*1.5 and hi-rows[-1]['jd_ut']<period*1.5,
            'APOGEE_GAP',year=year)
    return rows


def compare_dates(year,swe,window):
    from invert import archive
    data,angles = [],[]
    old = [r for y in (year,year+10) for r in archive(y,'swiss')]
    grid = list(rs.grid(year))
    require(len(old)==len(grid)==window['samples'],'WINDOW_COUNT',year=year)
    max_error = 0.
    for (jd,_),prior in zip(grid,old):
        require(prior[0]==jd,'DATE_MISMATCH',jd=str(jd))
        lon,_,r = position(swe,jd,swe.MOON)[:3]
        max_error = max(max_error,abs((lon-prior[1]+180)%360-180),abs(r/prior[3]-1))
        m,d,x,e = at_date(jd)
        l = float((ph.L*(jd-ph.AXIS+ph.ep.KALI_DAYS))%360)
        angles.append(math.radians(e))
        data.append(complex(math.log(r),RAD*((lon-l+180)%360-180)))
    require(max_error<1e-9,'ARCHIVE_DRIFT',year=year,max_error=max_error)
    result = pack(*modes(data,angles,window=True))
    result['max_input_discrepancy'] = max_error
    event('SWISS_REPLAY',year=year,samples=len(data),max_error=max_error)
    return result


def review(native):
    with (HERE.parent/'ss-lunar-inverse/decades.csv').open() as f:
        rows = list(csv.DictReader(f))
    require([int(r['year']) for r in rows]==[*range(1500,2010,10),2021],
            'DECADE_SCHEDULE')
    pos,neg = [],[]
    for row in rows:
        def value(k):
            return complex(float(row[k+'_real']),float(row[k+'_imag']))
        r,l = value('radius'),value('longitude')
        pos.append(finite(abs(r+1j*l)/2,'positive'))
        neg.append(finite(abs(r-1j*l)/2,'negative'))
    carrier = native['carriers'][mk.TABLE]
    a,b = carrier['positive_size'],carrier['negative_size']
    p,q = math.fsum(pos)/len(rows),math.fsum(neg)/len(rows)
    limit = max(v['positive_upper'] for v in native['carriers'].values())
    mismatch = min(pos)>limit
    event('ANGLE_ONLY_TEST',logging.WARNING if mismatch else logging.INFO,
          result='INSUFFICIENT' if mismatch else 'NOT_EXCLUDED',upper=limit,swiss_min=min(pos))
    return dict(decades=len(rows),samples=sum(int(r['samples']) for r in rows),
                mean_positive=p,mean_negative=q,min_positive=min(pos),ratio_of_means=p/q,
                required_positive_factor=p/a,required_negative_factor=q/b,
                positive_bound_both_tables=limit,insufficient=mismatch)


def score():
    import swisseph as swe
    native = json.loads((HERE/'native.json').read_text())
    require(native['base']==json.loads((HERE/'freeze.json').read_text())['commit'],'STALE_RESULT')
    windows,events = {},[]
    for year in rs.YEARS:
        with stage('swiss',year=year):
            values = compare_dates(year,swe,native['windows'][str(year)])
            rows = apogees(year,swe)
            values['apogees'] = harmonic(rows)
            event('APOGEE_FIT',year=year,**values['apogees'])
            events.extend(rows)
            windows[str(year)] = values
    comparison = review(native)
    with NamedTemporaryFile('w',dir=HERE,delete=False,newline='') as f:
        writer = csv.DictWriter(f,fieldnames=events[0].keys(),lineterminator='\n')
        writer.writeheader()
        writer.writerows(events)
    from pathlib import Path
    Path(f.name).replace(HERE/'apogees.csv')
    return dict(swiss=swe.version,backend='Moshier',windows=windows,archive=comparison)


if __name__=='__main__':
    main(score)
