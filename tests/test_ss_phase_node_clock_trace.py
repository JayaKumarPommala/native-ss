"""Tests for the conditional phase/node diagnostic and independent calculations."""
import importlib.util
import json
import math
import os
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('phase_node_trace', ROOT/'benchmarks/ss-phase-node-clock-trace.py')
trace = importlib.util.module_from_spec(spec)
spec.loader.exec_module(trace)

class PhaseNodeTraceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data=json.loads((ROOT/'research/ss-accuracy/SS_PHASE_NODE_CLOCK_TRACE.json').read_text())

    def test_angular_decomposition(self):
        self.assertEqual(len(self.data['cases']),5)
        for row in self.data['cases']:
            phase=row['source_minus_swiss_relative_phase_deg']
            axis=row['source_minus_swiss_node_minus_sun_deg']
            arc=row['source_minus_swiss_moon_minus_mean_node_deg']
            self.assertAlmostEqual(trace.wrap(phase-axis-arc),0,places=8)
            self.assertAlmostEqual((row['source_opposition_jd_ut_like']-row['swiss_opposition_jd_ut'])*1440,
                                   row['source_minus_swiss_opposition_minutes'],places=7)
        self.assertFalse(self.data['constants_changed'])

    def test_root_finder_rejects_unbracketed_branch(self):
        self.assertAlmostEqual(trace.root_near(lambda x:x-100.25,100),100.25)
        with self.assertRaises(ValueError):
            trace.root_near(lambda x: 2.0,100)
        with self.assertRaises(ValueError):
            trace.root_near(lambda x: 180*(x-100),100)

    def test_swiss_and_source_recalculate_sample(self):
        ephe=os.environ.get('SS_SWISS_EPHE_PATH','/tmp/ss-swiss-eph')
        if not (Path(ephe)/'semo_18.se1').exists():
            self.skipTest('Swiss ephemeris files unavailable')
        trace.sw.set_ephe_path(ephe)
        core=trace.ayana_frame.CommentarySubtractCore(trace.WITNESS,manda_witness=trace.WITNESS)
        expected=self.data['cases'][-1]
        with tempfile.TemporaryDirectory() as tmp:
            with trace.diag.json_log(str(Path(tmp)/'trace.jsonl'),detail=True):
                actual=trace.check(core,expected['sample_jd_ut'],expected['label'],expected['provenance'])
        for key in ('source_minus_swiss_relative_phase_deg','source_minus_swiss_node_minus_sun_deg',
                    'source_beta_arcmin','swiss_beta_arcmin','source_minus_swiss_opposition_minutes'):
            self.assertAlmostEqual(actual[key],expected[key],places=5)

if __name__=='__main__':
    unittest.main()
