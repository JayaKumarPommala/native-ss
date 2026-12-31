import json,unittest
from pathlib import Path
from ss_accuracy import r94_workflows as r,exact
P=Path(__file__).resolve().parents[1]
class SevilleTrace(unittest.TestCase):
 def setUp(self):self.data=json.loads((P/'research/ss-accuracy/SS_OBSERVED_SEVILLE_NODE_TRACE.json').read_text())
 def test_flash_uncertainty_is_not_a_contact_uncertainty(self):
  o=self.data['observation'];self.assertEqual(o['reported_flash_time_uncertainty_seconds'],.01)
  self.assertIn('not to a measured umbral contact',o['qualification'])
  x=self.data['event_state_check'];self.assertFalse(x['source_global_total_interval_contains_flash']);self.assertTrue(x['swiss_global_total_interval_contains_flash'])
 def test_epoch_and_contact_decomposition(self):
  e=self.data['epoch'];self.assertEqual(e['state_deg']['Rahu'],180);self.assertEqual(e['lunar_node_revolutions_per_mahayuga'],-232238)
  self.assertAlmostEqual(e['lunar_node_mean_motion_deg_per_day'],float(r.RATES['Rahu']))
  for c in self.data['contact_comparison']:
   self.assertAlmostEqual(c['source_minus_swiss_minutes']-self.data['source_minus_swiss_opposition_minutes'],c['source_minus_swiss_relative_opposition_minutes'],places=5)
 def test_angle_identity(self):
  for key in ('at_observed_flash','swiss_opposition','source_opposition'):
   a=self.data[key];self.assertAlmostEqual((a['phase_residual_deg']-a['node_sun_residual_deg']-a['moon_node_residual_deg']+180)%360-180,0,places=8)
if __name__=='__main__':unittest.main()
