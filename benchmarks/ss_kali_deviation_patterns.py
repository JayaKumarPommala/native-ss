#!/usr/bin/env python3
"""Describe previously stored SS–Swiss long-run and opposition differences.

This script does not run Swiss, use observed states to initialize SS, alter
constants, or fit and apply a correction. The results are model comparisons.
"""
import csv
import gzip
import json
import math
import statistics
from pathlib import Path
from ss_accuracy.r94_workflows import RATES

ROOT = Path(__file__).resolve().parents[1] / 'research' / 'ss-accuracy'
YEARS = (-2000, -1000, 0, 500, 1000, 1500, 1900, 2026)


def main():
    with gzip.open(ROOT/'SS_LAHIRI_DRIFT_RATES.csv.gz','rt',encoding='utf8',newline='') as f:
        annual = {int(r['astronomical_year']):r for r in csv.DictReader(f)}
    with (ROOT/'SS_LAHIRI_DRIFT_RATES.json').open(encoding='utf8') as f:
        longrun = json.load(f)
    with (ROOT/'SS_LAHIRI_PHASE_ANOMALY_HOLDOUT.csv').open(encoding='utf8',newline='') as f:
        moons = sorted(csv.DictReader(f),key=lambda x:float(x['jd_ut']))
    if len(moons)!=334: raise ValueError('expected 334 full-moon roots')
    gaps=[float(b['jd_ut'])-float(a['jd_ut']) for a,b in zip(moons,moons[1:])]
    if not all(25<g<35 for g in gaps): raise ValueError('full-moon series has a gap')
    lags=[]
    for lag in (6,14,28):
        pairs=list(zip(moons,moons[lag:]))
        x=[float(a['source_minus_reference_opposition_minutes']) for a,b in pairs]
        y=[float(b['source_minus_reference_opposition_minutes']) for a,b in pairs]
        if not all(math.isfinite(v) for v in x+y): raise ValueError('invalid residual')
        lags.append({'full_moon_lag':lag,'pairs':len(pairs),'pearson_correlation':statistics.correlation(x,y),
                     'mean_elapsed_days':statistics.fmean(float(b['jd_ut'])-float(a['jd_ut']) for a,b in pairs),
                     'mean_absolute_difference_minutes':statistics.fmean(abs(a-b) for a,b in zip(x,y))})
    syn=360/float(RATES['Moon']-RATES['Sun'])
    anom=360/float(RATES['Moon']-RATES['Moon.apsis'])
    results={'endpoint_kali0':{'phase_deg':longrun['phase_endpoint_diagnostic']['start_phase_residual_ut_deg'],
              'node_deg':longrun['node_exact_annual_unwrap_prior']['2022']['initial_residual_deg']},
             'annual_snapshots':[{'astronomical_year':y,'phase_annual_mean_deg':float(annual[y]['phase_deg']),
               'node_july1_deg':float(annual[y]['node_residual_deg']),'sample_count':int(annual[y]['sample_count'])} for y in YEARS],
             'root_period':{'start':moons[0]['date'],'end':moons[-1]['date'],'samples':len(moons),'lags':lags},
             'ss_fixed_mean_motion_periods_days':{'synodic':syn,'anomalistic':anom,
               'fourteen_synodic':14*syn,'fifteen_anomalistic':15*anom,
               'cycle_difference_minutes':(14*syn-15*anom)*1440},
             'qualifications':['All residuals compare SS with Swiss, not measurements.',
               'Annual phase values and July 1 mean-node values are sampled at different times.',
               'Source time and physical plane equivalence are unverified, especially at Kali.',
               'Lag analysis covers only 2000–2026; overlapping pairs and post-exploration lags do not establish a statistically independent cycle.',
               'An approximate source anomaly recurrence does not imply exactly recurring physical eclipse errors.']}
    print(json.dumps(results,indent=2,allow_nan=False))


if __name__ == '__main__': main()
