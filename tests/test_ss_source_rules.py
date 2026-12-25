"""Independent identities, source cases, branch boundaries, and endpoint coverage."""
import math,random,unittest
from fractions import Fraction as Q
from decimal import Decimal
from ss_accuracy import source_rules as s
from ss_accuracy.api import run_accuracy_request
from ss_accuracy.exact import RADIUS
from ss_recovered.api import _icre

W='V4_DECLARED'
FIXTURES={
 'bhujantara':dict(true_longitude_deg='359.99',true_motion_arcmin_day=720,signed_solar_equation_arcmin=60),
 'amplitude':dict(declination_jya=600,colatitude_jya=3000),
 'shadow_base':dict(declination_jya=600,colatitude_jya=3000,equinoctial_shadow_angula=5,hypotenuse_angula=13),
 'prime_vertical':dict(declination_jya=600,latitude_jya=1000,colatitude_jya=3000,equinoctial_shadow_angula=4),
 'corner_altitude':dict(amplitude_jya=800,equinoctial_shadow_angula=4),
 'decl_from_agra':dict(signed_measure_of_amplitude_angula=0,hypotenuse_angula=12,colatitude_jya=3438,max_declination_jya=1397,quadrant=1,witness=W),
 'sun_from_shadow':dict(latitude_deg=20,zenith_distance_deg=20,shadow_direction='NORTH',max_declination_jya=1397,quadrant=2,witness=W),
 'hour_angle_from_shadow':dict(shadow_angula=5,hypotenuse_angula=13,colatitude_jya=3438,diurnal_radius_jya=3438,day_measure_jya=3438,side='WEST',witness=W),
 'shadow_path':dict(points=[[0,1],[1,0],[0,-1]]),
 'observed_ayanamsa':dict(observed_solar_longitude_deg=1,computed_solar_longitude_deg=359),
 'time_from_lagna':dict(sun_longitude_deg=355,lagna_deg=5,rising_prana=[1800]*12),
 'mean_from_true_icre':dict(true_sun_deg=359,apsis_deg=90),
 'meeting_kind':dict(first='MARS',second='JUPITER'),
 'planet_diameters':dict(body='MARS',fourth_hypotenuse=3438,reading='RADIUS_PLUS_FOURTH'),
 'gnomon_demo':dict(altitude_jya=Q(4*3438,5),zenith_distance_jya=Q(3*3438,5)),
 'yuddha':dict(separation_deg='1/2',touching=True,division=False,mingling_rays=False,one_faint=True),
 'heliacal_rule':dict(body='VENUS',relative_longitude_deg=15,motion_kind='DIRECT'),
 'ksetramsa':dict(visibility_time_degrees=12,sign_rising_prana=1800),
 'crescent':dict(signed_base_digits=4,moon_diameter_digits=30,portion_width_digits=5,phase='WAXING'),
 'third_vyatipata':dict(sun_deg=0,moon_deg=225,longitude_frame='SOURCE_AYANAMSA_CORRECTED'),
 'gandanta':dict(moon_deg=120),
 'cities':dict(subsolar_city='YAMAKOTI'),
 'overhead_sun':dict(earth_circumference_yojana=5000,declination_deg=24,max_declination_deg=24),
 'pole':dict(latitude_deg=-15),
 'tropics':dict(earth_circumference_yojana=5000),
 'noon_shadow_dir':dict(latitude_deg=-15,declination_deg=-20),
 'lords':{}, 'star_orbit':{},'water_clock':dict(sink_count=60), 'sadasiti':{},
 'pitr_paksa':dict(solar_deg=164), 'ayana_season':dict(solar_deg=270),
 'punyakala':dict(solar_diameter_arcmin=32,solar_true_motion_arcmin_day=60),
 'month_names':dict(full_moon_nakshatra='KRTTIKA'),
 'jupiter_year':dict(event_day_moon_nakshatra='KRTTIKA',event='RISING'),
 'sine_recursion_commentary':{},
}

def invoke(op,args):
    args={k:str(v) if isinstance(v,Q) else v for k,v in args.items()}
    return run_accuracy_request(dict(mode='source_accuracy',profile=s.PROFILE,operation=op,arguments=args))['result']

