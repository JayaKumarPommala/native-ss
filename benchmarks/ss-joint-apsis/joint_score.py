"""Score the native trials against independently recomputed Swiss coordinates."""
import cmath
import csv
import json
import logging
import math
from pathlib import Path

import score as old
import apsis_events as peaks
from diagnostics import event,main,require,stage
import joint_apsis as j

HERE = Path(__file__).resolve().parent


def review(records,bounds):
    lower = min(math.hypot(a,b) for a,b in records)
    pos = min(a for a,b in records)
    return dict(mean_positive=math.fsum(a for a,b in records)/len(records),
                mean_negative=math.fsum(b for a,b in records)/len(records),
                min_positive=pos,min_pair_norm=lower,
                required_rms_deg=math.degrees((lower-bounds['radial_half_bound'])/bounds['angular_lipschitz']),
                solar_only_excluded=pos>bounds['solar_angle_positive_limit'],
                reference_excluded=lower>bounds['reference_joint_norm_limit'])


def daily(swe,bounds):
    from verify_swiss import direct
    flags = swe.FLG_MOSEPH | swe.FLG_TRUEPOS | swe.FLG_NONUT
    with (HERE.parent/'ss-lunar-inverse/decades.csv').open() as f:
        rows = list(csv.DictReader(f))
    require([int(r['year']) for r in rows]==[*range(1500,2010,10),2021],'DECADE_SCHEDULE')
    records,errors,longitudes = [],[],[]
    for row in rows:
        y = int(row['year'])
        n,a,b = direct(y,swe,flags)
        require(n==int(row['samples']),'DECADE_COUNT',year=y)
        for name,z in [('radius',a+b.conjugate()),('longitude',(a-b.conjugate())/1j)]:
            prior = complex(float(row[name+'_real']),float(row[name+'_imag']))
            diff = abs(prior-z)
            require(diff<1e-10,'ARCHIVE_DRIFT',year=y,channel=name,error=diff)
            errors.append(diff)
        event('REPLAY',year=y,count=n,positive=abs(a),negative=abs(b))
        records.append((abs(a),abs(b)))
        longitudes.append(math.degrees(abs(a-b.conjugate())))
    return dict(**review(records,bounds),max_replay_error=max(errors),decades=len(rows),
                mean_longitude_deg=math.fsum(longitudes)/len(longitudes),
                samples=sum(int(row['samples']) for row in rows))


def compare():
    import swisseph as swe
    native = json.loads((HERE/'native.json').read_text())
    maxima = json.loads((HERE/'peaks.json').read_text())
    require(native['base']==maxima['base']==json.loads((old.HERE/'freeze.json').read_text())['commit'],
            'STALE_NATIVE_RESULTS')
    with stage('decades'):
        comparison = daily(swe,native['bounds'][j.mk.TABLE])
        event('JOINT_BOUNDS',logging.WARNING if comparison['reference_excluded'] else logging.INFO,
              **comparison)
    paired = {}
    for year,grid in native['windows'].items():
        with stage('paired',year=year):
            swiss = old.compare_dates(int(year),swe,grid['received'])
            events = old.apogees(int(year),swe)
            for r in events:
                r['log_radius'] = math.log(r['radius_au'])
            ref = peaks.fit(events)
            event('SWISS_MAXIMA',year=year,**ref)
            comparisons = {}
            for kind,trial in grid.items():
                require(ref['samples']==maxima['windows'][year][kind]['samples'],'PEAK_COUNT',year=year)
                channels = {}
                for sign in ('positive','negative'):
                    z,v = complex(*trial[sign]),complex(*swiss[sign])
                    channels[sign] = dict(fraction=abs(z/v),vector_error=abs(z-v),
                                          phase_deg=math.degrees(cmath.phase(z/v)) if abs(z)>1e-6 else None)
                comparisons[kind] = channels
            trial = 'lunar_axis_joint'
            cosine = maxima['windows'][year][trial]['log_radius_cos']
            event('DISTANCE_SIGN',logging.WARNING if cosine*ref['log_radius_cos']<0 else logging.INFO,
                  year=year,trial=trial,model=cosine,swiss=ref['log_radius_cos'],
                  negative_phase_error_deg=comparisons[trial]['negative']['phase_deg'])
            paired[year] = dict(swiss=swiss,apogees=ref,trials=comparisons)
    return dict(swiss=swe.version,backend='Moshier',daily=comparison,paired=paired)


if __name__=='__main__':
    main(compare)
