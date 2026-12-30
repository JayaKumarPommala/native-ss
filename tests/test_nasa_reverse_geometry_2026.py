import importlib.util
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('reverse_geometry',ROOT/'benchmarks/ss-nasa-reverse-geometry-2026.py')
trace=importlib.util.module_from_spec(spec);spec.loader.exec_module(trace)

class ReverseGeometryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.result=trace.run()

    def test_reverse_scale_identity_and_invalid_inputs(self):
        a=trace.reverse_scaling(15,50)
        self.assertAlmostEqual(a['q_implied_by_nasa_moon_radius'],a['q_implied_by_nasa_hp_proxy'])
        self.assertAlmostEqual(a['moon_radius_implied_by_nasa_hp_via_ss_ratio_arcmin'],15)
        with self.assertRaises(ValueError):trace.reverse_scaling(0,50)
        with self.assertRaises(ValueError):trace.reverse_scaling(float('nan'),50)

    def test_nasa_four_dates_are_diagnostics_not_fitted_source(self):
        rows=self.result['comparison_rows']
        self.assertEqual([row['kind'] for row in rows],['SOLAR','LUNAR','SOLAR','LUNAR'])
        for row in rows:
            q=row['reverse_scaling']
            self.assertGreater(q['q_implied_by_nasa_hp_proxy'],q['q_implied_by_nasa_moon_radius'])
            self.assertAlmostEqual(q['nasa_sine_radius_to_hp_ratio'],.27249,places=4)
        self.assertAlmostEqual(rows[1]['source_moon_radius_arcmin'],16.13563486275,places=7)

    def test_common_origin_and_relative_identity(self):
        for row in self.result['comparison_rows']:
            d=row['change_relative_to_march_common_frame_deg']
            self.assertAlmostEqual(trace.wrap(d['moon']-d['sun']),d['moon_minus_sun'],places=10)
        anchor=self.result['comparison_rows'][1]['change_relative_to_march_common_frame_deg']
        self.assertTrue(all(abs(value)<1e-10 for value in anchor.values()))

if __name__=='__main__':unittest.main()
