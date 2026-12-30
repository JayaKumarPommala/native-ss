import importlib.util
import math
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('manda_shadow',ROOT/'benchmarks/ss-nasa-manda-shadow-trace-2026.py')
trace=importlib.util.module_from_spec(spec);spec.loader.exec_module(trace)

class MandaShadowTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.result=trace.run()

    def test_inverse_roundtrip_on_synthetic_chord(self):
        outer,inner,impact,speed=60.,28.,20.,.5
        to=2*math.sqrt(outer**2-impact**2)/speed
        ti=2*math.sqrt(inner**2-impact**2)/speed
        result=trace.infer_chord(outer,inner,to,ti)
        self.assertAlmostEqual(result['impact_parameter_arcmin'],impact)
        self.assertAlmostEqual(result['effective_speed_arcmin_per_minute'],speed)
        self.assertAlmostEqual(trace.inner_duration(result),ti)
        with self.assertRaises(ValueError):trace.infer_chord(2,3,100,50)
        with self.assertRaises(ValueError):trace.infer_chord(50,10,100,99)

    def test_decomposition_adds_to_duration_difference(self):
        d=self.result['symmetric_duration_decomposition']
        self.assertAlmostEqual(sum(d['symmetric_order_average_minutes'].values()),d['reference_minus_source_minutes'],places=10)
        self.assertGreater(d['symmetric_order_average_minutes']['inner_radius_arcmin'],7)

    def test_source_manda_quadrant_consistency(self):
        m=self.result['source_manda_consistency']
        self.assertEqual(len(m['phase_samples']),26)
        self.assertEqual(len(m['quadrant_samples']),24)
        self.assertLess(m['max_abs_difference_arcmin'],1e-8)

    def test_alternation_after_local_linear_trend(self):
        rows=self.result['phase_alternation']
        self.assertEqual(len(rows),6)
        self.assertTrue(all(row['new_minus_interpolated_full_residual_minutes']>40 for row in rows))
        base=[{'nasa_utc_minute':t+'Z','kind':k,'source_minus_nasa_minutes':v} for t,k,v in [
            ('2026-01-01T00:00:00','FULL_MOON',1),('2026-01-02T00:00:00','NEW_MOON',3),('2026-01-03T00:00:00','FULL_MOON',5)]]
        self.assertAlmostEqual(trace.phase_curvature(base)[0]['new_minus_interpolated_full_residual_minutes'],0)

if __name__=='__main__':unittest.main()
