"""Source accuracy gates; no timing criterion. Archive parity optional in CLI."""
from fractions import Fraction as Q
import json,math,random,unittest,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'optimized'))
from ss_accuracy import exact as e
from ss_accuracy.api import run_accuracy_request,EXACT_PROFILE,ICRE,UNVE,ICRE_METHODS,ICRE_FUNCTIONS,R94_BLOCKED,r94_registry
from ss_recovered.api import _icre
from ss_recovered import ss_source_eclipse_rules as eclipse,ss_source_projection_rules as projection
from solver_v4 import run_request

def req(p,op,a):return {'mode':'source_accuracy','profile':p,'operation':op,'arguments':a}
def invoke(p,op,a):
    r=run_request(req(p,op,a))
    assert json.loads(json.dumps(r,allow_nan=False))==r
    return r['result']

# Complete argument coverage of the newly exposed APIs; no callback fiction.
ICRE_FIXTURES={
 'source_declination':dict(longitude=45,latitude=1),
 'retrograde_commutation':dict(days=365258,body='MARS'),
 'source_latitude':dict(days=365258,body='MOON'),
 'ascensional_difference':dict(observer_lat_deg=23,source_declination_deg=15),
 'trepidation_branches':dict(days=365258),
 'illuminated_width':dict(days=123,lunar_disc_diameter_angula=24),
 'orbit_from_revolutions':dict(body='MERCURY'),
 'star_catalogue_28':{},
 'conjunction_roots':dict(first='SUN',second='MOON',start=0,end=70,step=0.25),
 'eclipse_screens':dict(start=0,end=70,node_limit_deg=12,step=.5),
 'source_motion':dict(days=365258,body='SATURN'),
 'mean_period':dict(body='MOON'),
 'day_count_identity':{},
 'earth_circumference':{},
 'shadow_from_altitude':dict(altitude_deg=45),
 'source_planetary_conjunction':dict(days=123,first='MARS',second='JUPITER'),
 'source_planet_separation':dict(days=123,first='MARS',second='JUPITER'),
 'orbit_yojanas':dict(body='SUN'),
 'pitr_day':{},
 'altitude':dict(latitude=20,declination=10,hour_angle=30),
 'degrees_to_sign':dict(longitude=43.5),
 'rohini_numerical_bheda':dict(days=365258,planet='SATURN'),
 'calendar_angular_primitives':dict(days=123),
 'native_moon_rise_set_iteration':dict(sunset_ahargana=123.5,target_kind='WAXING_MOONSET'),
 'native_pata_ayana_candidates':dict(sun_longitude_deg=30,moon_longitude_deg=150,ahargana=123),
 'native_pata_midpoint_scan':dict(start_ahargana=0,end_ahargana=70),
 'native_asterism_conjunction_step':dict(star_dhruvaka_deg=50,corrected_star_longitude_deg=48,planet_true_longitude_deg=47,planet_native_speed_arcmin_day=15),
 'native_pata_duration':dict(true_middle_ahargana=123,sun_true_motion_arcmin_day=60,sun_mean_motion_arcmin_day=59,moon_true_motion_arcmin_day=790,moon_mean_motion_arcmin_day=790),
 'native_drikkarma':dict(true_longitude_deg=40,latitude_arcmin=30,equinoctial_shadow_angula=3,meridian_distance_nadi=4,day_half_nadi=15,declination_of_lon_plus_90_deg=10,hemisphere='EAST_OF_MERIDIAN'),
 'native_asterism_heliacal_limit':dict(star_key='ROHINI',kala_degrees=20),
 'latitude_from_equinoctial_shadow':dict(palabha=3),
 'eclipsed_linear_arcmin':dict(diameter_one_arcmin=32,diameter_two_arcmin=80,latitude_arcmin=2,koti_arcmin=4),
 'time_for_eclipse_grasa':dict(diameter_one_arcmin=32,diameter_two_arcmin=80,latitude_arcmin=2,grasa_arcmin=10,relative_motion_arcmin_per_day=720),
 'eclipse_perceptible':dict(kind='LUNAR',grasa_arcmin=3,moon_diameter_arcmin=32),
 'nati':dict(drikksepa=70),
 'lambana':dict(sun_longitude_deg=20,meridian_longitude_deg=15,drggati=3000),
}
def r94_fixtures():
    durations=eclipse.refine_durations(32,80,720,lambda t:3.)
    path=projection.path((-37.,5.),(0.,3.),(37.,5.))
    return {
      'SS-E01':{},'SS-E02':{},'SS-E03':dict(mean_yojana=6500,true_rate=61,mean_rate=60),
      'SS-E04':dict(corrected_sun_yojana=6500),
      'SS-E05':dict(corrected_sun_yojana=6500,moon_true_rate=13,moon_mean_rate=13),
      'SS-E06':dict(sun_deg=15),'SS-E07':dict(sun_deg=10,moon_deg=190,node_deg=190,kind='lunar'),
      'SS-E08':dict(kind='solar'),'SS-E09':dict(eclipsed_arcmin=32,occulter_arcmin=80,latitude_arcmin=3),
      'SS-E10':dict(eclipsed_arcmin=32,occulter_arcmin=80,latitude_arcmin=3,relative_arcmin_per_day=720),
      'SS-E12':dict(mid_jd=2451545.0,durations=durations),
      'SS-E13':dict(eclipsed_arcmin=32,occulter_arcmin=80,latitude_arcmin=3,relative_arcmin_per_day=720,offset_ghatika=1),
      'SS-E15':dict(observer_latitude_deg=20,hour_angle_deg=30,eclipsed_longitude_deg=45),
      'SS-E16':dict(daylight_duration=30,unnata=10,measures_arcmin=[32,80]),
      'SS-P01':dict(sun_deg=30,meridian_deg=30),
      'SS-P02':dict(latitude_deg=20,meridian_declination_deg=20),
      'SS-P03':dict(lagna_deg=70,latitude_deg=20),
      'SS-P04':dict(lst_deg=80,latitude_deg=20),
      'SS-P05':dict(meridian_sine_signed=.2,orient_sine_value=.3),
      'SS-P06':dict(drkksepa_signed=.2),
      'SS-P07':dict(sun_deg=30,reference_deg=0,drggati_value=1),
      'SS-P09':dict(drkksepa_signed=.2,mean_relative_rate_deg_day=12),
      'SS-P10':dict(true_latitude_deg=.2,avanati_deg=-.1),
      'SS-P11':dict(sun_radius_deg=.25,moon_radius_deg=.3,apparent_latitude_deg=.01,true_relative_rate_deg_day=12),
      'SS-X01':dict(eclipsed_diameter_digits=30,eclipsing_diameter_digits=44),
      'SS-X02':dict(kind='lunar',stage='ingress',valana_digit=10),
      'SS-X03':dict(kind='lunar',stage='ingress',valana_digit=10,latitude_digits=5,eclipsed_diameter_digits=30,eclipsing_diameter_digits=44),
      'SS-X04':dict(kind='lunar',valana_digit=10,latitude_digits=5),
      'SS-X05':dict(kind='lunar',valana_digit=10,latitude_digits=5,eclipsed_diameter_digits=30,eclipsing_diameter_digits=44),
      'SS-X06':dict(point=[2,3],hemisphere='WESTERN'),
      'SS-X07':dict(kind='lunar',covered_diameter_arcmin=5,eclipsed_diameter_arcmin=32,variant='BURGESS'),
      'SS-X08':dict(ingress=[-37,5],middle=[0,3],egress=[37,5]),
      'SS-X09':dict(p=path,stage='ingress',obscuration_digits=10,eclipsed_diameter_digits=30,eclipsing_diameter_digits=44),
      'SS-X10':dict(p=path,eclipsed_diameter_digits=30,eclipsing_diameter_digits=44),
      'SS-X11':dict(kind='lunar',covered_fraction=.8,variant='WILKINSON_THREE_QUARTERS'),
    }
