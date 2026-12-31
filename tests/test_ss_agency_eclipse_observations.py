"""Protect agency evidence labels and reported model comparison."""
import json,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
class AgencyEvidenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.data=json.loads((ROOT/'research/ss-accuracy/SS_AGENCY_ECLIPSE_OBSERVATIONS.json').read_text())
    def test_observed_images_and_model_status(self):
        a,b=self.data['cases'];self.assertEqual(a['observed_image_utc'],'2018-07-27T21:03:00')
        self.assertFalse(a['source_total_at_image_under_clock_assumption']);self.assertTrue(a['swiss_total_at_image'])
        self.assertEqual(b['observed_image_utc'],'2022-05-16T04:22:38')
        self.assertTrue(b['source_total_at_image_under_clock_assumption']);self.assertTrue(b['swiss_total_at_image'])
    def test_uncertainty_and_baseline_are_explicit(self):
        self.assertTrue(any('not contact timings' in x for x in self.data['limitations']))
        self.assertFalse(self.data['constants_changed']);self.assertFalse(self.data['baseline_changed'])
if __name__=='__main__':unittest.main()
