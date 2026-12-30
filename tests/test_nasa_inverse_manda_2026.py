import importlib.util
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('inverse_manda',ROOT/'benchmarks/ss-nasa-inverse-manda-2026.py')
trace=importlib.util.module_from_spec(spec);spec.loader.exec_module(trace)

class InverseMandaTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.core=trace.reverse.contact.initial_core()
        cls.result=trace.run()

    def test_inverse_replays_each_candidate(self):
        for row in self.result['results']:
            self.assertEqual(row['inverse_status'],'SOLVED_QUADRANTS')
            self.assertEqual(len(row['candidate_apsides']),2)
            for c in row['candidate_apsides']:
                self.assertAlmostEqual(c['replay_manda_deg'],row['reference_conditioned_manda_deg'],places=8)

    def test_zero_extreme_and_unreachable(self):
        mean=42.
        zero=trace.inverse_manda_quadrants(self.core,mean,0)
        self.assertEqual(zero['candidate_apsides_deg'],[42.,222.])
        peak=self.core.manda_correction(mean,mean+90,'Moon')
        extreme=trace.inverse_manda_quadrants(self.core,mean,peak)
        self.assertEqual(len(extreme['candidate_apsides_deg']),1)
        self.assertEqual(trace.inverse_manda_quadrants(self.core,mean,peak+1)['status'],'OUTSIDE_SOURCE_MANDA_RANGE')
        with self.assertRaises(ValueError):trace.inverse_manda_quadrants(self.core,float('nan'),0)

    def test_rounding_bound_does_not_reconcile_proxy_gap(self):
        for row in self.result['results']:
            a=row['radius_parallax_reverse_gap']
            self.assertGreater(a['rounding_only_interval_arcmin'][0],5)
        with self.assertRaises(ValueError):trace.rounded_hp_gap(0,50)

if __name__=='__main__':unittest.main()
