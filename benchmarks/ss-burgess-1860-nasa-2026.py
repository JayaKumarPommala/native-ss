#!/usr/bin/env python3
"""Burgess 1860 source replay followed by NASA 2026 source-model rerun.

1860 downstream stages are conditional on the appendix's printed day. NASA
provides reference predictions only; no source constant, epoch or baseline is
adjusted. Solar outputs are necessary bounds, not visibility classifications.
"""
import argparse
import importlib.util
import json
from pathlib import Path
from ss_accuracy import burgess_1860, diagnostics as diag

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('nasa2026',ROOT/'benchmarks/ss-nasa-eclipses-2026.py')
nasa=importlib.util.module_from_spec(spec);spec.loader.exec_module(nasa)


def run(path):
    fixture=json.loads(nasa.FIXTURES.read_text(encoding='utf8'))
    with diag.json_log(path,detail=True):
        with diag.trace('audit',stage='burgess_1860_calendar'):
            strict=burgess_1860.replay()
            conditional=burgess_1860.replay(boundary='PRINTED_DAY')
        with diag.trace('audit',stage='nasa_2026_source_rerun'):
            events=nasa.run(fixture['events'],'UNVE_R94_DECLARED')
    return {'status':'HISTORICAL_CALENDAR_AND_2026_DISCREPANCIES_OPEN',
            'burgess_strict':strict,'burgess_conditional_printed_day':conditional,
            'nasa_2026_reference':fixture['source'],'nasa_2026_events':events,
            'limitations':['Burgess source epoch and tithi/day mismatch are not silently corrected.',
               'Burgess 1860 apparent actual classification is a historical report, not remeasured here.',
               'NASA 2026 values are predictions; source nominal dates are not certified UT.',
               'Solar necessary envelopes cannot establish a global eclipse or false positive.',
               'No SS constant, epoch, baseline or 2026 observer location is changed.']}


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--log',required=True,help='new JSONL diagnostic file')
    args=p.parse_args();print(json.dumps(run(args.log),indent=2))