EXACT_FIXTURES={
 'time_chain':dict(prana='21600'),'angle_units':dict(longitude_deg='-1/7200'),
 'day_counts':{},'yuga_structure':{},'elapsed_creation':{},'ahargana':dict(years=100,months=2,tithis=3),
 'mean_motion':dict(body='MOON_NODE'),'mean_longitude':dict(body='SATURN',elapsed_civil_days='1000000000000000000001/7',origin_deg='1/3'),
 'tatkalika':dict(longitude_deg='359.9',daily_motion_deg='1',nadi='12'),
 'jupiter_year':dict(revolutions=6,sign_zero_based=11),'pitr_day':{},
 'sine_sample':dict(angle_deg='17/3',witness='ICRE_DECLARED'),
 'inverse_sine_jya':dict(jya='123.4',witness='ICRE_DECLARED'),
 'weekday_remainders':dict(civil_days=365),
 'desantara':dict(daily_motion_deg='1',eastward_distance_yojana='100',local_circumference_yojana='5000'),
 'geo_longitude':dict(observed_minus_computed_nadi='1/3',local_circumference_yojana='5000'),
 'weekday_start':dict(eastward_distance_yojana='100',local_circumference_yojana='5000'),
 'epoch_phase':dict(body='MOON_NODE',elapsed_solar_years=1955880000,explicit_origin_deg=180),
 'earth_circumference_symbolic':dict(diameter_yojana=1600),
 'orbit_length':dict(body='MOON'),'angular_motion':dict(orbit_yojana=324000),
 'orbit_height':dict(orbit_yojana=324000,earth_diameter_yojana=1600,earth_circumference_yojana='5059.64'),
 'sine_recursion':dict(witness='V4_DECLARED'),
 'planet_day':dict(motion_arcminutes_day=60,sign_rising_prana=1800),
 'panchanga_angles':dict(sun_longitude_deg=10,moon_longitude_deg=22),
 'panchanga_linear_end':dict(sun_longitude_deg=10,moon_longitude_deg=22,sun_true_motion_arcmin_day=60,moon_true_motion_arcmin_day=780)}

