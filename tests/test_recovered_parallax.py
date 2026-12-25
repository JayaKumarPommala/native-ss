import unittest,random,math
from fractions import Fraction as F
from ss_recovered import classical_parallax as cp
from ss_recovered import ss_source_parallax_rules as s

class TestSourceRulesR92(unittest.TestCase):
    def test_registry_and_zero_conditions(self):
        self.assertEqual(tuple(s.SOURCE_RULES),tuple(f'SS-P{i:02}' for i in range(1,14)))
        self.assertTrue(s.source_rule('SS-P01',360,0)['applicable'])
        self.assertEqual(s.source_rule('SS-P01',30,30)['expected_lambana_ghatika'],0.)
        self.assertFalse(s.zero_longitude(30,0)['applicable'])
        self.assertIsNone(s.zero_longitude(30,0)['expected_lambana_ghatika'])
        self.assertTrue(s.zero_latitude(-20,-20)['applicable'])
        self.assertFalse(s.zero_latitude(20,-20)['applicable'])
        self.assertEqual(s.zero_latitude(24,24)['expected_avanati_deg'],0.)
    def test_source_scalar_parity(self):
        rng=random.Random(92)
        for _ in range(250):
            sun=rng.uniform(0,360);lat=rng.uniform(-64,64);lst=rng.uniform(0,360)
            for variant in cp.VARIANTS:
                v=cp.scalar_parallax(sun,lat,lst,12.19,variant=variant)
                self.assertEqual(v['status'],'COMPUTED')
                p3=s.orient_sine(v['lagna_tropical_deg'],lat)
                p4=s.meridian_sine(lst,lat)
                p5=s.drkksepa(p4['meridian_sine_signed'],p3['orient_sine'],variant=variant,
                              zenith_ecliptic_sine=-v['drkksepa_signed'] if variant=='NONAGESIMAL_GEOMETRIC' else None)
                p6=s.drggati(p5['drkksepa_signed'])
                p7=s.lambana(sun,v['reference_tropical_deg'],p6['drggati'])
                self.assertAlmostEqual(p3['orient_sine'],v['orient_sine'])
                self.assertAlmostEqual(p4['meridian_sine_signed'],v['meridian_sine_signed'])
                self.assertAlmostEqual(p5['drkksepa_signed'],v['drkksepa_signed'])
                self.assertAlmostEqual(p6['drggati'],v['drggati'])
                self.assertAlmostEqual(p7['lambana_ghatika_signed'],v['lambana_ghatika_signed'])
                for rule in cp.LATITUDE_RULES:
                    q=cp.scalar_parallax(sun,lat,lst,12.19,variant=variant,latitude_rule=rule)
                    p9=s.avanati(p5['drkksepa_signed'],12.19,latitude_rule=rule)
                    self.assertAlmostEqual(p9['avanati_deg'],q['avanati_deg'])
                    self.assertAlmostEqual(s.apparent_lunar_latitude(.345,p9['avanati_deg'])['apparent_latitude_deg'],.345+q['avanati_deg'])
    def test_guards(self):
        self.assertEqual(s.orient_sine(0,90)['status'],'UNKNOWN')
        self.assertEqual(s.orient_sine(90,89)['status'],'UNKNOWN')
        self.assertEqual(s.drkksepa(.3,.5,variant='NONAGESIMAL_GEOMETRIC')['status'],'UNKNOWN')
        self.assertIsNone(s.lambana(20,10,0)['normalized_divisor'])
        with self.assertRaises(ValueError):s.drggati(2)
        with self.assertRaises(ValueError):s.avanati(.2,-1)
        with self.assertRaises(ValueError):s.meridian_sine(0,100)
        with self.assertRaises(ValueError):s.lambana(0,0,-.1)
        with self.assertRaises(ValueError):s.zero_latitude(90,100)
    def test_initial_classification(self):
        r=s.eclipse_with_apparent_latitude(.25,.3,.01,12)
        self.assertEqual(r['candidate'],'TOTAL_CANDIDATE')
        self.assertAlmostEqual(r['external_initial_half_days'],math.sqrt(.55**2-.01**2)/12)
        self.assertAlmostEqual(r['total_initial_half_days'],math.sqrt(.05**2-.01**2)/12)
        self.assertAlmostEqual(r['covered_diameter_deg'],.5)
        self.assertEqual(s.eclipse_with_apparent_latitude(.25,.3,.6,12)['candidate'],'NONE_AT_CONJUNCTION')
        self.assertEqual(s.eclipse_with_apparent_latitude(.25,.25,.5,12)['candidate'],'GRAZING_UNRESOLVED')
        ann=s.eclipse_with_apparent_latitude(.3,.25,0,12)
        self.assertEqual(ann['candidate'],'PARTIAL_CANDIDATE');self.assertTrue(ann['annular_geometry_not_source_classification'])
        self.assertIsNone(ann['total_initial_half_days'])
    def test_signed_hemisphere_rules(self):
        # East shifts negative; west shifts positive. V.15–16 same hemisphere:
        for side,mid,c,expect in ((-1,-.02,-.03,.01),(1,-.02,-.01,.01),
                                  (-1,.02,.01,.01),(1,.02,.03,.01),
                                  (-1,-.02,-.01,-.01),(1,.02,.01,-.01)):
            r=s.longitude_half_adjustment(side,.1,mid,c)
            self.assertEqual(r['status'],'COMPUTED')
            self.assertAlmostEqual(r['signed_correction_days'],expect)
            self.assertAlmostEqual(r['corrected_half_days'],.1+expect)
            self.assertEqual(r['rule'],'SS_V15_16_SIGNED_DIFFERENCE')
        # V.17 opposite hemispheres, usual east→west passage.
        for side,mid,c in ((-1,.02,-.03),(1,-.02,.03)):
            r=s.longitude_half_adjustment(side,.1,mid,c)
            self.assertAlmostEqual(r['signed_correction_days'],.05)
            self.assertEqual(r['rule'],'SS_V17_OPPOSITE_HEMISPHERES_SUM')
        self.assertEqual(s.longitude_half_adjustment(-1,.1,-.02,.03)['status'],'UNKNOWN')
        self.assertEqual(s.longitude_half_adjustment(1,.1,.02,-.03)['status'],'UNKNOWN')


# Original integrated-core tests require the complete R94 runtime; not substituted.
