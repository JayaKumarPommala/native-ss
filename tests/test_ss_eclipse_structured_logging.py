import importlib.util
import json
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from unittest.mock import patch

import solver_v4
from ss_accuracy import diagnostics as diag, epoch_rules

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('eclipse_trace',ROOT/'benchmarks/ss-structured-eclipse-trace-2026.py')
trace=importlib.util.module_from_spec(spec);spec.loader.exec_module(trace)

class EclipseStructuredLoggingTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.path=Path(self.tmp.name)/'trace.jsonl'

    def records(self):return [json.loads(line) for line in self.path.read_text().splitlines()]

    def test_all_routes_are_opt_in_and_redact_unrecognized_mode(self):
        with patch.object(solver_v4,'_run_request',return_value={'status':'COMPUTED'}) as original:
            with diag.json_log(self.path):
                self.assertEqual(solver_v4.run_request({'mode':'private_mode'}),{'status':'COMPUTED'})
            original.assert_called_once()
        [event]=self.records()
        self.assertEqual(event['event'],'route.done')
        self.assertEqual(event['mode'],'<other>')
        self.assertNotIn('private_mode',self.path.read_text())

    def test_detailed_phase_trace_preserves_output_and_correlates(self):
        req={'mode':'source_accuracy','profile':epoch_rules.PROFILE,'operation':'syzygies',
             'arguments':{'start':'2461101','end':'2461105','axis':'R94_NOMINAL_JD',
                          'kind':'FULL_MOON','manda_witness':'UNVE_R94_DECLARED'}}
        expected=solver_v4.run_request(req)
        with diag.json_log(self.path,detail=True):
            actual=solver_v4.run_request(req)
        self.assertEqual(expected,actual)
        events=self.records();names=[x['event'] for x in events]
        self.assertIn('phase.search.start',names);self.assertIn('phase.root',names)
        self.assertIn('phase.search.done',names);self.assertIn('request.done',names);self.assertIn('route.done',names)
        self.assertEqual(len({x['request_id'] for x in events}),1)
        root=next(x for x in events if x['event']=='phase.root')
        for field in ('sun_mean_deg','moon_mean_deg','sun_apsis_deg','moon_apsis_deg','lunar_node_deg',
                      'sun_manda_deg','moon_manda_deg','sun_true_deg','moon_true_deg','phase_residual_deg'):
            self.assertIn(field,root)

    def test_event_logging_covers_eclipse_geometry(self):
        req={'mode':'source_accuracy','profile':'SS_ECLIPSE_INTERSECTIONS_V1','operation':'eclipse_intersections',
             'arguments':{'start':'2461101','end':'2461105','axis':'R94_NOMINAL_JD',
                          'kind':'LUNAR','manda_witness':'UNVE_R94_DECLARED'}}
        expected=solver_v4.run_request(req)
        with diag.json_log(self.path,detail=True):
            actual=solver_v4.run_request(req)
        self.assertEqual(expected,actual)
        [event]=[x for x in self.records() if x['event']=='eclipse.intersection']
        for field in ('lunar_node_deg','lunar_latitude_arcmin','sun_rate_deg_day','moon_rate_deg_day',
                      'lunar_diameter_arcmin','umbra_diameter_arcmin','result','minimum_status'):
            self.assertIn(field,event)

    def test_session_isolation_and_overlap_rejection(self):
        other=Path(self.tmp.name)/'overlap.jsonl'
        with diag.json_log(self.path):
            diag.event('from.current')
            with ThreadPoolExecutor(max_workers=1) as pool:
                pool.submit(diag.event,'from.other.thread').result()
            with self.assertRaises(RuntimeError),diag.json_log(other):
                self.fail('overlapping diagnostic sessions must not start')
        self.assertEqual([r['event'] for r in self.records()],['from.current'])
        self.assertFalse(other.exists())

    def test_full_audit_logs_limits_and_distinct_scenarios(self):
        result=trace.run(self.path)
        self.assertEqual(result['native_source_events'],4)
        self.assertEqual(result['native_august_inner_contacts'],2)
        self.assertEqual(result['reference_initialized_august_inner_contacts'],0)
        events=self.records();names=[x['event'] for x in events]
        self.assertEqual(names.count('audit.done'),2)
        self.assertIn('eclipse.anchor.initialized',names)
        self.assertIn('nasa.source_comparison',names)
        disagreements=[x for x in events if x['event']=='nasa.reference_discrepancy']
        self.assertEqual([x['event_id'] for x in disagreements],['2026-08-28-lunar'])
        self.assertEqual(disagreements[0]['classification'],'MODEL_REFERENCE_DISAGREEMENT_NOT_PROVEN_BUG')
        self.assertIn('nasa.reference_initialized_comparison',names)
        contacts=[x for x in events if x['event']=='eclipse.contact.search']
        self.assertTrue(contacts)
        self.assertTrue(all(x['exact_sample_roots_included'] and x['tangencies_may_be_missed'] for x in contacts))
        self.assertTrue(all(len(x['root_residuals_arcmin'])==len(x['root_times_nominal_ut']) for x in contacts))
        self.assertFalse(any(x['level']=='ERROR' for x in events))
        with self.assertRaises(FileExistsError):trace.run(self.path)

if __name__=='__main__':unittest.main()
