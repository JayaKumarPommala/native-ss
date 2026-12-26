"""Diagnostic tracing, invariants and injected fault reporting."""
import copy
import json
from pathlib import Path
import unittest
from unittest.mock import patch
import numpy as np
from solver_v4 import run_request
from ss_accuracy.birth_workflow import Config, Evaluator, source_replay, WitnessNative
from ss_accuracy.birth_diagnostics import finite

ROOT=Path(__file__).resolve().parents[1]
EXAMPLE=ROOT/'examples/birth_workflow_sector_clock.json'

def req():
    r=json.loads(EXAMPLE.read_text())
    r['solver']['trace_diagnostics']=True
    return r

def contradictory():
    r=req();r['stars']=[];r['geometry']=False
    r['search_window']={'start_native_day':0,'end_native_day':50}
    r['solver']['strategy']='INTERVAL_SCREEN'
    r['constraints']=[{'id':'a','kind':'longitude','body':'Sun','longitude_deg':15,'tolerance_deg':.01},
                      {'id':'b','kind':'longitude','body':'Sun','longitude_deg':195,'tolerance_deg':.01}]
    return r

class BirthDiagnosticsTests(unittest.TestCase):
    def test_optional_trace_does_not_change_results(self):
        r=req()
        plain=copy.deepcopy(r);del plain['solver']['trace_diagnostics']
        with self.assertLogs('ss.birth_workflow',level='INFO') as log:
            traced=run_request(r)
        reference=run_request(plain)
        self.assertEqual(traced['status'],reference['status'])
        self.assertEqual(traced['results'][0]['representative_native_day'],reference['results'][0]['representative_native_day'])
        self.assertEqual(traced['results'][0]['grahas'],reference['results'][0]['grahas'])
        self.assertEqual(traced['candidate_window_count'],reference['candidate_window_count'])
        self.assertNotIn('true_gate_trace',reference['diagnostics'])
        self.assertTrue(any('PHASE_GATE' in line for line in log.output))
        self.assertTrue(any('TRUE_GATE' in line for line in log.output))
        d=traced['diagnostics']
        self.assertEqual(d['true_gate_trace']['first_exclusion_count'],d['rejected_intervals'])
        self.assertLessEqual(len(d['true_gate_trace']['rejected_sample_source_replays']),8)

    def test_normal_no_match_is_not_an_error_and_first_exclusion_counts(self):
        with self.assertLogs('ss.birth_workflow',level='INFO') as log:
            r=run_request(contradictory())
        self.assertEqual(r['status'],'NO_MATCH_WITHIN_MODEL')
        self.assertTrue(r['search_complete'])
        self.assertFalse(any('ERROR:' in x for x in log.output))
        trace=r['diagnostics']['true_gate_trace']
        self.assertEqual(trace['first_exclusion_count'],r['diagnostics']['rejected_intervals'])
        for g in trace['gates']:
            self.assertEqual(g['intervals_entering'],g['intervals_excluded']+g['intervals_passing_necessary_check'])
            if g['intervals_excluded']:
                self.assertGreater(g['closest_certified_rejection']['excess_over_allowed'],0)
        self.assertGreater(len(trace['rejected_sample_source_replays']),0)

    def test_nonfinite_kernel_fault_raises_instead_of_no_match(self):
        with patch.object(Evaluator,'value',lambda self,c:np.full(len(self.t),np.nan)):
            with self.assertLogs('ss.birth_workflow',level='ERROR') as log:
                with self.assertRaisesRegex(ArithmeticError,'nonfinite'):
                    run_request(contradictory())
        self.assertTrue(any('NUMERIC_NONFINITE stage=true_position' in line for line in log.output))
        self.assertTrue(any('BIRTH_WORKFLOW_INTERNAL_FAILURE' in line for line in log.output))

    def test_stage_mismatch_names_body_and_field(self):
        c=Config(req());original=WitnessNative.planet_stages
        def corrupt(self,t,k):
            trace=original(self,t,k)
            if k=='Jupiter':trace['full_manda']=trace['full_manda']+.01
            return trace
        with patch.object(WitnessNative,'planet_stages',corrupt):
            with self.assertLogs('ss.birth_workflow',level='ERROR') as log:
                with self.assertRaisesRegex(ArithmeticError,'Jupiter.full_manda'):
                    source_replay(c,1800000.)
        self.assertTrue(any('SOURCE_REPLAY_MISMATCH body=Jupiter field=full_manda' in x for x in log.output))

    def test_source_stages_match_both_witnesses_and_signs(self):
        for witness in ('GRETIL_NUMBER_WORDS','RANGANATHA_RECURRENCE'):
            for sign in (-1,1):
                r=req();r['witness']=witness;r['ayana_sign']=sign
                c=Config(r)
                with self.assertLogs('ss.birth_workflow',level='DEBUG') as log:
                    _,diff=source_replay(c,1800000.12345)
                self.assertLess(diff,1e-7)
                self.assertTrue(any('SOURCE_STAGE body=Saturn field=full_shighra' in x for x in log.output))

    def test_validation_and_budget_are_warning_not_internal_fault(self):
        r=req();r['ayana_sign']=0
        with self.assertLogs('ss.birth_workflow',level='WARNING') as log:
            with self.assertRaises(ValueError):run_request(r)
        self.assertTrue(any('REQUEST_VALIDATION_FAILED' in x for x in log.output))
        r=contradictory();r['solver']['max_nodes']=1
        with self.assertLogs('ss.birth_workflow',level='WARNING') as log:
            result=run_request(r)
        self.assertEqual(result['status'],'SEARCH_BUDGET_EXHAUSTED')
        self.assertTrue(any('SEARCH_BUDGET_EXHAUSTED' in x for x in log.output))

    def test_infinite_guard(self):
        with self.assertLogs('ss.birth_workflow',level='ERROR'):
            with self.assertRaises(ArithmeticError):
                finite([1.,np.inf],stage='injected',constraint='test',native_day=[1.,2.])
