import importlib.util
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('shadow_convention',ROOT/'benchmarks/ss-nasa-shadow-convention-2026.py')
trace=importlib.util.module_from_spec(spec);spec.loader.exec_module(trace)

class ShadowConventionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.result=trace.run()

    def test_nasa_reference_arithmetic(self):
        ref=trace.nasa_reference_shadow(57+18.7/60,16+8/60,8.9/60)
        self.assertAlmostEqual(ref['net_effective_enlargement_arcmin'],(57+18.7/60)/100,places=12)
        self.assertLess(abs(ref['danjon_effective_arcmin']-.6983*60),.003)
        with self.assertRaises(ValueError):trace.nasa_reference_shadow(0,16,1)

    def test_threshold_decomposition_and_roundtrip(self):
        s=self.result['march_shadow_threshold']
        self.assertAlmostEqual(sum(s['arithmetic_components_arcmin'].values()),s['nasa_minus_ss_inner_threshold_arcmin'],places=10)
        self.assertGreater(s['arithmetic_components_arcmin']['nasa_convention_net_vs_unit_parallax_arcmin'],.57)
        self.assertGreater(s['arithmetic_components_arcmin']['ss_moon_minus_nasa_moon_radius_arcmin'],.51)
        chords=s['fixed_chord_sensitivity_minutes']
        self.assertLess(chords['all_ss'],chords['nasa_moon_ss_shadow'])
        self.assertGreater(chords['nasa_moon_nasa_published_shadow'],chords['nasa_moon_approx_unenlarged_nasa_shadow'])

    def test_numerical_control_preserves_phase_pattern(self):
        rows=self.result['phase_numerical_control']
        self.assertEqual(len(rows),13)
        self.assertLess(max(abs(x['jya_minus_continuous_minutes']) for x in rows),1)
        june=next(x for x in rows if x['nasa_predicted_utc_minute'].startswith('2026-06-15'))
        self.assertGreater(june['continuous_minus_nasa_minutes'],60)
        self.assertGreater(june['jya_minus_nasa_minutes'],60)

if __name__=='__main__':unittest.main()
