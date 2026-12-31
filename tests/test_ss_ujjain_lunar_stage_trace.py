import json,unittest
from pathlib import Path
from ss_recovered import ss_source_eclipse_rules as iv
P=Path(__file__).resolve().parents[1]
class LunarStageTrace(unittest.TestCase):
 def test_contact_residual_decomposes_without_shift(self):
  d=json.loads((P/'research/ss-accuracy/SS_UJJAIN_LUNAR_STAGE_TRACE.json').read_text())
  self.assertEqual(len(d['cases']),2)
  for case in d['cases']:
   self.assertEqual([x['contact'] for x in case['source_moon_limb_contact_residuals']],['U1','U2','U3','U4'])
   for row in case['source_moon_limb_contact_residuals']:
    self.assertAlmostEqual(row['source_minus_swiss_contact_minutes']-case['source_minus_swiss_opposition_minutes'],row['source_minus_swiss_relative_to_opposition_minutes'],places=5)
 def test_angle_identity_and_jya_amplitude_unchanged(self):
  d=json.loads((P/'research/ss-accuracy/SS_UJJAIN_LUNAR_STAGE_TRACE.json').read_text())
  for case in d['cases']:
   for key in ('state_at_swiss_opposition','state_at_source_opposition'):
    x=case[key];self.assertAlmostEqual((x['phase_residual_deg']-x['node_sun_residual_deg']-x['moon_node_residual_deg']+180)%360-180,0,places=8)
    beta=iv.lunar_latitude_arcmin(x['swiss_moon_minus_mean_node_deg'],0,witness='UNVE_R94_DECLARED')
    self.assertAlmostEqual(beta,x['ss_rule_with_swiss_mean_argument_arcmin'],places=8)
if __name__=='__main__':unittest.main()
