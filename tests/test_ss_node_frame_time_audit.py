import importlib.util
import json
import math
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('node_frame_time', ROOT/'benchmarks/ss-node-frame-time-audit.py')
audit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(audit)

class NodeFrameTimeTest(unittest.TestCase):
    def test_reference_rotation_preserves_vector_and_has_inverse(self):
        vector = [23.0, -8.0, 4.0]
        rotated = audit.rotate(vector, 0.37)
        self.assertTrue(math.isclose(sum(x*x for x in vector), sum(x*x for x in rotated), rel_tol=1e-14))
        for a, b in zip(vector, audit.rotate(rotated, -0.37)):
            self.assertAlmostEqual(a, b, places=12)
        self.assertEqual(audit.rotate(vector, 0), vector)

    def test_all_four_events_time_scales_and_source_invariance(self):
        with tempfile.TemporaryDirectory() as directory:
            log = Path(directory)/'trace.jsonl'
            result = audit.run(log)
            saved = json.loads((ROOT/'research/ss-accuracy/SS_NODE_FRAME_TIME_AUDIT.json').read_text())
            self.assertEqual(result, saved)
            self.assertFalse(result['source_constants_changed'])
            self.assertFalse(result['observer_location_used'])
            self.assertEqual([x['id'] for x in result['events']], list(audit.EVENTS))
            for item in result['events']:
                sensitivity = item['source_sensitivity_at_greatest_to_plus_minus_nasa_delta_t']
                self.assertLess(sensitivity['max_abs_mean_pata_change_arcsec'], 0.2)
                self.assertLess(sensitivity['max_abs_moon_minus_pata_change_arcmin'], 0.8)
                projections = item['assumed_reference_plane_projections']
                self.assertEqual(projections['JYA_TABLE_INVERSE']['source_moon_latitude_arcmin'], projections['SINE_NORMALIZED']['source_moon_latitude_arcmin'])
            self.assertGreater(result['events'][0]['source_minus_nasa_opposition_minutes'], 39)
            self.assertLess(result['events'][1]['source_minus_nasa_opposition_minutes'], -69)
            self.assertLess(abs(result['events'][2]['source_minus_nasa_opposition_minutes']), 3)
            last = result['events'][3]['assumed_reference_plane_projections']['JYA_TABLE_INVERSE']
            self.assertGreater(last['difference_from_j2000_node_residual_deg'], 3)
            self.assertGreater(abs(last['reference_sun_latitude_arcmin']), 10)
            self.assertGreater(len([json.loads(x) for x in log.read_text().splitlines()]), 4)
