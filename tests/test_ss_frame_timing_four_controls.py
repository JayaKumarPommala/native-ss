import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
s=importlib.util.spec_from_file_location('timing_controls',ROOT/'benchmarks/ss-frame-timing-four-controls.py')
audit=importlib.util.module_from_spec(s);s.loader.exec_module(audit)

class FrameTimingFourControlsTest(unittest.TestCase):
    def test_component_identity_branch_invariance_and_frozen_reference(self):
        with tempfile.TemporaryDirectory() as d:
            log=Path(d)/'trace.jsonl';out=audit.run(log)
            self.assertEqual(out,json.loads((ROOT/'research/ss-accuracy/SS_FRAME_TIMING_FOUR_CONTROLS.json').read_text()))
            self.assertEqual(out['status'],'TIMING_AND_HISTORICAL_FRAME_UNRESOLVED')
            self.assertFalse(out['source_constants_changed']);self.assertFalse(out['baseline_changed'])
            rows=out['cases']['asc_ranganatha']['events']
            self.assertEqual(len(rows),4)
            for e in rows:
                self.assertAlmostEqual(audit.wrap(e['source_mean_phase_minus_180_deg']+e['source_lunar_manda_deg']-e['source_solar_manda_deg']),e['source_true_phase_minus_180_deg'],places=8)
                self.assertLess(e['max_source_phase_change_arcmin_under_plus_minus_sheet_delta_t'],0.75)
            for row in out['control_differences']:
                self.assertLess(abs(row['branch_timing_difference_seconds']),0.001)
                self.assertLess(abs(row['witness_timing_difference_seconds']),10)
            self.assertGreater(len(log.read_text().splitlines()),12)
