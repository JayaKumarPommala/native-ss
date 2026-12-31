import importlib.util
import json
import tempfile
import unittest
from fractions import Fraction
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('historical_trace',ROOT/'benchmarks/ss-historical-frame-clock-trace.py')
audit=importlib.util.module_from_spec(spec);spec.loader.exec_module(audit)

class HistoricalFrameClockTest(unittest.TestCase):
    def test_1860_declared_meridian_arithmetic(self):
        clock=audit.clock_check()
        self.assertEqual(clock['local_minus_nominal_ut_seconds'],18184)
        self.assertEqual(clock['nominal_ut_like_date'],'1859-12-31T18:56:56')
        self.assertTrue(clock['clock_identity_exact'])

    def test_source_common_shift_does_not_change_relative_angle(self):
        core=audit.r.Core(audit.common.old.W,manda_witness=audit.common.old.W)
        t=audit.geo.prior.julian('2026-08-28T04:18:26')
        p=audit.source_snapshot(t,core)
        for changed in p['same_zero_shift_node_minus_sun_deg'].values():
            self.assertAlmostEqual(changed,p['source_node_minus_sun_deg'],places=9)
        self.assertAlmostEqual(audit.wrap(p['mean_minus_180_deg']+p['moon_manda_deg']-p['sun_manda_deg']),p['true_phase_minus_180_deg'],places=9)
        self.assertAlmostEqual(audit.wrap(p['pata_unwrapped_kali_deg']),audit.wrap(p['pata_deg']),places=8)

    def test_four_recorded_traces_and_logging(self):
        with tempfile.TemporaryDirectory() as d:
            log=Path(d)/'trace.jsonl';out=audit.run(log)
            expected=json.loads((ROOT/'research/ss-accuracy/SS_HISTORICAL_FRAME_CLOCK_TRACE.json').read_text())
            self.assertEqual(out,expected)
            self.assertEqual(len(out['events']),4)
            self.assertFalse(out['source_constants_changed'])
            self.assertFalse(out['baseline_changed'])
            for e in out['events']:
                self.assertLess(abs(e['source_local_linear_phase_estimate_minutes']-e['source_minus_nasa_opposition_minutes']),0.1)
            self.assertGreater(len(log.read_text().splitlines()),4)
