"""Check the 2025 search and a genuine off-midpoint NO_SEED counterexample."""
import json,unittest
from pathlib import Path
from ss_recovered import lunar_window,ss_source_eclipse_rules as iv
ROOT=Path(__file__).resolve().parents[1]

class InnerContactWindowTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data=json.loads((ROOT/'research/ss-accuracy/SS_2025_INNER_CONTACT_WINDOW.json').read_text())

    def test_seed_failure_is_not_global_exclusion(self):
        beta=lambda h:31-15*h
        source=iv.refine_durations(30,90,60,beta)
        self.assertEqual(source['internal_first']['status'],'NO_SEED')
        bounded=lunar_window.search(30,90,60,beta,half_window_ghatika=5,sample_step_ghatika=1/24)
        self.assertEqual(len(bounded['inner_totality_offsets_ghatika']),2)
        self.assertTrue(all(h>0 for h in bounded['inner_totality_offsets_ghatika']))

    def test_recorded_2025_search(self):
        src=self.data['source_event']
        self.assertLess(src['inner_radicand_arcmin_squared'],0)
        self.assertEqual(src['internal_first_original_status'],'NO_SEED')
        for scan in self.data['bounded_linear_latitude_scans']:
            window=scan['result']['window']
            self.assertGreater(scan['minimum_minus_inner_threshold_arcmin'],13)
            self.assertEqual(window['inner_totality_offsets_ghatika'],[])
            self.assertEqual(len(window['outer_contact_offsets_ghatika']),2)
        dynamic=self.data['bounded_corrected_latitude_scan']
        self.assertGreater(dynamic['minimum_minus_inner_threshold_arcmin'],13)
        self.assertEqual(dynamic['inner_totality_offsets_ghatika'],[])
        self.assertFalse(self.data['source_constants_changed'])
        self.assertFalse(self.data['baseline_changed'])

if __name__=='__main__':unittest.main()