class AccuracyTests(unittest.TestCase):
    def test_exact_identities(self):
        d=e.day_counts();self.assertEqual((d['civil_days'],d['adhimasa'],d['ksaya']),(1577917828,1593336,25082252))
        self.assertEqual(e.elapsed_creation()['end_krta_since_creation'],1953720000)
        self.assertEqual(e.elapsed_creation()['kali_start_since_creation'],1955880000)
        y=e.yuga_structure();self.assertEqual(y['kalpa_years'],4320000000)
        self.assertEqual(y['each_twilight_years']['krta'],144000)
        self.assertEqual(y['main_age_years']['krta'],1440000)
        self.assertEqual(e.tatkalika('359.9','1',12)['longitude_degrees'],Q(1,10))
        self.assertEqual(e.time_chain(21600)['sidereal_day'],1)
        self.assertEqual(e.angle_units('360')['rasi_zero_based'],0)
        self.assertEqual(e.angle_units('1/7200')['vikala'],Q(1,2))
    def test_additional_source_arithmetic(self):
        self.assertEqual(e.weekday_remainders(7)['day_remainder_from_sunday'],0)
        self.assertEqual(e.geo_longitude(10,6000)['eastward_distance_yojana'],1000)
        self.assertEqual(e.weekday_start(1000,6000)['signed_offset_from_local_midnight_nadi'],-10)
        self.assertEqual(e.desantara(1,1000,6000)['signed_longitude_correction_deg'],Q(-1,6))
        self.assertEqual(e.epoch_phase('SUN',e.MY,0)['phase_degrees'],0)
        self.assertEqual(e.earth_circumference_symbolic()['radicand'],10)
        self.assertEqual(e.orbit_length('MOON')['source_orbit_yojana'],324000)
        self.assertEqual(e.angular_motion(324000)['motion_arcminutes_day'],e.mean_motion('MOON')['daily_motion_degrees']*60)
        self.assertEqual(e.orbit_height(1000,100,500)['height_yojana'],50)
        self.assertEqual(e.sine_recursion('V4_DECLARED')['unrounded_recurrence'][2],449)
        self.assertEqual(e.planet_day(60,1800)['planet_day_prana'],21660)
        p=e.panchanga_angles(10,22);self.assertEqual(p['tithi_index_zero_based'],1)
        self.assertEqual(p['remaining_arcmin_to_next_tithi'],720)
        self.assertEqual(e.panchanga_linear_end(10,22,60,780)['next_boundary_nadi']['tithi'],60)
    def test_exact_profile_parameters(self):
        ss=_icre();profile=ss.profile['parameters']
        for k,v in [('rev.SUN',e.SUN),('rev.MOON',e.MOON),('days.sidereal',e.SIDEREAL),
                    ('days.civil',e.CIVIL),('months.adhika',e.ADHIKA),('days.ksaya',e.KSAYA),('days.lunar',e.LUNAR_DAYS)]:
            self.assertEqual(Q(str(profile[k]['value'])),v)
        self.assertEqual(tuple(int(n) for n in ss.sines),e.JYA_ICRE)
        from ss_recovered import unve_native
        self.assertEqual(tuple(map(int,unve_native.J)),e.JYA_R94)
        from native_model import JYA
        self.assertEqual(tuple(map(int,JYA)),e.JYA_V4)
    def test_full_cycle_and_large_integer_floor(self):
        for i in (1,2,1000,10**22):
            self.assertEqual(e.ahargana(i*e.MY,0,0)['civil_days'],i*e.CIVIL)
        rng=random.Random(42)
        from ss_recovered.icre_astro.ss_partial_completion import SSPartialCompletions
        old=SSPartialCompletions(_icre())
        for i in range(256):
            y=rng.randrange(0,50000);m=rng.randrange(12);t=rng.randrange(30)
            got=e.ahargana(y,m,t)
            exp=old.source_ahargana(y,m,t).values
            for k,v in exp.items():self.assertEqual(got[k],v)
        for body in list(e.REV)+list(e.KALPA_REV):
            period=e.mean_motion(body)['cycle_civil_days']
            for x in (Q(-17,3),Q(17,3),Q(10**25,7)):
                a=e.mean_longitude(body,x,Q(1,3))['mean_longitude_degrees']
                b=e.mean_longitude(body,x+period,Q(1,3))['mean_longitude_degrees']
                self.assertEqual(a,b)
    def test_every_table_node_and_interpolation(self):
        for w,table in e.TABLES.items():
            for i,j in enumerate(table):
                a=Q(15*i,4)
                d=e.sine_sample(a,w)
                self.assertEqual(d['jya'],j)
                self.assertEqual(e.inverse_sine_jya(j,w)['principal_arc_degrees'],a)
                self.assertEqual(d['versine'],3438-table[24-i])
                self.assertEqual(e.sine_sample(-a,w)['jya'],-j)
            for i in range(24):
                a=Q(15*i,4)+Q(15,8)
                self.assertEqual(e.sine_sample(a,w)['jya'],Q(table[i]+table[i+1],2))
                j=e.sine_sample(a,w)['jya']
                self.assertEqual(e.inverse_sine_jya(j,w)['principal_arc_degrees'],a)
        self.assertEqual(e.sine_sample(180,'ICRE_DECLARED')['versine'],6876)
    def test_every_new_endpoint(self):
        self.assertEqual(set(EXACT_FIXTURES),set(e.OPERATORS))
        self.assertEqual(set(ICRE_FIXTURES),set(ICRE_METHODS)|set(ICRE_FUNCTIONS))
        for p,fixtures in ((EXACT_PROFILE,EXACT_FIXTURES),(ICRE,ICRE_FIXTURES),(UNVE,r94_fixtures())):
            for op,a in fixtures.items():
                with self.subTest(profile=p,operation=op):
                    invoke(p,op,a)
        self.assertEqual(set(r94_fixtures()),set(r94_registry())-R94_BLOCKED)
        invoke(UNVE,'scalar_parallax',dict(sun_deg=30,latitude_deg=20,lst_deg=35,mean_relative_rate_deg_day=12))
    def test_guard_and_ledger(self):
        for profile,op,a in [(EXACT_PROFILE,'ahargana',dict(years=True,months=1,tithis=1)),
                             (EXACT_PROFILE,'sine_sample',dict(angle_deg=20,witness='auto')),
                             (UNVE,'SS-P08',{}),(ICRE,'panchanga_inputs',dict(days=100))]:
            with self.assertRaises(ValueError):invoke(profile,op,a)
        import csv
        ledger=ROOT/'research/ss-accuracy'
        def read(n):
            with (ledger/n).open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
        v=read('MASTER_VERSE_LEDGER.csv'); f=read('MASTER_FORMULA_LEDGER.csv')
        self.assertEqual(len(v),500);self.assertEqual(len({x['verse_id'] for x in v}),500)
        self.assertEqual(len(f),125);self.assertEqual(len(read('MASTER_ATOMIC_RULE_LEDGER.csv')),40)
        self.assertEqual(len(read('PARAMETER_LEDGER.csv')),171)
        self.assertEqual({x['closure'] for x in f},{'OPEN'})
        self.assertTrue(all(x['sanskrit_iast_raw'] and x['devanagari_display_from_raw_iast'] for x in v))
        for c in range(1,15):self.assertTrue((ledger/'chapters'/f'SS_CH_{c:02}.md').exists())

if __name__=='__main__':unittest.main()
