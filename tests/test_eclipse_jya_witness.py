import math
import unittest
from fractions import Fraction
from types import SimpleNamespace

from ss_accuracy import exact, r94_workflows
from ss_recovered import classical_parallax, ss_source_eclipse_rules


class LunarLatitudeWitnessTest(unittest.TestCase):
    def test_table_value_matches_independent_exact_source_rule(self):
        for witness in exact.TABLES:
            for angle in (0, 3.75, 16.3177, 68.7, 90, 164.9455, 180, 251.2, 359.99):
                expected = float(exact.sine_sample(str(angle), witness)['jya'] * 270 / exact.RADIUS)
                got = ss_source_eclipse_rules.lunar_latitude_arcmin(angle, 0, witness=witness)
                self.assertAlmostEqual(got, expected, places=12)
                self.assertAlmostEqual(
                    ss_source_eclipse_rules.lunar_latitude_arcmin(angle + 720, 0, witness=witness),
                    got, places=10)

    def test_default_continuous_profile_is_preserved(self):
        beta = ss_source_eclipse_rules.lunar_latitude_arcmin(17.1, 0)
        self.assertAlmostEqual(beta, 270 * math.sin(math.radians(17.1)), places=12)
        self.assertNotEqual(beta, ss_source_eclipse_rules.lunar_latitude_arcmin(17.1, 0, witness='V4_DECLARED'))
        with self.assertRaises(ValueError):
            r94_workflows.Core('UNKNOWN_WITNESS')
        jya_core = SimpleNamespace(engine=SimpleNamespace(profile='SS_RECEIVED_JYA'))
        self.assertEqual(
            ss_source_eclipse_rules.lunar_latitude_for_core(jya_core, 17.1, 0),
            ss_source_eclipse_rules.lunar_latitude_arcmin(17.1, 0, witness='V4_DECLARED'))

    def test_parallax_uses_core_witness_and_preserves_sign(self):
        when = Fraction('2461118.5608283156')
        observer = r94_workflows.Observer(50, 90, 'SS_NOMINAL')
        for witness in exact.TABLES:
            core = r94_workflows.Core(witness)
            moon = core.corrected(when, 'Moon')['longitude_deg']
            node = core.corrected(when, 'Rahu')['longitude_deg']
            p = classical_parallax.parallax(core, when, observer)
            beta = ss_source_eclipse_rules.lunar_latitude_arcmin(moon, node, witness=witness)
            self.assertAlmostEqual(p['true_latitude_deg'] * 60, beta, places=11)
            self.assertAlmostEqual(p['apparent_latitude_deg'], p['true_latitude_deg'] + p['avanati_deg'], places=12)

    def test_complete_solar_pipeline_uses_selected_latitude(self):
        observer = {'latitude': 54, 'longitude': 125, 'model': 'SS_NOMINAL'}
        for witness in exact.TABLES:
            result = r94_workflows.eclipse_pipeline(
                '2461117.46', '2461119.66', r94_workflows.AXIS, observer,
                kind='solar', latitude_witness=witness)
            self.assertEqual(result['latitude_witness'], witness)
            event = result['source_result']['events'][0]
            stage = event['stages']['middle']
            core = r94_workflows.Core(witness)
            when = stage['jd']
            moon = core.corrected(when, 'Moon')['longitude_deg']
            node = core.corrected(when, 'Rahu')['longitude_deg']
            expected = ss_source_eclipse_rules.lunar_latitude_arcmin(moon, node, witness=witness)
            self.assertAlmostEqual(stage['true_lunar_latitude_arcmin'], expected, places=9)
            self.assertEqual(event['actual_visibility_status'], 'UNKNOWN')

    def test_lunar_eclipse_uses_same_selected_latitude(self):
        for witness in exact.TABLES:
            result = r94_workflows.eclipse_pipeline(
                '2461101', '2461105', r94_workflows.AXIS,
                kind='lunar', latitude_witness=witness)
            event = result['source_result']['events'][0]['source_event']
            core = r94_workflows.Core(witness)
            when = event['syzygy']
            moon = core.corrected(when, 'Moon')['longitude_deg']
            node = core.corrected(when, 'Rahu')['longitude_deg']
            expected = ss_source_eclipse_rules.lunar_latitude_arcmin(moon, node, witness=witness)
            self.assertAlmostEqual(event['middle_latitude_arcmin'], expected, places=9)


if __name__ == '__main__':
    unittest.main()