class SourceRules(unittest.TestCase):
    def test_all_operations(self):
        self.assertEqual(set(s.OPERATORS),set(FIXTURES))
        for op,args in FIXTURES.items():
            with self.subTest(op=op):self.assertTrue(invoke(op,args)['verse_ids'])
    def test_commentarial_recursion(self):
        from ss_accuracy.exact import JYA_V4,JYA_ICRE,JYA_R94
        a=s.sine_recursion_commentary()
        self.assertEqual(tuple(a['computed_table']),JYA_ICRE);self.assertEqual(tuple(a['computed_table']),JYA_R94)
        self.assertEqual(a['computed_table'][:6],[0,225,449,671,890,1105])
        self.assertEqual(a['computed_table'][-1],3438)
        self.assertEqual(a['differences_by_witness']['V4_DECLARED'],[{'index':18,'computed':3177,'declared':3179},{'index':22,'computed':3409,'declared':3401}])
        self.assertEqual(sum(x['exception'] for x in a['steps']),7)
    def test_units_and_geometry(self):
        r=Q(RADIUS)
        self.assertEqual(s.bhujantara(0,720,60)['signed_correction_arcmin'],2)
        self.assertEqual(s.bhujantara(0,720,-60)['longitude_deg'],Q(360)-Q(1,30))
        self.assertEqual(s.amplitude(600,3000)['signed_amplitude_jya'],Q(3438,5))
        self.assertFalse(s.amplitude(1000,400)['horizon_intersection'])
        self.assertEqual(s.shadow_base(-600,3000,5,13)['signed_north_shadow_base_angula'],Q(38,5))
        self.assertEqual(s.prime_vertical(600,1000,3000,4)['source_input_disagreement_angula'],0)
        self.assertEqual(s.gnomon_demo(4*r/5,3*r/5)['shadow_hasta'],3)
        self.assertEqual(s.gnomon_demo(4*r/5,3*r/5)['hypotenuse_hasta'],5)
        self.assertEqual(s.observed_ayanamsa(1,359)['source_direction'],'EAST')
        self.assertEqual(s.observed_ayanamsa(359,1)['source_direction'],'WEST')
        # Independent analytic spherical relation for the corner altitude.
        n=0
        for phi in range(-60,61,5):
          for delta in range(-24,25,3):
            p=12*math.tan(math.radians(phi)); a=r*Q(str(math.sin(math.radians(delta))/math.cos(math.radians(phi))))
            if abs(a)>r:continue
            try:x=float(Decimal(s.corner_altitude(a,str(p))['altitude_jya']['decimal_approximation_51_significant_digits']))/float(r)
            except ValueError:continue
            self.assertGreaterEqual(x,0);self.assertLessEqual(x,1)
            lhs=math.sin(math.radians(delta))-math.sin(math.radians(phi))*x
            rhs=math.cos(math.radians(phi))*math.sqrt(max(0,1-x*x))/math.sqrt(2)
            self.assertAlmostEqual(abs(lhs),rhs,places=13);n+=1
        self.assertGreater(n,250)
    def test_shadow_inverse_and_circle(self):
        h=s.hour_angle_from_shadow(5,13,3438,3438,3438,'WEST',W)
        self.assertEqual(h['altitude_jya'],Q(12*3438,13))
        self.assertEqual(h['signed_hour_angle_deg'],-s.hour_angle_from_shadow(5,13,3438,3438,3438,'EAST',W)['signed_hour_angle_deg'])
        self.assertEqual(s.decl_from_agra(0,12,3438,1397,2,W)['longitude_deg'],180)
        self.assertEqual(s.sun_from_shadow(-20,20,'SOUTH',1397,1,W)['declination_deg'],0)
        rng=random.Random(314159)
        for _ in range(150):
            x,y,r=[rng.randrange(-1000,1000) for _ in range(3)];r=abs(r)+1
            v=s.shadow_path([[x+r,y],[x,y+r],[x-r,y]])
            self.assertEqual(v['center'],[x,y]);self.assertEqual(v['radius_squared'],r*r)
        self.assertEqual(s.crescent(4,30,15,'WAXING')['internal_edge']['kind'],'STRAIGHT_LINE')
        self.assertEqual(s.crescent(4,30,30,'WANING')['internal_edge']['radius_squared'],225)
        self.assertEqual(s.crescent(4,30,5,'WANING')['base_tip'],[0,-4])
    def test_inverse_manda_against_recovered_forward(self):
        m=_icre(); worst=0
        for ap in (0,30,90,180,270,359.95):
            for i in range(360):
                true=(i+m.manda('SUN',i,ap))%360
                result=s.mean_from_true_icre(true,ap)
                err=abs((result['mean_sun_deg']-i+180)%360-180);worst=max(err,worst)
                self.assertLess(err,1e-10)
        print('2160 native ICRE inverse/forward round trips; max degrees residual',worst)
    def test_calendar_boundaries(self):
        self.assertEqual(s.time_from_lagna(355,5,[1800]*12)['elapsed_since_sunrise_prana'],600)
        self.assertEqual(s.time_from_lagna(0,180,[1800]*12)['source_phase'],'SUNSET')
        self.assertEqual(s.time_from_lagna(0,181,[1800]*12)['source_phase'],'NIGHT')
        self.assertEqual(s.third_vyatipata(0,Q(680,3),'SOURCE_AYANAMSA_CORRECTED')['exact_end_boundary'],True)
        self.assertEqual(s.third_vyatipata(0,225,'SOURCE_AYANAMSA_CORRECTED')['within_seventeenth_yoga'],True)
        for a in (0,120,240):
            self.assertEqual(s.gandanta(a)['source_class'],'GANDANTA_FIRST_PADA')
            self.assertEqual(s.gandanta(a-Q(10,3))['source_class'],'BHA_SANDHI_LAST_PADA')
            self.assertEqual(s.gandanta(a+Q(10,3))['source_class'],'NEITHER')
        self.assertEqual(s.sadasiti()['four_named_boundary_degrees'],[266,352,78,164])
        self.assertTrue(s.pitr_paksa(164)['in_remaining_virgo_arc']);self.assertFalse(s.pitr_paksa(180)['in_remaining_virgo_arc'])
        self.assertEqual(s.ayana_season(270)['season'],'SISIRA');self.assertEqual(s.ayana_season(90)['ayana'],'DAKSINAYANA')
        self.assertEqual(s.punyakala(32,60)['before_ingress_nadi'],16)
        self.assertTrue(s.ayana_season(30)['at_visnupadi_first_ingress']);self.assertFalse(s.ayana_season(60)['at_visnupadi_first_ingress'])
        self.assertEqual(s.gandanta(120,1)['commentary_alternate_two_nadi_class'],'GANDANTA_FIRST_TWO_NADI')
        from collections import Counter
        groups=Counter(s.month_names(x)['month_name'] for x in s.NAKS)
        self.assertEqual(sorted(groups.values()),[2]*9+[3]*3)
        self.assertEqual(s.month_names('REVATI')['month_name'],'ASVINA');self.assertEqual(s.month_names('KRTTIKA')['month_name'],'KARTTIKA')
        self.assertEqual(s.jupiter_year('KRTTIKA','SETTING')['year_name'],'KARTTIKA')
    def test_cosmography_and_diameter_variants(self):
        for c in s.CITY_LONGITUDES:
            a=s.cities(c)['city_events'];self.assertEqual(a[c],'NOON');self.assertEqual(set(a.values()),{'NOON','MIDNIGHT','SUNRISE','SUNSET'})
        self.assertEqual(s.cities('YAMAKOTI')['city_events']['LANKA'],'SUNRISE')
        self.assertEqual(s.pole(-15)['south_pole_altitude_deg'],15)
        self.assertEqual(s.overhead_sun(5400,24,24)['polar_circle_distance_yojana'],990)
        self.assertEqual(s.tropics(5400)['distance_from_equator_yojana'],360)
        self.assertEqual(s.noon_shadow_dir(20,20)['source_direction'],'NONE');self.assertEqual(s.noon_shadow_dir(-20,0)['source_direction'],'SOUTH')
        self.assertEqual(s.star_orbit()['derived_minus_printed_yojana'],12)
        for body,d in s.DIAMETERS.items():
            a=s.planet_diameters(body,3438,'RADIUS_PLUS_FOURTH');self.assertEqual(a['corrected_arcmin'],d/15)
            b=s.planet_diameters(body,3438,'THIRD_PLUS_FOURTH',3000);self.assertGreater(b['corrected_arcmin'],a['corrected_arcmin'])
        self.assertEqual(s.lords()['day_order_from_saturn'],['SATURN','SUN','MOON','MARS','MERCURY','JUPITER','VENUS'])
        self.assertEqual(s.water_clock(60)['elapsed_day_night'],1)
    def test_explicit_branches_and_invalid_inputs(self):
        self.assertEqual(s.heliacal_rule('MERCURY',5,'RETROGRADE')['source_class'],'WEST_SETTING')
        self.assertEqual(s.heliacal_rule('VENUS',5,'DIRECT')['source_class'],'WEST_RISING')
        self.assertEqual(s.yuddha(1,False,False,False,True)['candidate_source_classifications'],[])
        self.assertEqual(s.yuddha(Q(99,100),False,False,False,True)['candidate_source_classifications'],['APASAVYA'])
        self.assertEqual(s.meeting_kind('JUPITER','SUN')['source_kind'],'HELIACAL_SETTING')
        for op,args in [ ('prime_vertical',dict(declination_jya=0,latitude_jya=1000,colatitude_jya=3000,equinoctial_shadow_angula=4)),('shadow_path',dict(points=[[0,0],[1,1],[2,2]])),('planet_diameters',dict(body='MARS',fourth_hypotenuse=3438,reading='auto')),('time_from_lagna',dict(sun_longitude_deg=0,lagna_deg=0,rising_prana=[1801]*12)),('water_clock',dict(sink_count=True)),('crescent',dict(signed_base_digits=0,moon_diameter_digits=10,portion_width_digits=20,phase='WAXING'))]:
            with self.subTest(op=op),self.assertRaises(ValueError):invoke(op,args)

if __name__=='__main__':unittest.main()
