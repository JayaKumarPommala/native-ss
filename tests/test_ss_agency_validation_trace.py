"""Guard observation/model distinctions in the agency eclipse trace."""
import json,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
class AgencyValidationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.x=json.loads((ROOT/'research/ss-accuracy/SS_AGENCY_VALIDATION_TRACE.json').read_text())
    def test_observed_lunar_states_and_geometry(self):
        a,b=self.x['lunar_cases']
        self.assertFalse(a['source_total_at_image_under_ut_like_assumption']);self.assertTrue(a['swiss_total_at_image'])
        self.assertTrue(b['source_total_at_image_under_ut_like_assumption']);self.assertTrue(b['swiss_total_at_image'])
        self.assertTrue(all(x['minimum_minus_inner_threshold_arcmin']>0 for x in a['source_motion_modes']))
        self.assertGreater(a['corrected_lunar_latitude_scan']['margin_arcmin'],0)
        self.assertTrue(all(x['minimum_minus_inner_threshold_arcmin']<0 for x in b['source_motion_modes']))
    def test_relative_angle_identity(self):
        for case in self.x['lunar_cases']:
            p=case['phase_node_trace'];self.assertAlmostEqual(p['source_minus_swiss_relative_phase_deg']-p['source_minus_swiss_node_minus_sun_deg'],p['source_minus_swiss_moon_minus_mean_node_deg'],places=7)
    def test_isro_bound_is_not_solar_prediction(self):
        x=self.x['isro_2009_solar'];self.assertEqual(x['source_necessary_envelope_status'],'NOT_EXCLUDED_AT_CONJUNCTION_BOUND')
        self.assertIn('not a global intersection',x['qualification'])
        self.assertFalse(self.x['constants_changed']);self.assertFalse(self.x['baseline_changed'])
if __name__=='__main__':unittest.main()
