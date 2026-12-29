import math
import unittest
from fractions import Fraction
from scipy.optimize import brentq
from ss_accuracy import epoch_rules, exact, r94_workflows as r, source_rules


def wrap(x): return (x+180)%360-180


class PhaseMotionAuditTest(unittest.TestCase):
    def test_kali_means_and_manda_are_distinct(self):
        core=r.Core();p=core.reduced(r.EPOCH)
        self.assertEqual((p['Sun'],p['Moon'],p['Moon.apsis'],p['Rahu']),(0,0,90,180))
        source_elongation=wrap(core.corrected(r.EPOCH,'Moon')['longitude_deg']-core.corrected(r.EPOCH,'Sun')['longitude_deg'])
        self.assertAlmostEqual(source_elongation,2.924169940987497,places=9)
        self.assertEqual(r.RATES['Moon']-r.RATES['Sun'],Fraction(360*(exact.REV['MOON']-exact.REV['SUN']),exact.CIVIL))
        self.assertEqual(epoch_rules.phase_from_creation('MOON_NODE',epoch_rules.KALI_DAYS),180)

    def test_node_does_not_enter_luminary_manda(self):
        from ss_accuracy.observational_intersections import _AnchoredCore
        t=Fraction('2461102.97')
        for witness in (None,'UNVE_R94_DECLARED'):
            a=_AnchoredCore('UNVE_R94_DECLARED',0,0,manda_witness=witness)
            b=_AnchoredCore('UNVE_R94_DECLARED',0,120,manda_witness=witness)
            for body in ('Sun','Moon'):
                self.assertEqual(a.corrected(t,body),b.corrected(t,body))
            self.assertNotEqual(a.corrected(t,'Rahu'),b.corrected(t,'Rahu'))

    def test_bhujantara_equal_speeds_do_not_change_relative_phase(self):
        for eq in (-120,0,120):
            a=source_rules.bhujantara(20,720,eq)
            b=source_rules.bhujantara(100,720,eq)
            self.assertEqual((b['longitude_deg']-a['longitude_deg'])%360,80)
        extra=source_rules.bhujantara(0,720,120)['signed_correction_arcmin']
        self.assertEqual(extra,4)

    def test_source_daily_motion_matches_manda_difference(self):
        core=r.Core();t=Fraction('2461206.66');h=Fraction(1,500)
        sun=core.speed(t,'Sun');moon=core.speed(t,'Moon')
        observed=moon-sun-float(r.RATES['Moon']-r.RATES['Sun'])
        manda=lambda x:core.corrected(x,'Moon')['manda_deg']-core.corrected(x,'Sun')['manda_deg']
        independently_differenced=(manda(t+h)-manda(t-h))/(2*float(h))
        self.assertAlmostEqual(observed,independently_differenced,places=7)

    def test_reduced_epoch_matches_creation_path(self):
        # Exact equality prevents a hidden epoch or integer-rounding shift.
        for delta in (Fraction(0),Fraction(1872653271527,1000000),Fraction(187282933827,100000)):
            for body in ('SUN','MOON','MOON_APOGEE','MOON_NODE'):
                from_creation=epoch_rules.phase_from_creation(body,epoch_rules.KALI_DAYS+delta)
                at_kali=epoch_rules.phase_from_creation(body,epoch_rules.KALI_DAYS)
                from_kali=(at_kali+exact.mean_motion(body)['daily_motion_degrees']*delta)%360
                self.assertEqual(from_creation,from_kali)

if __name__=='__main__':unittest.main()
