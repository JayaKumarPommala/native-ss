import unittest
import math
from fractions import Fraction

from ss_accuracy import api, eclipse_intersections, observational_intersections as obs, r94_workflows
from ss_recovered import ss_source_eclipse_rules as iv


class ObservedIntersectionsTest(unittest.TestCase):
    def anchor_from_core(self, witness, moon_offset, node_offset, t):
        core = obs._AnchoredCore(eclipse_intersections.WITNESSES[witness], moon_offset, node_offset)
        sun = core.corrected(t, 'Sun')['longitude_deg']
        moon = core.corrected(t, 'Moon')['longitude_deg']
        node = core.corrected(t, 'Rahu')['longitude_deg']
        return dict(jd_nominal_ut=str(t), moon_minus_sun_deg=obs._wrap(moon - sun),
                    moon_latitude_arcmin=iv.lunar_latitude_for_core(core, moon, node),
                    latitude_direction='ASCENDING' if abs(obs._wrap(moon-node)) < 90 else 'DESCENDING',
                    source='Synthetic source-model control', input_kind='SYNTHETIC')

    def test_recovers_independent_synthetic_anchor_on_both_branches(self):
        for witness in eclipse_intersections.WITNESSES:
            for t in (Fraction('2461045.5'), Fraction('2461103.0')):
                anchor = self.anchor_from_core(witness, 1.2, -2.3, t)
                init = obs._initialize(anchor, witness)
                self.assertEqual(init['status'], 'INITIALIZED')
                self.assertAlmostEqual(init['moon_mean_phase_offset_deg'], 1.2, places=8)
                self.assertAlmostEqual(init['lunar_node_phase_offset_deg'], -2.3, places=8)
                initialized = obs._AnchoredCore(eclipse_intersections.WITNESSES[witness],
                                                init['moon_mean_phase_offset_deg'], init['lunar_node_phase_offset_deg'])
                moon = initialized.corrected(t, 'Moon')['longitude_deg']
                sun = initialized.corrected(t, 'Sun')['longitude_deg']
                node = initialized.corrected(t, 'Rahu')['longitude_deg']
                self.assertAlmostEqual(obs._wrap(moon-sun), anchor['moon_minus_sun_deg'], places=8)
                self.assertAlmostEqual(iv.lunar_latitude_for_core(initialized, moon, node),
                                       anchor['moon_latitude_arcmin'], places=8)

    def test_source_rates_and_default_remain_unchanged(self):
        t = Fraction('2461045.5')
        anchored = obs._AnchoredCore('V4_DECLARED', 1.2, -2.3)
        plain = r94_workflows.Core('V4_DECLARED')
        for body in ('Sun', 'Moon', 'Rahu'):
            self.assertEqual(anchored.kernel.laws[body].rate, plain.kernel.laws[body].rate)
        self.assertEqual(plain.reduced(t), r94_workflows.Core('V4_DECLARED').reduced(t))
        a = self.anchor_from_core('GRETIL_NUMBER_WORDS', 1.2, -2.3, t)
        r = obs.observed_eclipse_intersections('2461117', '2461120', r94_workflows.AXIS,
                                               anchor=a, witness='GRETIL_NUMBER_WORDS', kind='SOLAR')
        self.assertEqual(r['status'], 'COMPUTED')
        self.assertEqual(len(r['events']), 1)
        self.assertLess(abs(r['events'][0]['phase_residual_deg']), 1e-6)

    def test_outside_lunar_limit_is_rejected_not_clipped(self):
        a = dict(jd_nominal_ut='2461041.5', moon_minus_sun_deg=0,
                 moon_latitude_arcmin=303, latitude_direction='ASCENDING',
                 source='Synthetic test', input_kind='SYNTHETIC')
        r = obs.observed_eclipse_intersections('2461041.5', '2461043', r94_workflows.AXIS, anchor=a)
        self.assertEqual(r['status'], 'INCOMPATIBLE_OBSERVATION')
        self.assertEqual(r['events'], [])

    def test_api_and_missing_provenance(self):
        a = self.anchor_from_core('RANGANATHA_RECURRENCE', 1.2, -2.3, Fraction('2461045.5'))
        req = dict(mode='source_accuracy', profile=obs.PROFILE, operation='observed_eclipse_intersections',
                   arguments=dict(start='2461117', end='2461120', axis=r94_workflows.AXIS, anchor=a))
        self.assertEqual(api.run_accuracy_request(req)['result']['status'], 'COMPUTED')
        del a['source']
        with self.assertRaises(ValueError):
            obs._initialize(a, 'RANGANATHA_RECURRENCE')

    def test_reference_anchors_are_short_horizon_inputs_not_measurements(self):
        cases = [
            ('2461102.981678241', 179.9578926943566, -21.464574423536014,
             'DESCENDING', '2461116', '2461121'),
            ('2461280.675694444', 179.9491477328063, 27.743901189121292,
             'ASCENDING', '2461292', '2461297'),
        ]
        for jd, phase, beta, direction, lo, hi in cases:
            anchor = dict(jd_nominal_ut=jd, moon_minus_sun_deg=phase,
                          moon_latitude_arcmin=beta, latitude_direction=direction,
                          source='Swiss Ephemeris computed reference', input_kind='EPHEMERIS_REFERENCE')
            result = obs.observed_eclipse_intersections(lo, hi, r94_workflows.AXIS,
                                                        anchor=anchor, kind='SOLAR')
            self.assertEqual(result['anchor_window_relation'], 'BEFORE_OR_AT_WINDOW_START')
            event = result['events'][0]
            self.assertEqual(event['envelope_status'], 'EXCLUDED_AT_CONJUNCTION_BOUND')
            self.assertGreater(event['possible_earth_envelope_clearance_arcmin'], 10)
            self.assertEqual(result['initialization']['input_kind'], 'EPHEMERIS_REFERENCE')

    def test_january_reference_does_not_solve_long_horizon(self):
        anchor = dict(jd_nominal_ut='2461045.5', moon_minus_sun_deg=-158.46998144550827,
                      moon_latitude_arcmin=171.94339546415767, latitude_direction='DESCENDING',
                      source='Swiss Ephemeris computed reference', input_kind='EPHEMERIS_REFERENCE')
        for lo, hi in [('2461116', '2461121'), ('2461292', '2461297')]:
            result = obs.observed_eclipse_intersections(lo, hi, r94_workflows.AXIS,
                                                        anchor=anchor, kind='SOLAR')
            self.assertEqual(result['events'][0]['envelope_status'], 'NOT_EXCLUDED_AT_CONJUNCTION_BOUND')

    def test_lunar_eclipse_contact_inversion(self):
        midpoint = Fraction('2461102.5')
        beta, radius, speed = 25., 60., 720.
        half = math.sqrt(radius**2-beta**2)/speed
        first = midpoint-Fraction(str(half))
        for witness in eclipse_intersections.WITNESSES:
            out = obs.lunar_eclipse_anchor(str(first), str(midpoint), 179.9, 30, 90, speed,
                                           latitude_hemisphere='SOUTH', latitude_direction='ASCENDING',
                                           source='Synthetic contact control', input_kind='SYNTHETIC',
                                           witness=witness)
            self.assertEqual(out['status'], 'DERIVED')
            self.assertAlmostEqual(out['anchor']['moon_latitude_arcmin'], -beta, places=8)
            self.assertEqual(out['witness'], witness)
        invalid = obs.lunar_eclipse_anchor('2461102', '2461102.5', 180, 30, 90, speed,
                                           latitude_hemisphere='NORTH', latitude_direction='DESCENDING',
                                           source='Synthetic inconsistent contacts', input_kind='SYNTHETIC')
        self.assertEqual(invalid['status'], 'INCOMPATIBLE_CONTACTS')

    def test_contact_inverse_drives_later_solar_screen(self):
        derived = obs.lunar_eclipse_anchor(
            '2461102.909722222', '2461102.981678241', 179.9578926943566,
            32.297597529091306, 82.92747476727764, 737.6735286860026,
            latitude_hemisphere='SOUTH', latitude_direction='DESCENDING',
            source='NASA computed contact times, SS disk/rate, Swiss elongation',
            input_kind='EPHEMERIS_REFERENCE')
        self.assertEqual(derived['status'], 'DERIVED')
        self.assertAlmostEqual(derived['anchor']['moon_latitude_arcmin'], -22.39894, places=4)
        result = obs.observed_eclipse_intersections('2461116', '2461121', r94_workflows.AXIS,
                                                    anchor=derived['anchor'], kind='SOLAR')
        self.assertEqual(result['anchor_window_relation'], 'BEFORE_OR_AT_WINDOW_START')
        self.assertEqual(result['events'][0]['envelope_status'], 'EXCLUDED_AT_CONJUNCTION_BOUND')
        self.assertAlmostEqual(result['events'][0]['possible_earth_envelope_clearance_arcmin'], 16.0899, places=3)


if __name__ == '__main__':
    unittest.main()
