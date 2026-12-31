"""Keep observed states and mixed diagnostic conclusions clearly separate."""
import json,math,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
class PhaseLatitudeDiagnosticTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.data=json.loads((ROOT/'research/ss-accuracy/SS_2018_PHASE_LATITUDE_DIAGNOSTIC.json').read_text())
    def test_2018_observation_geometry(self):
        case=self.data['cases'][0];self.assertEqual(case['date'],'2018-07-27')
        for sample in case['observed_samples']:
            self.assertAlmostEqual(math.hypot(sample['source_phase_deg']*60,sample['source_latitude_arcmin']),sample['source_separation_arcmin'],places=7)
            self.assertFalse(sample['source_umbra_overlap_under_clock_and_plane_assumptions'])
        self.assertEqual([s['nominal_utc'] for s in case['observed_samples']],['2018-07-27T20:22:00','2018-07-27T21:03:00'])
    def test_counterfactuals_are_all_present_and_unfitted(self):
        for case in self.data['cases']:
            rows=case['counterfactual_minima'];self.assertEqual({(r['phase_component'],r['latitude_component']) for r in rows},{('source','source'),('source','swiss'),('swiss','source'),('swiss','swiss')})
            for row in rows:
                self.assertTrue(row['source_fixed_diameters']);self.assertIn('not an SS prediction',row['qualification'])
                self.assertAlmostEqual(row['min_arcmin']-row['fixed_source_inner_threshold_arcmin'],row['margin_arcmin'],places=7)
        self.assertFalse(self.data['constants_changed']);self.assertFalse(self.data['baseline_changed'])
if __name__=='__main__':unittest.main()
