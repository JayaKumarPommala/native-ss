import importlib.util,json,unittest
from pathlib import Path
P=Path(__file__).resolve().parents[1]
class Identifiability(unittest.TestCase):
 def setUp(self):self.d=json.loads((P/'research/ss-accuracy/SS_NODE_PARAMETER_IDENTIFIABILITY.json').read_text())
 def test_uniform_rotation_and_node_phase_dependency(self):
  for e in self.d['events']:
   phase,node_sun=e['jacobian'];self.assertLess(abs(phase[0]),1e-7);self.assertLess(abs(node_sun[0]),1e-7)
   self.assertLess(abs(phase[3]),1e-7);self.assertAlmostEqual(node_sun[3],1,places=6)
 def test_observation_not_conflated_with_limb_contacts(self):
  s=self.d['observation_checks']['seville_2019'];self.assertFalse(s['source_totality_at_flash']);self.assertTrue(s['swiss_totality_at_flash']);self.assertIn('not a precisely observed contact',s['qualification'])
  t=self.d['observation_checks']['teske_2022'];self.assertEqual(t['observed_entries_count'],24);self.assertEqual(t['entries_during_source_totality'],20);self.assertEqual(t['entries_during_swiss_totality'],0);self.assertIn('not a precision guarantee',t['timing_uncertainty'])
 def test_sensitivity_step_diagnostic(self):
  checks=self.d['finite_difference_step_check'];self.assertEqual(len(checks),3)
  for c in checks:self.assertAlmostEqual(c['singular_values'][3],checks[1]['singular_values'][3],delta=1e-8)
 @unittest.skipUnless(importlib.util.find_spec('swisseph'),'optional Swiss Ephemeris not installed')
 def test_probe_rotation_does_not_modify_relative_angles(self):
  spec=importlib.util.spec_from_file_location('id_probe',P/'benchmarks/ss-node-parameter-identifiability.py')
  module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
  j=self.d['events'][0]['jd_ut_like'];before=module.source(j);after=module.source(j,frame=73)
  for a,b in zip(before,after):self.assertAlmostEqual(module.wrap(a-b),0,places=9)
  self.assertEqual(before,module.source(j))
if __name__=='__main__':unittest.main()
