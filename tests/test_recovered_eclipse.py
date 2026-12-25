"""SS IV source rule fixtures and independent planar checks."""
import math
import random
import unittest
from fractions import Fraction
from ss_recovered.ss_source_eclipse_rules import *
# Exact R94 ss_geometry.disks arithmetic, isolated from its unrelated
# integrated/Numba simulation dependency for this source-rule fixture.
def disks(vs,vm):
    if not all(math.isfinite(v) and v>0 for v in (vs,vm)):raise ValueError('positive true/mean daily motion ratios required')
    ds=6500*vs;dm=480*vm;shadow=1600*vm-(ds-1600)*480/6500
    return {'sun_deg':ds*4320000/57753336/900,'moon_deg':dm/900,
            'umbra_deg':shadow/900,'earth_corrected_yojana':1600*vm}

class SourceEclipse92(unittest.TestCase):
    def test_e01_e02_mean_diameters(self):
        self.assertEqual(SOURCE_RULES['SS-E01'](),6500)
        self.assertEqual(SOURCE_RULES['SS-E02'](),480)
        self.assertEqual(set(SOURCE_RULES),{f'SS-E{i:02}' for i in range(1,17)})
    def test_e03_corrected(self):
        self.assertEqual(corrected_diameter(6500,61,60),6500*61/60)
        self.assertEqual(corrected_diameter(480,13,13),480)
        self.assertEqual(lunar_angular_diameter(480),32)
        with self.assertRaises(ValueError):corrected_diameter(6500,60,0)
    def test_e04_projection_variants(self):
        x=solar_on_lunar_orbit(6500)
        y=solar_on_lunar_orbit(6500,sun_orbit_yojana=57753336,moon_orbit_yojana=4320000)
        self.assertEqual(x['diameter_yojana'],y['diameter_yojana'])
        self.assertEqual(x['diameter_arcmin'],y['diameter_arcmin'])
        self.assertAlmostEqual(x['diameter_arcmin'],6500*4320000/(57753336*15),delta=1e-12)
        self.assertNotEqual(x['variant'],y['variant'])
    def test_e05_burgess_appendix_shadow(self):
        # Burgess Appendix p.347 reprint: corrected Sun 6709.81, suci 1734.3;
        # OCR'd example gives conflicting 5109.81 (difference) and 5102.81
        # (proportion). Preserve formula and test both numeric readings.
        t=shadow_diameter(6709.81,1734.3/1600,1)
        self.assertAlmostEqual(t['suci_yojana'],1734.3,delta=1e-10)
        self.assertAlmostEqual(t['diameter_yojana'],1356.9601846153846,delta=1e-10)
        self.assertAlmostEqual(t['diameter_arcmin'],90.4640123076923,delta=1e-10)
        alt=shadow_diameter(6702.81,1734.3/1600,1)
        self.assertAlmostEqual(alt['diameter_yojana'],1357.5,delta=.05)
        self.assertAlmostEqual(alt['diameter_arcmin'],90.5,delta=.005)
        self.assertEqual(shadow_diameter(100000,1,1)['status'],'NO_POSITIVE_UMBRA')
    def test_e03_e04_e05_r91_geometry_parity(self):
        rng=random.Random(9201)
        for i in range(300):
            vs=rng.uniform(.95,1.05);vm=rng.uniform(.8,1.2)
            ds=corrected_diameter(6500,vs,1);dm=corrected_diameter(480,vm,1)
            x=disks(vs,vm)
            y=shadow_diameter(ds,vm,1)
            self.assertAlmostEqual(x['sun_deg']*60,solar_on_lunar_orbit(ds)['diameter_arcmin'],delta=1e-12)
            self.assertAlmostEqual(x['moon_deg']*60,lunar_angular_diameter(dm),delta=1e-12)
            self.assertAlmostEqual(x['umbra_deg']*60,y['diameter_arcmin'],delta=1e-12)
    def test_e06_e07_phase_nodal_and_propagation(self):
        self.assertEqual(shadow_longitude(270),90)
        self.assertEqual(nodal_phase(0,180,0,'lunar')['possible'],True)
        self.assertEqual(nodal_phase(0,180,180,'lunar')['possible'],True)
        self.assertEqual(nodal_phase(0,180,9,'lunar')['status'],'UNKNOWN')
        self.assertFalse(nodal_phase(0,90,0,'lunar')['possible'])
        self.assertTrue(nodal_phase(359.9,359.9,2,'solar',node_limit_deg=3)['possible'])
        self.assertFalse(nodal_phase(359.9,359.9,2,'solar',node_limit_deg=2)['possible'])
        self.assertEqual(syzygy_positions(10,20,30,-30,1,13,.06),{'sun_deg':9.5,'moon_deg':13.5,'node_deg':30.03})
        self.assertEqual(syzygy_positions(10,20,30,30,1,13,.06),{'sun_deg':10.5,'moon_deg':26.5,'node_deg':29.97})
        self.assertTrue(nodal_phase(20,14,20.53,'solar',elapsed_ghatika=30,daily_motions_deg_day=(1,13,.06))['possible'])
        self.assertEqual(nodal_phase(20,14,20,'solar',elapsed_ghatika=30)['status'],'UNKNOWN')
    def test_e08_cause(self):
        self.assertEqual(eclipse_cause('lunar')['occulter'],'Earth umbra')
        self.assertEqual(eclipse_cause('solar')['occulter'],'Moon')
    def test_e09_magnitude_and_tangencies(self):
        self.assertEqual(magnitude(30,90,61)['classification'],'none')
        self.assertEqual(magnitude(30,90,-60)['classification'],'tangent')
        self.assertEqual(magnitude(30,90,50)['classification'],'partial')
        self.assertEqual(magnitude(30,90,-30)['boundary'],'INTERNAL')
        self.assertEqual(magnitude(30,90,30)['classification'],'total')
        x=magnitude(30,90,0);self.assertEqual(x['source_obscuration_arcmin'],60)
        self.assertEqual(x['clamped_obscuration_arcmin'],30)
        x=magnitude(35,30,0);self.assertEqual(x['classification'],'partial')
        self.assertEqual(x['inner_containment'],'occulter_within_eclipsed')
        self.assertEqual(x['clamped_obscuration_arcmin'],30)
        self.assertEqual(magnitude(30,30,0)['boundary'],'COINCIDENT')
    def test_e10_half_duration_boundary(self):
        z=half_durations(30,90,0,720)
        self.assertEqual(z['external']['half_ghatika'],5)
        self.assertEqual(z['internal']['half_ghatika'],2.5)
        self.assertEqual(half_durations(30,90,61,720)['external']['status'],'NO_SEED')
        self.assertEqual(half_durations(30,90,60,720)['external']['status'],'TANGENT')
        self.assertEqual(half_durations(30,90,50,720)['internal']['status'],'NO_SEED')
        self.assertEqual(half_durations(90,30,0,720)['internal_kind'],'containment_only')
    def test_e11_separate_latitude_iterations(self):
        # Independent analytic control: beta(t)=B+k*t, long sep=v*t/60.
        B,k,v=14.,2.,720.
        z=refine_durations(30,90,v,lambda t:B+k*t)
        self.assertEqual(z['status'],'COMPUTED')
        for radius,side,name in ((60,-1,'external_first'),(60,1,'external_last'),(30,-1,'internal_first'),(30,1,'internal_last')):
            a=(v/60)**2+k*k;b=2*B*k;c=B*B-radius*radius
            t=(-b+side*math.sqrt(b*b-4*a*c))/(2*a)
            self.assertAlmostEqual(z[name]['offset_ghatika'],t,delta=1e-7)
            self.assertLessEqual(z[name]['residual_ghatika'],1e-7)
        self.assertGreater(z['external_first']['half_ghatika'],z['external_last']['half_ghatika'])
        beta=linear_motion_latitude(1,0,13,.05)
        self.assertAlmostEqual(beta(60),270*math.sin(math.radians(14.05)))
        self.assertLess(beta(-5),beta(5))
    def test_e11_unavailable_nonconvergence(self):
        self.assertEqual(refine_durations(30,90,720,None)['status'],'UNKNOWN')
        self.assertEqual(refine_durations(30,90,720,lambda t:61)['external_first']['status'],'NO_SEED')
        self.assertEqual(refine_durations(30,90,720,lambda t:None)['external_first']['status'],'UNKNOWN')
        x=refine_durations(30,90,720,lambda t:14+2*t,max_iterations=1)
        self.assertEqual(x['external_first']['status'],'UNKNOWN')
    def test_e12_contacts_order(self):
        z=refine_durations(30,90,720,lambda t:0.)
        c=contact_times(Fraction(2451545,1),z)
        mid=c['middle_jd']
        self.assertEqual(mid-c['external_first'],Fraction(1,12))
        self.assertEqual(c['internal_last']-mid,Fraction(1,24))
        self.assertLess(c['external_first'],c['internal_first'])
        bad={**z,'internal_first':{**z['internal_first'],'offset_ghatika':-6.}}
        self.assertEqual(contact_times(2451545,bad)['status'],'UNKNOWN')
    def test_e13_obscuration(self):
        x=obscuration_at_offset(30,90,9,720,-1.)
        self.assertEqual(x['koti_arcmin'],12)
        self.assertEqual(x['separation_arcmin'],15)
        self.assertEqual(x['source_obscuration_arcmin'],45)
        y=obscuration_at_offset(30,90,0,720,2.,mean_half_ghatika=4.,apparent_half_ghatika=5.)
        self.assertAlmostEqual(y['koti_arcmin'],19.2)
        self.assertAlmostEqual(y['source_obscuration_arcmin'],40.8)
    def test_e14_inverse_asymmetric_and_solar_ratio(self):
        beta=lambda t:14+2*t
        options=dict(before_mean_half_ghatika=4.,before_apparent_half_ghatika=5.,after_mean_half_ghatika=5.,after_apparent_half_ghatika=4.)
        for kwargs in ({},options):
            for raw in (0,10,30):
                z=obscuration_times(30,90,raw,720,beta,**kwargs)
                self.assertEqual(z['status'],'COMPUTED')
                for side,key in (('before','first'),('after','last')):
                    t=z[key]['offset_ghatika']
                    a=obscuration_at_offset(30,90,beta(t),720,t,**({'mean_half_ghatika':kwargs[side+'_mean_half_ghatika'],'apparent_half_ghatika':kwargs[side+'_apparent_half_ghatika']} if kwargs else {}))
                    self.assertAlmostEqual(a['source_obscuration_arcmin'],raw,delta=2e-6)
        self.assertEqual(obscuration_times(30,90,60,720,beta)['first']['status'],'NO_SEED')
        with self.assertRaises(ValueError):obscuration_times(30,90,61,720,beta)
    def test_e15_valana(self):
        a=valana(30,-30,90);b=valana(30,30,90)
        expected=math.degrees(math.asin(.25))
        self.assertAlmostEqual(a['sphuta_deg'],expected)
        self.assertAlmostEqual(b['sphuta_deg'],-expected)
        self.assertEqual(a['direction'],'north');self.assertEqual(b['direction'],'south')
        self.assertAlmostEqual(a['valana_signed_angula'],3438*.25/70)
        self.assertAlmostEqual(a['ideal_radius49_signed_angula'],49*.25)
        self.assertEqual(valana(0,0,90)['direction'],'zero')
        self.assertAlmostEqual(valana(0,0,0)['sphuta_deg'],24)
    def test_e16_projection_scale(self):
        self.assertEqual(projection_scale(30,0,[30,90,-6])['measures_angula'],(10,30,-2))
        self.assertEqual(projection_scale(30,15,[30,90,-6])['measures_angula'],(7.5,22.5,-1.5))
        z=projection_scale(2*6416,4495,[90.5])
        self.assertAlmostEqual(z['arcmin_per_angula'],3+4495/6416)
        self.assertAlmostEqual(z['arcmin_per_angula']*z['measures_angula'][0],90.5)
        with self.assertRaises(ValueError):projection_scale(30,16,[30])

if __name__=='__main__':unittest.main(verbosity=2)
