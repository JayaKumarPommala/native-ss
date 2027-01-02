"""Checks for interval-based clock feasibility without model calibration."""
import os,sys,unittest
sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/benchmarks')
from historical_plane_clock_audit import uniform_clock_interval,eq_halfwidth_required
class ClockFeasibilityTests(unittest.TestCase):
    def test_disjoint_uncertainty_intervals(self):
        rows=[{'observed_minus_modeled_minutes':37,'tolerance_minutes':5},{'observed_minus_modeled_minutes':96,'tolerance_minutes':10}]
        r=uniform_clock_interval(rows);self.assertEqual(r['status'],'DISJOINT');self.assertEqual(r['gap_minutes'],44)
    def test_touching_intervals_are_inclusive(self):
        rows=[{'observed_minus_modeled_minutes':10,'tolerance_minutes':5},{'observed_minus_modeled_minutes':20,'tolerance_minutes':5}]
        r=uniform_clock_interval(rows);self.assertEqual(r['status'],'OVERLAP');self.assertEqual(r['intersection_minutes'],[15,15])
    def test_best_equal_allowance_invariant_to_constant_shift(self):
        rows=[{'observed_minus_modeled_minutes':37},{'observed_minus_modeled_minutes':97}]
        shifted=[{'observed_minus_modeled_minutes':x['observed_minus_modeled_minutes']+100} for x in rows]
        self.assertEqual(eq_halfwidth_required(rows),30);self.assertEqual(eq_halfwidth_required(shifted),30)
    def test_invalid_and_empty_inputs_rejected(self):
        with self.assertRaises(ValueError):uniform_clock_interval([])
        with self.assertRaises(ValueError):uniform_clock_interval([{'observed_minus_modeled_minutes':0,'tolerance_minutes':-1}])
        with self.assertRaises(ValueError):eq_halfwidth_required([{'observed_minus_modeled_minutes':float('nan')}])
if __name__=='__main__':unittest.main()
