#!/usr/bin/env python3
"""Attempt independent measured SS epoch; separately replay NASA-model control.

Incomplete real crater observations block initialization; the NASA-only control
is explicitly not used as fallback and is never labelled measured validation.
"""
import argparse
import importlib.util
import json
from pathlib import Path
from ss_accuracy import diagnostics as diag, measured_epoch, r94_workflows as r
ROOT=Path(__file__).resolve().parents[1]
s=importlib.util.spec_from_file_location('framebench',ROOT/'benchmarks/ss-frame-guard-four-eclipses.py')
control=importlib.util.module_from_spec(s);s.loader.exec_module(control)

def run(measurement_log,reference_log):
    observation=json.loads((ROOT/'research/ss-accuracy/MEASURED_CRATER_2022_TESKE.json').read_text())
    example=json.loads((ROOT/'examples/ss_reference_lunar_holdouts_v2.json').read_text())['arguments']
    with diag.json_log(measurement_log,detail=True):
        with diag.trace('eclipse.independent_epoch',stage='measured_evidence_gate'):
            measured=measured_epoch.predict_from_measured_epoch(r.AXIS,evidence=observation,windows=example['windows'])
    if measured['status']!='BLOCKED_INCOMPLETE_MEASURED_STATE' or measured['events']:
        raise ArithmeticError('incomplete crater evidence unexpectedly initialized')
    comparison=control.run(reference_log)
    return {'status':'INDEPENDENT_OBSERVATION_VALIDATION_BLOCKED',
            'measured_epoch':measured,'measured_evidence_source':observation['source'],
            'nasa_reference_only_control':comparison,'independent_measured_holdout_count':0,
            'nasa_reference_holdout_count':len(comparison['four_eclipses']),
            'constants_changed':False,'baseline_changed':False,
            'qualification':'No measured anchor was fabricated; the separately executed NASA reference control is not independent observed validation.'}

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--measurement-log',required=True);p.add_argument('--reference-log',required=True)
    a=p.parse_args();print(json.dumps(run(a.measurement_log,a.reference_log),indent=2))
