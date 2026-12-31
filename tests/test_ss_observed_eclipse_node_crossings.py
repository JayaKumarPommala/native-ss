"""Checks for recorded, explicitly qualified crossing diagnostics."""
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

class CrossingReportTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads((ROOT / 'research/ss-accuracy/SS_OBSERVED_ECLIPSE_NODE_CROSSINGS.json').read_text())

    def test_crossings_are_branches_and_near_zero(self):
        self.assertEqual(len(self.data['cases']), 4)
        for case in self.data['cases']:
            a, b = case['source'], case['swiss']
            self.assertEqual(a['direction'], b['direction'])
            for root in (a, b):
                self.assertLess(abs(root['latitude_at_root_arcmin']), 1e-3)
                self.assertGreater(abs(root['slope_arcmin_day']), 1)
            self.assertAlmostEqual(case['source_minus_swiss_crossing_hours'], (a['jd']-b['jd'])*24, places=8)
            self.assertIn('does not measure', case['qualification'])

    def test_same_branch_pairs_and_caveats(self):
        self.assertEqual(len(self.data['same_branch_offset_changes']), 2)
        self.assertFalse(self.data['source_constants_changed'])
        self.assertTrue(any('not authenticated' in x for x in self.data['limitations']))

if __name__ == '__main__':
    unittest.main()
