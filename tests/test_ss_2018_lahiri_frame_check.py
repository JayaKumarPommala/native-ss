"""Guard frame-invariant geometry and the unmodified SS source results."""
import json
import unittest
from pathlib import Path

class LahiriFrameTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data=json.loads((Path(__file__).resolve().parents[1]/'research/ss-accuracy/SS_2018_LAHIRI_FRAME_CHECK.json').read_text())
    def test_relative_angles_and_latitude_are_frame_invariant(self):
        self.assertEqual(self.data['swiss_sidereal_mode'],'SE_SIDM_LAHIRI')
        for sample in self.data['frames']:
            a,b=sample['frames']['tropical'],sample['frames']['lahiri']
            for key in ('moon_sun_phase_deg','moon_minus_node_deg','moon_latitude_deg'):
                self.assertAlmostEqual(a[key],b[key],places=9)
    def test_source_and_counterfactual_minima_unchanged(self):
        for a,b in zip(self.data['tropical']['cases'],self.data['lahiri']['cases']):
            self.assertEqual(a['date'],b['date'])
            self.assertEqual(a['source_opposition_ut_like'],b['source_opposition_ut_like'])
            for t,s in zip(a['counterfactual_minima'],b['counterfactual_minima']):
                self.assertEqual((t['phase_component'],t['latitude_component']),(s['phase_component'],s['latitude_component']))
                self.assertAlmostEqual(t['margin_arcmin'],s['margin_arcmin'],places=6)
        self.assertFalse(self.data['lahiri']['constants_changed'])
        self.assertFalse(self.data['lahiri']['baseline_changed'])
if __name__=='__main__':unittest.main()
