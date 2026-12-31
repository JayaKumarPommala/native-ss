import json,unittest
from pathlib import Path
P=Path(__file__).resolve().parents[1]
class ClockFrameChecks(unittest.TestCase):
 def setUp(self):self.d=json.loads((P/'research/ss-accuracy/SS_ECLIPSE_CLOCK_FRAME_DECOMPOSITION.json').read_text())
 def test_ordered_reference_transform_closes(self):
  for x in self.d['frame_decompositions']:
   d=x['ordered_declination_steps'];self.assertLess(abs(d['closure_arcmin']),.001)
   self.assertAlmostEqual(d['after_reference_obliquity_deg']-d['source_decl_deg'],(d['longitude_step_arcmin']+d['latitude_step_arcmin']+d['obliquity_step_arcmin'])/60,places=8)
   self.assertLess(x['reference_ut_tt_max_difference_arcsec'],1e-5)
 def test_modern_clock_hypotheses_not_fit(self):
  c=self.d['clock_hypotheses'];self.assertGreater(c['u2_minus_measured_flash_if_numeric_tt_minutes'],20)
  self.assertAlmostEqual((c['u2_minus_measured_flash_if_numeric_ut_minutes']-c['u2_minus_measured_flash_if_numeric_tt_minutes'])*60,c['swiss_model_2019_tt_minus_ut_seconds'],delta=.1)
  self.assertEqual(c['crater_entries_within_source_totality_by_clock_hypothesis'],{'raw_source_ut_like':20,'source_numeric_tt_to_ut':20})
 def test_observational_uncertainty_provenance(self):
  d=self.d['observations'];self.assertEqual(d['seville_2019']['reported_uncertainty_seconds'],.01)
  self.assertIn('flash time only',d['seville_2019']['qualification'])
  self.assertIn('not provided',d['ipswich_2019']['timing_uncertainty'])
 def test_published_shadow_range_is_not_a_confidence_interval(self):
  d=self.d['observed_shadow_2021'];self.assertEqual(d['method2_reported_range_km'],[8030,9651])
  self.assertIn('no confidence level',d['range_qualification'])
  self.assertEqual([x['sample'] for x in d['samples']],['swiss_u1','swiss_greatest','swiss_u4'])
  for x in d['samples']:
   self.assertLess(x['observer_method2_reported_range_arcmin_at_swiss_distance'][0],x['observer_method2_central_arcmin_at_swiss_distance'])
   self.assertLess(x['observer_method2_central_arcmin_at_swiss_distance'],x['observer_method2_reported_range_arcmin_at_swiss_distance'][1])
if __name__=='__main__':unittest.main()
