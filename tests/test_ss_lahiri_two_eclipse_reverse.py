"""Check two-event Lahiri reverse closure and separate-event cross-tests."""
import importlib.util,json,tempfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('two_reverse',ROOT/'benchmarks/ss-lahiri-two-eclipse-reverse.py')
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
class TwoEclipseReverseTest(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  with tempfile.TemporaryDirectory() as t:cls.x=m.run(str(Path(t)/'trace.jsonl'))
  cls.saved=json.loads((ROOT/'research/ss-accuracy/SS_LAHIRI_TWO_ECLIPSE_REVERSE.json').read_text())
 def test_oppositions_and_inverse_closure(self):
  for case in self.x['cases'].values():
   self.assertLess(abs(case['swiss_lahiri']['phase_from_opposition_deg']),1e-7)
   for body in ('Sun','Moon'):self.assertLess(abs(case['reverse_from_this_opposition'][body]['inverse_replay_residual_deg']),1e-7)
 def test_reverse_differences_are_circular_and_reproducible(self):
  for body in ('Sun','Moon','Rahu'):
   a=self.x['cases']['2018']['reverse_from_this_opposition'][body]['offset_from_baseline_epoch_deg']
   b=self.x['cases']['2022']['reverse_from_this_opposition'][body]['offset_from_baseline_epoch_deg']
   self.assertAlmostEqual(m.m.wrap(b-a),self.x['reverse_offset_2022_minus_2018_deg'][body],places=8)
   self.assertAlmostEqual(self.saved['reverse_offset_2022_minus_2018_deg'][body],self.x['reverse_offset_2022_minus_2018_deg'][body],places=6)
 def test_cross_test_does_not_claim_a_contact_or_solution(self):
  for v in self.x['cross_tests'].values():
   self.assertEqual(v['at_source_opposition']['classification'],'total_candidate')
   self.assertEqual(v['at_evidence_time']['classification'],'no_umbra')
  self.assertFalse(self.x['ss_constants_changed']);self.assertFalse(self.x['baseline_changed']);self.assertIn('NOT_A_HISTORICAL',self.x['status'])
if __name__=='__main__':unittest.main()
