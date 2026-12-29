import unittest

from ss_accuracy import api, eclipse_intersections as x, r94_workflows
from ss_recovered.ss_source_eclipse_rules import lunar_latitude_arcmin


class EclipseIntersectionsTest(unittest.TestCase):
    def test_lunar_overlap_boundaries(self):
        classify = x._lunar_classification
        self.assertEqual(classify(0, 30, 90), 'TOTAL_UMBRAL_OVERLAP_AT_OPPOSITION')
        self.assertEqual(classify(45, 30, 90), 'PARTIAL_OR_CONTAINED_OVERLAP_AT_OPPOSITION')
        self.assertEqual(classify(60, 30, 90), 'EXTERNAL_TANGENCY_AT_OPPOSITION')
        self.assertEqual(classify(61, 30, 90), 'NO_UMBRAL_OVERLAP_AT_OPPOSITION')
        self.assertEqual(classify(0, 30, -1), 'NO_POSITIVE_UMBRA')

    def test_two_2026_candidates_are_not_solar_global_certification(self):
        for lo, hi in [('2461117.5', '2461119.5'), ('2461293.5', '2461295.5')]:
            z = x.eclipse_intersections(lo, hi, r94_workflows.AXIS, kind='SOLAR')
            self.assertEqual(len(z['events']), 1)
            ev = z['events'][0]
            self.assertLess(abs(ev['phase_residual_deg']), 1e-6)
            minimum = ev['minimum_center_separation']
            self.assertEqual(minimum['status'], 'SAMPLED_LOCAL_MINIMUM')
            self.assertLessEqual(minimum['separation_arcmin'], abs(ev['lunar_latitude_arcmin']) + 1e-6)
            self.assertGreater(ev['center_disk_clearance_arcmin'], 0)
            self.assertLess(ev['possible_earth_envelope_clearance_arcmin'], 0)
            self.assertEqual(ev['envelope_status'], 'NOT_EXCLUDED_AT_CONJUNCTION_BOUND')
            self.assertGreater(ev['node_distance_increase_to_bound_deg'], 0)
            at_bound = lunar_latitude_arcmin(ev['minimum_node_distance_for_bound_deg'], 0,
                                             witness='UNVE_R94_DECLARED')
            outer = (ev['solar_diameter_arcmin'] + ev['lunar_diameter_arcmin']) / 2
            self.assertAlmostEqual(at_bound, outer + ev['maximum_relative_parallax_arcmin'], places=9)
            self.assertFalse(ev['observer_location_used'])
            self.assertNotIn('actual_visibility', ev)

    def test_august_lunar_intersection_is_distinct_from_observation(self):
        z = x.eclipse_intersections('2461279.5', '2461281.5', r94_workflows.AXIS, kind='LUNAR')
        self.assertEqual(len(z['events']), 1)
        self.assertEqual(z['events'][0]['intersection_status'], 'TOTAL_UMBRAL_OVERLAP_AT_OPPOSITION')
        self.assertLess(abs(z['events'][0]['phase_residual_deg']), 1e-6)

    def test_json_dispatch_and_witness_validation(self):
        request = dict(mode='source_accuracy', profile=x.PROFILE, operation='eclipse_intersections',
                       arguments=dict(start='2461117.5', end='2461119.5', axis=r94_workflows.AXIS,
                                      witness='GRETIL_NUMBER_WORDS', kind='SOLAR'))
        result = api.run_accuracy_request(request)
        self.assertEqual(result['status'], 'SOURCE_ACCURACY_RESULT')
        self.assertEqual(result['result']['events'][0]['witness'], 'GRETIL_NUMBER_WORDS')
        with self.assertRaises(ValueError):
            x.eclipse_intersections('2461117', '2461120', r94_workflows.AXIS, witness='UNKNOWN')


if __name__ == '__main__':
    unittest.main()
