"""Verify rational forward/reverse closure, not observational accuracy."""
import importlib.util,json,tempfile,unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('kali_reverse',ROOT/'benchmarks/ss-2018-kali-lahiri-reverse.py')
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
class KaliLahiriReverseTest(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  with tempfile.TemporaryDirectory() as d:cls.x=m.run(str(Path(d)/'trace.jsonl'))
  cls.saved=json.loads((ROOT/'research/ss-accuracy/SS_2018_KALI_LAHIRI_REVERSE.json').read_text())
 def test_kali_initial_state_and_forward_closure(self):
  p=self.x['source_kali_mean_phases_deg']
  self.assertEqual((p['Sun'],p['Moon'],p['Rahu'],p['Moon.apsis']),(0,0,180,90))
  for row in self.x['forward_source_stages'].values():self.assertAlmostEqual(row['forward_closure_deg'],0,places=8)
 def test_reverse_replay_closure_and_source_qualifiers(self):
  p=self.x['reverse_inferred_diagnostic_only']
  for name in ('Sun','Moon'):self.assertAlmostEqual(p[name]['replay_residual_deg'],0,places=7)
  self.assertFalse(self.x['ss_constants_changed']);self.assertFalse(self.x['baseline_changed'])
  self.assertIn('UNRESOLVED',self.x['status'])
 def test_sensitivity_does_not_claim_independent_validation(self):
  cases={a['scenario']:a for a in self.x['diagnostic_scenarios_at_anchor_only']}
  self.assertEqual(cases['unmodified']['state_at_sample'],'no_umbra_in_fixed_source_geometry')
  self.assertEqual(cases['node_only']['state_at_sample'],'no_umbra_in_fixed_source_geometry')
  self.assertEqual(cases['all_three']['state_at_sample'],'total_in_fixed_source_geometry')
  for name in ('Sun','Moon','Rahu'):
   row=self.x['parameter_aliases_single_endpoint'][name]
   self.assertAlmostEqual(row['equivalent_rate_shift_deg_per_day']*self.x['elapsed_days'],self.x['reverse_inferred_diagnostic_only'][name]['diagnostic_initial_offset_deg'],places=9)
  self.assertAlmostEqual(self.saved['elapsed_days'],self.x['elapsed_days'],places=6)
if __name__=='__main__':unittest.main()
