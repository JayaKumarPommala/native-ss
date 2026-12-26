"""Independent SS I–II epoch and true-position regressions."""
from fractions import Fraction as Q
import unittest
import numpy as np

from native_model import mean_exact, REV, D, MEAN0, wrap
from ss_accuracy.native_epoch_audit import audit


class NativeEpochAuditTests(unittest.TestCase):
    def test_gretil_source_audit(self):
        r = audit('GRETIL_NUMBER_WORDS', [Q('-30231.125'), Q('1860000.875')])
        self.assertEqual(r['passed'], r['checks'], [x for x in r['assertions'] if not x['passed']])
        self.assertGreater(r['checks'], 500)
        self.assertLess(r['worked_1860']['mean_error_max_arcsec'], 2)
        self.assertLess(r['worked_1860']['true_error_max_arcmin'], 3)
        self.assertEqual(len(r['worked_1860']['printed_stage_comparison']), 20)

    def test_ranganatha_source_audit(self):
        r = audit('RANGANATHA_RECURRENCE')
        self.assertEqual(r['passed'], r['checks'], [x for x in r['assertions'] if not x['passed']])
        self.assertLess(r['worked_1860']['true_error_max_arcmin'], 3)
        self.assertEqual(r['epoch']['calendar_axis_difference_seconds'], -3.2)

    def test_native_anchors_and_signed_fractional_days(self):
        self.assertEqual(mean_exact(0, 'MoonA'), 90.0)
        self.assertEqual(mean_exact(0, 'Rahu'), 180.0)
        for b, rev in REV.items():
            origin = Q(90 if b == 'MoonA' else 180 if b == 'Rahu' else 0)
            for t in (Q(1,4), Q(-1,2), Q('1811945.42453'), Q(-1234567,10), Q(1234567)):
                self.assertAlmostEqual(float(wrap(mean_exact(t,b)-float((origin+t*Q(360*rev,D))%360))),
                                       0, places=10)
            self.assertEqual(mean_exact(0,b), MEAN0[b])

    def test_float_and_numpy_inputs_preserve_fraction(self):
        for t in (0.25, -0.5, 1234567.875, 1.1):
            self.assertEqual(mean_exact(t,'Moon'), mean_exact(Q.from_float(t),'Moon'))
            self.assertEqual(mean_exact(np.float64(t),'Moon'), mean_exact(Q.from_float(t),'Moon'))
        self.assertEqual(mean_exact(np.int64(10),'Sun'), mean_exact(10,'Sun'))


if __name__ == '__main__':
    unittest.main()
