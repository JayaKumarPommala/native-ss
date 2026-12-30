import importlib.util
import unittest
from pathlib import Path
from ss_recovered.ss_geometry_disks import EARTH_D, MOON_D

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('lunar_radius',ROOT/'benchmarks/ss-nasa-lunar-radius-2026.py')
trace=importlib.util.module_from_spec(spec);spec.loader.exec_module(trace)

class LunarRadiusAuditTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.result=trace.run()

    def test_source_disk_ratio_and_algebraic_identity(self):
        for row in self.result['lunar_radius_comparison']:
            self.assertAlmostEqual(row['source_moon_earth_diameter_ratio'],MOON_D/EARTH_D)
            self.assertAlmostEqual(row['source_moon_radius_arcmin'],row['source_earth_radius_proxy_arcmin']*MOON_D/EARTH_D)
            self.assertAlmostEqual(sum(row['algebraic_radius_difference_terms_arcmin'].values()),row['source_minus_nasa_moon_radius_arcmin'])
            self.assertLess(row['nasa_angular_radius_to_parallax_ratio'],row['source_moon_earth_diameter_ratio'])

    def test_nasa_extremum_proxy_roots(self):
        core=trace.phase.contact.initial_core()
        rows=self.result['source_apsis_alignment_vs_nasa_predicted_distance_extrema']
        self.assertEqual(len(rows),13)
        for row in rows:
            t=trace.node.nasa.julian(row['source_mean_apsis_alignment_nominal_ut'].removesuffix('Z'))
            p=core.reduced(t);target=0 if row['kind']=='APOGEE' else 180
            self.assertLess(abs(trace.phase.wrap(p['Moon']-p['Moon.apsis']-target)),.0002)
            self.assertLess(abs(row['source_alignment_minus_nasa_hours']),7*24)

    def test_interval_rates_reconstruct_residual_changes(self):
        rows=self.result['source_vs_nasa_interval_mean_elongation_rates']
        self.assertEqual(len(rows),12)
        self.assertTrue(any(row['source_minus_nasa_deg_per_day']>0 for row in rows))
        self.assertTrue(any(row['source_minus_nasa_deg_per_day']<0 for row in rows))
        with self.assertRaises(ValueError):trace.apsis_row(trace.phase.contact.initial_core(),'2026-03-03T00:00:00','UNKNOWN')

if __name__=='__main__':unittest.main()
