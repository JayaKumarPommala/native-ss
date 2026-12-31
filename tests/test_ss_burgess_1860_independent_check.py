"""Check model-midnight ordering, reprint arithmetic, and historic event labels."""
import importlib.util,json,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('burgess_independent',ROOT/'benchmarks/ss-burgess-1860-independent-check.py')
mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
class BurgessIndependentTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.x=json.loads((ROOT/'research/ss-accuracy/SS_BURGESS_1860_INDEPENDENT_CHECK.json').read_text())
    def test_preceding_midnight_order_and_calendar_conflict(self):
        c=self.x['calendar'];self.assertEqual(c['strict_status'],'BLOCKED_CALENDAR_CONFLICT')
        a,b=c['candidate_midnights'];self.assertEqual(a['source_opposition_ut_like'],b['source_opposition_ut_like'])
        self.assertTrue(a['is_preceding_midnight_for_this_source_opposition']);self.assertFalse(b['is_preceding_midnight_for_this_source_opposition'])
        self.assertAlmostEqual(a['opposition_minus_midnight_hours']-b['opposition_minus_midnight_hours'],24,places=6)
    def test_visual_square_and_contact_status(self):
        x=self.x['inner_arithmetic'];self.assertEqual(x['printed_square_arcmin2'],724)
        self.assertAlmostEqual(x['correct_square_arcmin2'],(27+55/60)**2,places=7)
        self.assertEqual(self.x['swiss_reference']['classification'],'partial')
        self.assertEqual(self.x['conditional_1860_source']['reported_classification'],'total')
        self.assertFalse(self.x['baseline_changed']);self.assertFalse(self.x['constants_changed'])
    def test_noon_date_and_subsecond_rounding(self):
        events=self.x['observed_1860']['crater_events']
        self.assertEqual(events[2]['printed_astronomical_gmt_hms'],'15:14:14')
        self.assertEqual(events[2]['converted_mean_gmt_civil_label'],'1860-02-07T03:14:14')
        self.assertTrue(events[2]['inside_source_computed_totality_under_nominal_clock'])
        self.assertFalse(events[3]['inside_source_computed_totality_under_nominal_clock'])
        self.assertEqual(mod.iso(mod.jul(6,12+15+14/60+14/3600)),'1860-02-07T03:14:14')
if __name__=='__main__':unittest.main()
