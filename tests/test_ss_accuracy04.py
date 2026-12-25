"""SS-only correctness; no import or call to any ICRE model."""
import unittest, sys, subprocess
from fractions import Fraction as Q
from ss_accuracy import ss_only as s
from ss_accuracy.api import run_accuracy_request
W='RANGANATHA_RECURRENCE'

class SourceOnly(unittest.TestCase):
    def test_isolation(self):
        self.assertNotIn('mean_from_true_icre',s.OPERATORS)
        code="""from ss_accuracy.api import run_accuracy_request
import sys
r=run_accuracy_request(dict(mode='source_accuracy',profile='SS_SOURCE_RULES_V4',operation='planet_state',arguments=dict(elapsed_days=1811945,body='MERCURY',witness='RANGANATHA_RECURRENCE',motion_radius='TRIJYA')))
assert not any('icre_astro' in k for k in sys.modules)
assert 'icre_literal_motion_float64' not in r['result']
"""
        subprocess.run([sys.executable,'-c',code],check=True)
        with self.assertRaises(ValueError):s.planet_state(0,'SUN','ICRE_DECLARED',motion_radius='TRIJYA')
        with self.assertRaises(ValueError):run_accuracy_request(dict(mode='source_accuracy',profile=s.PROFILE,operation='mean_from_true_icre',arguments={}))
    def test_station_boundaries(self):
        for b,t in [('MARS',164),('MERCURY',144),('JUPITER',130),('VENUS',163),('SATURN',115)]:
            for x,z in [(Q(t)-Q(1,100),'DIRECT'),(t,'RETROGRADE'),(360-t-Q(1,100),'RETROGRADE'),(360-t,'DIRECT')]:
                self.assertEqual(s.station_rule(b,x)['state'],z)
    def test_classes(self):
        self.assertEqual(len(s.motion_classes(3)['classes']),8)
        self.assertIsNone(s.motion_classes(-5)['specific_class'])
        self.assertEqual(s.motion_classes(0)['direction'],'STATIONARY')
    def test_ayana(self):
        period=Q(s.e.CIVIL,600)
        for x,z in [(0,0),(period/4,27),(period/2,0),(period*3/4,-27),(period,0)]:
            self.assertEqual(s.ayanamsa(x,first_correction='ADD')['ayanamsa_deg'],z)
            self.assertEqual(s.ayanamsa(x,first_correction='SUBTRACT')['ayanamsa_deg'],-z)
    def test_jya(self):
        trace=s.sine_recursion()
        self.assertEqual(trace['differences_by_witness'][W],[])
        self.assertEqual(s.sine_sample('67.5',W)['jya'],3177)
        self.assertEqual(s.sine_sample('67.5','GRETIL_NUMBER_WORDS')['jya'],3179)
    def test_cara_and_rising(self):
        for w in s.WITNESSES:
            self.assertEqual(s.rising_times(0,w)['rising_prana'],list(s.LANKA))
            for p in (-5,5):
                z=s.rising_times(p,w)
                self.assertEqual(sum(z['rising_prana']),21600)
                self.assertEqual(z['rising_prana'][0],s.LANKA[0]-z['cara_boundary_prana'][0])
                self.assertEqual(z['rising_prana'][5],s.LANKA[5]+z['cara_boundary_prana'][0])
            c=s.cara(20,5,w);d=s.cara(-20,5,w)
            self.assertEqual(c['day_prana'],d['night_prana'])
            self.assertEqual(s.cara(80,100,w)['status'],'POLAR_LIMIT')
    def test_lagna_roundtrip(self):
        for p in (-5,0,5):
            r=s.rising_times(p,W)['rising_prana']
            for a in range(-360,720,7):
                for t in (-7200,0,360,10800,21600):
                    b=s.lagna(a,t,r)['longitude_deg']
                    self.assertEqual((s.oa(b,r)-s.oa(a,r))%21600,t%21600)
    def test_shadow_geometry(self):
        self.assertEqual(s.gnomon(5)['hypotenuse_angula_approx'],13)
        self.assertEqual(s.shadow_from_altitude(3438)['shadow_angula_approx'],0)
        self.assertEqual(s.altitude(3438,0,3438,3438,W)['altitude_deg'],90)
        self.assertEqual(s.noon_shadow(20,20,W)['shadow_direction'],'NONE')
        self.assertEqual(s.shadow_tip(5,3,0,'AFTERNOON')['east_angula_approx'],4)
        self.assertEqual(s.directions([-3,4],[3,4])['east_vector'],[6,0])
    def test_conjunction_sign_and_wrap(self):
        cases=[(10,12,120,60,2),(12,10,120,60,-2),(10,12,-120,-60,-2),(10,12,60,-60,1),(359,1,120,60,2)]
        for a,b,v,u,t in cases:
            x=s.conjunction(a,b,v,u)
            self.assertEqual(x['signed_days'],t)
            self.assertEqual(x['common_longitude_deg'],(a+Q(t*v,60))%360)
            self.assertEqual(s.conjunction(b,a,u,v)['signed_days'],t)
        self.assertEqual(s.conjunction(0,180,1,2)['status'],'UNKNOWN')
        self.assertEqual(s.conjunction(1,2,4,4)['status'],'UNKNOWN')
    def test_drkkarma(self):
        e=s.drkkarma(30,60,6,10,15,'EAST',24);w=s.drkkarma(30,60,6,10,15,'WEST',24)
        self.assertEqual(e['aksa_arcmin'],-20);self.assertEqual(w['aksa_arcmin'],20)
        self.assertEqual(e['ayana_arcmin'],-24)
        self.assertEqual(s.separation(-3,5)['separation_arcmin'],8)
    def test_catalogue(self):
        c=s.star_catalogue();d={x['name']:x for x in c['junction_stars']}
        self.assertEqual((len(d),len(c['other_stars'])),(28,7))
        self.assertEqual(d['ASVINI']['polar_longitude_deg'],8)
        self.assertEqual(d['CITRA']['polar_longitude_deg'],180)
        self.assertEqual(d['ABHIJIT']['polar_longitude_deg'],Q(800,3))
        self.assertEqual(len(s.STAR_LIMITS),31)
        self.assertTrue(s.rohini(46,'-2.1')['source_numeric_predicate'])
        self.assertFalse(s.rohini(47,-3)['source_numeric_predicate'])
        self.assertEqual(s.star_conjunction(10,11,-60)['event'],'PAST')
    def test_heliacal(self):
        for body,v,limit in [('MARS',30,17),('JUPITER',5,11),('SATURN',2,15),('MERCURY',-1,12),('MERCURY',100,14),('VENUS',-1,8),('VENUS',100,10),('MOON',780,12),('SVATI',0,13),('PUSYA',0,21)]:
            for h,ref,b in [('EAST','SUNRISE',340),('WEST','SUNSET',20)]:
                z=s.heliacal(body,0,b,b,60,v,s.LANKA,horizon=h,reference=ref)
                self.assertEqual(z['threshold_time_degrees'],limit);self.assertEqual(z['actual_visibility'],'UNKNOWN')
                self.assertEqual(z['event'],'RISING' if (h=='WEST')==(v>60) else 'SETTING')
        self.assertEqual(s.heliacal('VENUS',0,20,20,60,50,s.LANKA,horizon='WEST',reference='SUNSET')['status'],'UNKNOWN')
    def test_inverse(self):
        for n in range(0,360,15):
            target=(Q(n)+s.correction('SUN','MANDA',n,78,W)['equation_deg'])%360
            z=s.mean_from_true(target,78,W)
            self.assertLess(abs(z['residual_deg']),Q(1,10**19))
    def test_moon(self):
        for m,ph in [(40,'WAXING'),(200,'WANING')]:
            z=s.moon_rise_set(0,m,60,780,s.LANKA,phase=ph)
            self.assertEqual(z['status'],'COMPUTED')
            self.assertGreater(z['offset_prana'],0)
        self.assertEqual(s.moon_bright(90,12)['portion_width_digits'],6)
        self.assertEqual(s.horn(5,5,0,12,W)['hypotenuse_angula_approx'],12)
    def test_disks_and_duration(self):
        vs=s.e.mean_motion('SUN')['daily_motion_degrees']*60
        vm=s.e.mean_motion('MOON')['daily_motion_degrees']*60
        z=s.diameters(vs,vm)
        self.assertEqual(z['moon_arcmin'],32)
        self.assertEqual(z['sun_arcmin'],Q(6500*4320000,15*57753336))
        self.assertEqual(s.pata_duration(100,30,30,60,660)['half_nadi'],3)
    def test_mahapata(self):
        kw=dict(witness=W,first_correction='ADD',motion_radius='TRIJYA',branch_window_deg=90,secondary_equator_window_deg='4.5')
        z=s.mahapata(1811945,1811977,**kw)
        self.assertEqual({x['kind'] for x in z['events']},{'SS.MAHAPATA.VAIDHRITI','SS.MAHAPATA.VYATIPATA'})
        for a in z['events']:
            self.assertLess(abs(a['residual_deg']),1e-9)
            self.assertEqual(a['duration']['middle_day'],a['elapsed_day'])
            self.assertNotIn('jd',a)
        zz=s.mahapata(1811977,1811945,**kw)
        self.assertEqual([x['elapsed_day'] for x in z['events']],[x['elapsed_day'] for x in reversed(zz['events'])])
    def test_conjunction_refinement(self):
        z=s.conjunction_scan('SUN','MOON',1811945,1811977,W,motion_radius='TRIJYA')
        self.assertEqual(len(z['events']),1)
        self.assertLess(abs(z['events'][0]['residual_deg']),Q(1,10**8))
        self.assertEqual(z['completeness'],'SAMPLED_NOT_CERTIFIED')
    def test_archived_ss_scalar_and_worked_count(self):
        self.assertEqual(s.r94_atomic_rule('SS-E01',{}),6500)
        z=s.OPERATORS['ahargana_calendar'](4960,9,7,year_origin='KALI_START',intercalation_adjustment=0)
        self.assertEqual(z['creation_ahargana'],714404108572)
        self.assertEqual(z['kali_ahargana'],1811945)
        self.assertEqual(z['lords']['day_current'],'Sun')
        self.assertEqual(s.epoch_anchors()['kali_elapsed_civil_days'],714402296627)
    def test_measures(self):
        z=s.measures()['mean_civil_days'];self.assertEqual(len(z),9)
        self.assertEqual(z['LUNAR_TITHI']*30,z['PITR_DAY_NIGHT'])
        self.assertEqual(z['SOLAR_YEAR'],z['DIVINE_DAY_NIGHT'])

if __name__=='__main__':unittest.main()
