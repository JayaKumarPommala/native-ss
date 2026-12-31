"""Check same-plane reference rotation, constant-clock bounds and root values."""
import importlib.util,json,unittest
from pathlib import Path
from fractions import Fraction
from ss_accuracy import r94_workflows as r
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('clock_gate',ROOT/'benchmarks/ss-kali-clock-plane-eclipse-gate.py')
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
class ClockPlaneGateTest(unittest.TestCase):
 @classmethod
 def setUpClass(cls):cls.x=json.loads((ROOT/'research/ss-accuracy/SS_KALI_CLOCK_PLANE_ECLIPSE_GATE.json').read_text())
 def test_four_reference_cases_and_fixed_zero_invariance(self):
  self.assertEqual([x['date'] for x in self.x['events']],['2018-01-31','2018-07-27','2022-05-16','2022-11-08'])
  for event in self.x['events']:
   self.assertEqual(event['swiss_eclipse_type'],'total')
   for value in event['same_plane_zero_rotation_check'].values():self.assertLess(abs(value),1e-8)
 def test_constant_clock_lower_bound(self):
  errors=[x['ss_minus_swiss_opposition_minutes'] for x in self.x['events']];bound=(max(errors)-min(errors))/2
  self.assertAlmostEqual(bound,self.x['common_clock_test']['four_event_common_additive_clock_lower_bound_minutes'],places=8)
  for offset in (-300,-100,0,30,100,300):self.assertGreaterEqual(max(abs(x+offset) for x in errors)+1e-9,bound)
  july=next(x for x in self.x['events'] if x['date']=='2018-07-27');may=next(x for x in self.x['events'] if x['date']=='2022-05-16')
  self.assertAlmostEqual(may['ss_minus_swiss_opposition_minutes']-july['ss_minus_swiss_opposition_minutes'],self.x['common_clock_test']['pair_2018_2022_interval_difference_minutes'],places=8)
 def test_declared_source_axis_and_unmodified(self):
  expected=float((Fraction('588465.5')-r.EPOCH)*24)
  self.assertAlmostEqual(expected,self.x['source_epoch_clock']['meridian_offset_from_declared_jd_hours'],places=10)
  self.assertFalse(self.x['ss_values_seeded_from_swiss']);self.assertFalse(self.x['ss_constants_changed']);self.assertFalse(self.x['baseline_changed']);self.assertIn('UNRESOLVED',self.x['status'])
if __name__=='__main__':unittest.main()
