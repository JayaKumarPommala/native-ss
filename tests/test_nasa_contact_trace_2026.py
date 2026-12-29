import importlib.util
import unittest
from pathlib import Path

spec=importlib.util.spec_from_file_location('contact_trace',Path(__file__).resolve().parents[1]/'benchmarks/ss-nasa-contact-trace-2026.py')
trace=importlib.util.module_from_spec(spec);spec.loader.exec_module(trace)

class ContactTraceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.result=trace.run()

    def test_phase_decomposition_is_circularly_consistent(self):
        p=self.result['phase_trace']
        self.assertAlmostEqual((p['source_mean_relative_change_modulo_360_deg']+p['source_manda_relative_change_deg']-p['source_total_relative_change_modulo_360_deg']+180)%360-180,0,places=8)
        self.assertAlmostEqual(p['change_residual_arcmin'],p['august']['source_minus_nasa_arcmin']-p['march']['source_minus_nasa_arcmin'],places=8)

    def test_same_event_timing_decomposition(self):
        p=self.result['august_opposition_comparison']
        for c in p['contacts']:
            self.assertAlmostEqual(c['raw_ss_minus_nasa_minutes'],p['source_minus_nasa_minutes']+c['after_opposition_relative_comparison_minutes'])
        self.assertEqual([round(c['after_opposition_relative_comparison_minutes']*60) for c in p['contacts']],[47,91])

    def test_source_disk_implementation_matches_source_rule(self):
        m=self.result['march_totality']
        self.assertAlmostEqual(2*m['source_moon_radius_arcmin'],m['source_rule_recheck_moon_diameter_arcmin'])
        self.assertAlmostEqual(2*m['source_shadow_radius_arcmin'],m['source_rule_recheck_shadow_diameter_arcmin'])
        self.assertLess(abs(m['source_outer_threshold_arcmin']-m['nasa_outer_threshold_arcmin']),.04)
        self.assertGreater(m['nasa_inner_threshold_arcmin']-m['source_inner_threshold_arcmin'],1)

    def test_contact_threshold_and_units(self):
        self.assertIsNone(trace.chord_duration(3,2,600))
        self.assertAlmostEqual(trace.chord_duration(0,10,600),48)
        self.assertEqual(trace.chord_duration(2,2,600),0)
        with self.assertRaises(ValueError):trace.chord_duration(0,10,0)

if __name__=='__main__':unittest.main()
