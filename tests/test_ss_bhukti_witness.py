"""II.47–51 daily motion must use the same jyā witness as longitude."""
from fractions import Fraction
import unittest

import numpy as np

from native_model import Native
from ss_accuracy.birth_workflow import WitnessNative
from ss_accuracy.ss_only import planet_state


class BhuktiWitnessTests(unittest.TestCase):
    # Quarter-day samples on both sides of 67.5 and 82.5 degrees of
    # folded manda anomaly, where the two witnesses have different jyās.
    days = {
        'Sun': (1643990, 1643994, 1644006, 1644009),
        'Moon': (1643978, 1643947, 1643934, 1643948),
        'Mercury': (1643957, 1643960, 1643968, 1643971),
        'Venus': (1644014, 1644018, 1644031, 1644035),
        'Mars': (1644014, 1644019, 1644037, 1644043),
        'Jupiter': (1644738, 1644921, 1645004, 1645028),
        'Saturn': (1645455, 1645512, 1645869, 1646129),
    }

    def test_all_bodies_against_exact_source_rules(self):
        for witness in ('GRETIL_NUMBER_WORDS', 'RANGANATHA_RECURRENCE'):
            model = WitnessNative(witness, -1)
            for body, days in self.days.items():
                with self.subTest(body=body, witness=witness):
                    times = np.array(days) + .25
                    states = [planet_state(Fraction(int(d)*4+1, 4), body.upper(),
                                           witness, motion_radius='TRIJYA') for d in days]
                    expected = [float(s['traditional_motion_arcmin_day']/60) for s in states]
                    trace = model.native_bhukti(times, body, trace=True)
                    np.testing.assert_allclose(trace['traditional_bhukti'], expected,
                                               rtol=0, atol=1e-11)
                    self.assertAlmostEqual(model.native_bhukti(times[0], body),
                                           expected[0], places=11)

    def test_default_table_is_still_gretil(self):
        times = np.array(self.days['Sun']) + .25
        default = Native()
        gretil = WitnessNative('GRETIL_NUMBER_WORDS', 1)
        np.testing.assert_array_equal(default.native_bhukti(times, 'Sun'),
                                      gretil.native_bhukti(times, 'Sun'))
