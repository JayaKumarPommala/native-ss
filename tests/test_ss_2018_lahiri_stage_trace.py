"""Validate eclipse-stage identities without asserting observational agreement."""
import importlib.util
import json
import math
import tempfile
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('lahiri_stage',ROOT/'benchmarks/ss-2018-lahiri-stage-trace.py')
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
class LahiriStageTraceTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with tempfile.TemporaryDirectory() as t: cls.fresh=m.run(str(Path(t)/'events.jsonl'))
        cls.saved=json.loads((ROOT/'research/ss-accuracy/SS_2018_LAHIRI_STAGE_TRACE.json').read_text())
    def test_phase_and_node_identity(self):
        for a in self.fresh['samples']:
            s=a['source']; w=a['swiss_lahiri']; diff=a['source_minus_swiss']
            self.assertAlmostEqual(m.wrap(s['moon_deg']-s['sun_deg']-180),s['phase_deg'],places=9)
            self.assertAlmostEqual(m.wrap(diff['phase_deg']-diff['node_minus_sun_deg']),diff['moon_node_mean_deg'],places=9)
            self.assertAlmostEqual(s['planar_separation_arcmin'],math.hypot(60*s['phase_deg'],s['latitude_arcmin']),places=9)
            self.assertAlmostEqual(diff['latitude_arcmin'],s['latitude_arcmin']-w['latitude_arcmin'],places=9)
    def test_root_and_thresholds(self):
        ss,swiss,_=self.fresh['samples']
        self.assertLess(abs(ss['source']['phase_deg']),1e-7)
        self.assertLess(abs(swiss['swiss_lahiri']['phase_deg']),1e-7)
        x=self.fresh
        self.assertAlmostEqual(x['source_totality_threshold_arcmin'],(x['source_shadow_diameter_arcmin']-x['source_moon_diameter_arcmin'])/2,places=9)
        self.assertAlmostEqual(x['source_overlap_threshold_arcmin'],(x['source_shadow_diameter_arcmin']+x['source_moon_diameter_arcmin'])/2,places=9)
        self.assertGreater(x['source_window_minimum']['separation_arcmin'],x['source_totality_threshold_arcmin'])
    def test_saved_output_and_baseline_qualifiers(self):
        self.assertAlmostEqual(self.saved['source_opposition_minus_swiss_minutes'],self.fresh['source_opposition_minus_swiss_minutes'],places=5)
        self.assertFalse(self.fresh['ss_constants_changed']);self.assertFalse(self.fresh['baseline_changed'])
        self.assertIn('UNRESOLVED',self.fresh['status'])
if __name__=='__main__':unittest.main()
