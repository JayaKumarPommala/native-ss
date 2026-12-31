#!/usr/bin/env python3
"""Kali-forward SS versus cached geocentric NASA reference; diagnostic fits only."""
import argparse
import datetime as dt
from fractions import Fraction
import json
import logging
import math
from pathlib import Path
import statistics

from ss_accuracy import diagnostics as diag, r94_workflows as r
from ss_recovered import ss_source_eclipse_rules as iv

ROOT = Path(__file__).resolve().parents[1]
INPUT = ROOT / 'research/ss-accuracy/NASA_KALI_DRIFT_SPLIT_INPUT.json'
WITNESS = 'UNVE_R94_DECLARED'


def wrap(value):
    return (value + 180.0) % 360.0 - 180.0


def longitude(vector):
    return math.degrees(math.atan2(vector[1], vector[0])) % 360


def node(vector):
    x, y, z, vx, vy, vz = vector
    hx, hy = y * vz - z * vy, z * vx - x * vz
    if math.hypot(hx, hy) < 1e-12:
        raise ValueError('undefined orbital node')
    return math.degrees(math.atan2(hx, -hy)) % 360


def compare(core, row):
    t = Fraction(str(row['jd_ut']))
    p = core.reduced(t)
    sun, moon = core.corrected(t, 'Sun'), core.corrected(t, 'Moon')
    ref_sun, ref_moon = longitude(row['sun_km_s']), longitude(row['moon_km_s'])
    ref_node = node(row['moon_km_s'])
    phase = wrap(wrap(moon['longitude_deg'] - sun['longitude_deg']) - wrap(ref_moon - ref_sun))
    node_sun = wrap(wrap(p['Rahu'] - sun['longitude_deg']) - wrap(ref_node - ref_sun))
    moon_node = wrap(wrap(moon['longitude_deg'] - p['Rahu']) - wrap(ref_moon - ref_node))
    if abs(wrap(phase - node_sun - moon_node)) > 1e-8:
        raise ArithmeticError('relative-angle identity failed')
    ref_beta = math.degrees(math.atan2(row['moon_km_s'][2], math.hypot(*row['moon_km_s'][:2]))) * 60
    beta = iv.lunar_latitude_for_core(core, moon['longitude_deg'], p['Rahu'])
    time = dt.datetime(2000, 1, 1, 12) + dt.timedelta(days=float(t) - 2451545)
    out = {'jd_ut':float(t), 'utc_like':time.isoformat()+'Z', 'year':time.year,
           'phase_deg':phase, 'node_sun_deg':node_sun, 'moon_node_deg':moon_node,
           'source_latitude_arcmin':beta, 'reference_j2000_latitude_arcmin':ref_beta,
           'latitude_difference_arcmin':beta-ref_beta,
           'source_sun_mean_deg':p['Sun'], 'source_moon_mean_deg':p['Moon'],
           'source_solar_mandocca_deg':p['Sun.apsis'], 'source_lunar_mandocca_deg':p['Moon.apsis'],
           'source_lunar_pata_deg':p['Rahu'], 'source_solar_manda_deg':sun['manda_deg'],
           'source_lunar_manda_deg':moon['manda_deg']}
    diag.event('kali.drift.sample', logging.DEBUG, **out)
    return out


def linear_fit(rows, key):
    # Estimate trend from year-group means: samples within an annual group are
    # correlated; the six centuries are not 96 independent historical epochs.
    years = sorted({row['year'] for row in rows})
    points = [(float(y), statistics.fmean(row[key] for row in rows if row['year'] == y)) for y in years]
    if len(points) < 2:
        raise ValueError('at least two training years required')
    if max(v for _, v in points) - min(v for _, v in points) >= 180:
        raise ValueError('angular branch ambiguous; do not fit wrapped residuals')
    xm = statistics.fmean(x for x, _ in points)
    ym = statistics.fmean(y for _, y in points)
    slope = sum((x-xm)*(y-ym) for x,y in points)/sum((x-xm)**2 for x,_ in points)
    return {'reference_year':xm, 'value_at_reference_year':ym, 'slope_deg_per_century':slope*100,
            'training_group_means':[{'year':int(x),'residual_deg':y} for x,y in points]}


def predicted(fit, year):
    return fit['value_at_reference_year'] + fit['slope_deg_per_century']*(year-fit['reference_year'])/100


def evaluate(rows, fit, key):
    errors=[row[key] for row in rows]
    deviations=[wrap(row[key]-predicted(fit,row['year'])) for row in rows]
    return {'count':len(rows), 'mean_raw_residual_deg':statistics.fmean(errors),
            'raw_rmse_deg':math.sqrt(statistics.fmean(x*x for x in errors)),
            'trend_diagnostic_deviation_rmse_deg':math.sqrt(statistics.fmean(x*x for x in deviations)),
            'trend_diagnostic_deviation_mean_deg':statistics.fmean(deviations)}


def run(log_path):
    fixture=json.loads(INPUT.read_text())
    training, holdout=fixture['training'], fixture['holdout']
    if not training or not holdout or any(not 2232400 <= x['jd_ut'] < 2415385.5 for x in training) or any(not 2451544.5 <= x['jd_ut'] < 2461406.5 for x in holdout):
        raise ValueError('input outside declared date split')
    core=r.Core(WITNESS, manda_witness=WITNESS)
    with diag.json_log(log_path,detail=True):
        with diag.trace('kali.drift',stage='train_then_holdout',train_count=len(training),holdout_count=len(holdout)):
            tr=[compare(core,x) for x in training]
            # Freeze the fits before reading any holdout outputs.
            fits={k:linear_fit(tr,k) for k in ('phase_deg','node_sun_deg','moon_node_deg')}
            val=[compare(core,x) for x in holdout]
    epoch=core.reduced(r.EPOCH)
    return {'status':'CONDITIONAL_DRIFT_EXPERIMENT', 'epoch_jd_nominal':str(r.EPOCH),
            'epoch_phases_deg':epoch,'training_count':len(tr),'validation_count':len(val),
            'training_fits':fits,
            'validation':{k:evaluate(val,fit,k) for k,fit in fits.items()},
            'validation_by_year':{str(y):{k:evaluate([z for z in val if z['year']==y],fit,k) for k,fit in fits.items()} for y in sorted({z['year'] for z in val})},
            'last_validation_sample':val[-1], 'training_samples':tr, 'validation_samples':val,
            'limitations':['NASA DE441 states are fitted model outputs, not individual measured Sun–Moon states.',
             'Sun-relative longitude differences remove common zero rotation only, not unequal plane orientation or geometric/apparent differences.',
             'Reference osculating node and SS mean pata are different quantities; the node trend mixes their definitions.',
             'SS R94 nominal JD is assumed UT-like; Kali mapping and SS reference plane are not independently certified.',
             'Fit uses six annual groups 1400–1900, each with 16 samples at 24-day spacing. It is a diagnostic extrapolation, never applied to source constants or events.',
             'Holdout dates test temporal extrapolation, not independent observation or strict ephemeris independence; the DE441 solution incorporates modern observations.',
             'Phase residual is not an eclipse timing residual; division by a mean rate would be only an approximation. Solar and lunar absolute errors are not separately identified.']}


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--log',required=True);p.add_argument('--output',required=True)
    args=p.parse_args(); result=run(args.log)
    Path(args.output).write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:result[k] for k in ('status','epoch_jd_nominal','epoch_phases_deg','training_count','validation_count','training_fits','validation','last_validation_sample')},indent=2))
