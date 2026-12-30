#!/usr/bin/env python3
"""Audit Burgess's own calendar anchor and 2026 eclipse-axis margins.

SS state and NASA predicted eclipse geometry are never mixed as an ephemeris
or used to modify constants. Each margin uses its own model's greatest event.
"""
import argparse
import importlib.util
import json
import logging
from datetime import date
from pathlib import Path
from ss_accuracy import diagnostics as diag, epoch_rules as ep, r94_workflows as r

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('source_nasa_2026',ROOT/'benchmarks/ss-nasa-eclipses-2026.py')
nasa=importlib.util.module_from_spec(spec);spec.loader.exec_module(nasa)

# NASA 2009 prediction sheet, rounded published numbers, not observations.
NASA_REFERENCE={'greatest_ut':'2026-08-28T04:12:49Z','axis_deg':0.4647,
                'umbral_radius_deg':0.6840,'moon_semidiameter_arcmin':15+18.2/60,
                'source':'https://eclipse.gsfc.nasa.gov/LEplot/LEplot2001/LE2026Aug28P.pdf',
                'qualification':'Published rounding; NASA Danjon umbral convention. Not an SS input.'}


def run(path):
    jan=ep.ahargana_calendar(4960,9,7,year_origin='KALI_START',intercalation_adjustment=0)
    feb13=ep.ahargana_calendar(4960,10,13,year_origin='KALI_START',intercalation_adjustment=0)
    feb14=ep.ahargana_calendar(4960,10,14,year_origin='KALI_START',intercalation_adjustment=0)
    day_diff=(date(1860,2,6)-date(1860,1,1)).days
    with diag.json_log(path,detail=True):
        events=nasa.run(json.loads(nasa.FIXTURES.read_text())['events'],'UNVE_R94_DECLARED')
        aug=next(e for e in events if e['id']=='2026-08-28-lunar')
        source_time=aug['source_lunar_contacts']['minimum_source_center_separation_utc_nominal']
        core=r.Core('UNVE_R94_DECLARED',manda_witness='UNVE_R94_DECLARED')
        point=nasa.point(core,nasa.julian(source_time),'LUNAR')
        source_axis=point['source_center_separation_arcmin']
        source_inner=(point['source_umbra_diameter_arcmin']-point['source_moon_diameter_arcmin'])/2
        nasa_axis=NASA_REFERENCE['axis_deg']*60
        nasa_inner=NASA_REFERENCE['umbral_radius_deg']*60-NASA_REFERENCE['moon_semidiameter_arcmin']
        source_margin=source_axis-source_inner
        nasa_margin=nasa_axis-nasa_inner
        # Half of the published last digit: 0.0001 degree for axis and
        # umbra radius, 0.1 arcsecond for lunar semidiameter.
        rounding_bound=2*(0.00005*60)+0.05/60
        # Difference in margins is an algebraic comparison of independently
        # predicted extrema, not a causal decomposition at one common time.
        axis_gap=nasa_axis-source_axis
        inner_gap=nasa_inner-source_inner
        cross={'source_minimum_nominal_ut':source_time,'source_minimum_axis_arcmin':source_axis,
               'source_inner_threshold_arcmin':source_inner,'source_margin_arcmin':source_margin,
               'nasa_reference':NASA_REFERENCE,'nasa_axis_arcmin':nasa_axis,
               'nasa_inner_threshold_arcmin':nasa_inner,'nasa_margin_arcmin':nasa_margin,
               'nasa_margin_rounding_bound_arcmin':rounding_bound,
               'nasa_margin_rounded_input_range_arcmin':[nasa_margin-rounding_bound,nasa_margin+rounding_bound],
               'extrema_axis_difference_arcmin':axis_gap,'extrema_threshold_difference_arcmin':inner_gap,
               'margin_difference_arcmin':nasa_margin-source_margin,
               'identity_residual_arcmin':(nasa_margin-source_margin)-(axis_gap-inner_gap),
               'qualification':'Separate predicted extrema at different times, planes and shadow conventions. Differences are descriptive, not a common-time physical attribution or a correction.'}
        calendar={'printed_jan1_ahargana':1811945,'calculated_jan1_ahargana':jan['kali_ahargana'],
                  'gregorian_calendar_days_jan1_to_feb6':day_diff,
                  'jan1_plus_calendar_days':1811945+day_diff,'printed_feb6_ahargana':1811981,
                  'calculated_feb_day_13':feb13['kali_ahargana'],'calculated_feb_day_14':feb14['kali_ahargana'],
                  'qualification':'Internal cross-check of Burgess’s Jan 1 and Feb 6 examples in the same reprint; not an independently measured epoch. Source naming practice does not prove the missing historical convention.'}
        diag.event('burgess.january_anchor',logging.DEBUG,calendar=calendar)
        diag.event('nasa.august.extrema_comparison',logging.DEBUG,comparison=cross)
    return {'status':'CALENDAR_REASON_AND_2026_TOTALITY_UNRESOLVED','calendar_anchor':calendar,
            'august_extrema_comparison':cross,'nasa_2026_events':events,
            'source_context':'1935 reprint pp.29, 33–35, 339–340; SS I.48–50 and IV.6–15.',
            'limitations':['Burgess calls a civil day by the lunar day ending in it and distinguishes the practical sunrise day from the astronomical midnight day; not proved which boundary he applied in the appendix.',
              'NASA is a rounded predicted reference, not a fitted input or a measurement; its frame, shadow and event time differ from the source model.',
              'Solar necessary bounds are not global eclipse classifications; no constants, epoch, baseline, observer location or Swiss data are changed.']}

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--log',required=True)
    print(json.dumps(run(parser.parse_args().log),indent=2))
