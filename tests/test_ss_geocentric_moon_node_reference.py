import importlib.util
import json
import math
import tempfile
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('geocentric_reference',ROOT/'benchmarks/ss-geocentric-moon-node-reference.py')
audit=importlib.util.module_from_spec(spec);spec.loader.exec_module(audit)

class GeocentricMoonNodeTest(unittest.TestCase):
    def test_known_ascending_node_and_undefined_plane(self):
        n=audit.orbital_node([1,0,0],[0,1,1])
        self.assertAlmostEqual(n['ascending_deg'],0)
        self.assertAlmostEqual(n['inclination_deg'],45)
        with self.assertRaises(ValueError):audit.orbital_node([1,0,0],[0,1,0])

    def test_geocentric_relative_identity_and_provenance(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/'trace.jsonl';result=audit.run(path)
            events=[json.loads(line) for line in path.read_text().splitlines()]
        self.assertFalse(result['observer_location_used'])
        self.assertEqual(result['status'],'CONDITIONAL_SEPARATION_DISCREPANCIES_UNRESOLVED')
        self.assertEqual(len(result['events']),4)
        self.assertEqual(len([x for x in events if x['event']=='lunar.geocentric.separation']),4)
        for row in result['events']:
            self.assertLess(abs(row['relative_angle_identity_residual_deg']),1e-8)
            self.assertGreater(row['reference_osculating_inclination_deg'],5)
            self.assertLess(row['reference_osculating_inclination_deg'],6)
        sept=next(x for x in result['events'] if x['id']=='2025-09-07')
        self.assertLess(abs(sept['source_minus_reference_moon_relative_sun_deg']),.1)
        self.assertGreater(sept['source_minus_reference_node_relative_sun_deg'],4)

    def test_reference_relative_angles_ignore_common_longitude_rotation(self):
        point=[4.,3.,2.];velocity=[-1.,2.,.5];sun=[-2.,4.,.1]
        a=math.radians(57)
        def rotated(v):return [v[0]*math.cos(a)-v[1]*math.sin(a),v[0]*math.sin(a)+v[1]*math.cos(a),v[2]]
        orig_node=audit.orbital_node(point,velocity)['ascending_deg']
        new_node=audit.orbital_node(rotated(point),rotated(velocity))['ascending_deg']
        self.assertAlmostEqual(audit.wrap(orig_node-audit.lon(sun)),audit.wrap(new_node-audit.lon(rotated(sun))),places=10)
        self.assertAlmostEqual(audit.wrap(audit.lon(point)-audit.lon(sun)),audit.wrap(audit.lon(rotated(point))-audit.lon(rotated(sun))),places=10)

if __name__=='__main__':unittest.main()
