"""Regression gates for the separate SS I–II reference implementation."""
from fractions import Fraction as F
from pathlib import Path
import sys
import unittest
import mpmath as mp

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'research'/'ss-accuracy'))
import independent_ss_reference as ref
from ss_accuracy import exact, planet_rules


class IndependentReferenceTest(unittest.TestCase):
    def test_full_circular_jya_and_inverse(self):
        for w in ref.JYA:
            # Deliberately exercise all quadrants and half-cells.
            for i in range(-192, 193):
                a=F(i*15,8)
                j=ref.jy(ref.m(a),w)
                self.assertLess(abs(j-ref.m(exact.sine_sample(a,w)['jya'])),mp.mpf('1e-60'))
            for i,j in enumerate(ref.JYA[w]):
                self.assertEqual(ref.inv(mp.mpf(j),w),mp.mpf(i)*ref.STEP)
                self.assertEqual(ref.inv(mp.mpf(-j),w),-mp.mpf(i)*ref.STEP)

    def test_epoch_and_planets(self):
        self.assertEqual(ref.KALI_CREATION_DAYS,714402296627)
        for w in ref.JYA:
            for day in (0, F(1,24), 1811981, F(1872268*8+1,8), F(1873000)):
                for b in ref.BODIES:
                    a=ref.state(day,b,w)
                    e=planet_rules.planet_trace(day,'KALI_CIVIL_AHARGANA',b,w,motion_radius='TRIJYA')
                    self.assertLess(abs(ref.diff(a[0],ref.m(e['true_longitude_deg']))),mp.mpf('1e-40'))
                    self.assertLess(abs(a[1]-ref.m(e['latitude_arcmin'])),mp.mpf('1e-40'))

    def test_motion_convergence_and_extra_table_reversal(self):
        for w in ref.JYA:
            for b in ref.BODIES:
                d=F(1872100*24+1,24)
                self.assertLess(abs(ref.velocity(d,b,w)-ref.velocity(d,b,w,F(1,20000))),mp.mpf('0.00001'))
        # The V4 table introduces a real sign reversal in its own calculated
        # longitude; this is not proof of a physical Mars station.
        d=F(1872268)
        self.assertGreater(ref.velocity(d,'MARS','V4_DECLARED'),0)
        self.assertLess(ref.velocity(d+F(1,4),'MARS','V4_DECLARED'),0)
        self.assertGreater(ref.velocity(d+F(5,4),'MARS','V4_DECLARED'),0)


if __name__=='__main__':
    unittest.main()
