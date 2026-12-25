"""SS08: one source-derived numerical or structural assertion per formula
group, all 14 chapter routes, dependency chaining, native solar contact
residuals, and V7 immutability. Inputs are synthetic native examples, not
observed celestial positions. Reference expectations are literals or
independently evaluated arithmetic from the named verse group.
"""
import unittest,csv,json
from pathlib import Path
from fractions import Fraction as Q
from ss_accuracy import ss_v8 as v,ss_v7 as old,ss_only as s
from ss_accuracy.api import run_accuracy_request
ROOT=Path(__file__).resolve().parents[1]/'research'/'ss-accuracy'
W='RANGANATHA_RECURRENCE'
RISE=[1670,1795,1935,1935,1795,1670]*2
D=1582237828-4320000;M=57753336;SUN=4320000
LUNAR=dict(mid_day=100,sun_deg=0,moon_deg=180,node_deg=180,sun_motion_arcmin_day=60,moon_motion_arcmin_day=790,node_motion_arcmin_day=-3,witness=W)
SOLAR=dict(true_middle_day=100,sun_deg=0,moon_deg=0,node_deg=0,sun_motion_arcmin_day=60,moon_motion_arcmin_day=790,node_motion_arcmin_day=-3,
 reference_deg=0,reference_motion_deg_day=360,signed_drkksepa_jya=0,mean_relative_arcmin_day=720,witness=W,latitude_rule='MEAN_MOTION')
HEL=dict(body='MARS',sun_deg=0,body_deg=20,body_apparent_deg=20,sun_motion_arcmin_day=60,body_motion_arcmin_day=30,rising_prana=RISE,horizon='WEST',reference='SUNSET')
PATA=dict(start_offset_day=0,end_offset_day=30,sun_deg=0,moon_deg=180,node_deg=0,sun_motion_arcmin_day=60,moon_motion_arcmin_day=780,node_motion_arcmin_day=-3,witness=W,branch_window_deg=60,secondary_equator_window_deg=5)
PATH=dict(ingress=[-3,4],middle=[0,5],egress=[3,4],obscuration_digits=2,eclipsed_diameter_digits=6,eclipsing_diameter_digits=8)
STATE=dict(elapsed_days=123,body='MARS',witness=W,motion_radius='TRIJYA')
CONJ=dict(first_deg=359,second_deg=1,first_motion_arcmin_day=120,second_motion_arcmin_day=60)
CORR=dict(body='MARS',kind='MANDA',position_deg=0,reference_deg=0,witness=W)
DECL=dict(longitude_deg=0,ayanamsa_deg=0,latitude_arcmin=60,witness=W)
PAR=dict(sun_deg=90,reference_deg=0,signed_drkksepa_jya=0,mean_relative_arcmin_day=720,witness=W,latitude_rule='MEAN_MOTION')
LAT=dict(body='MOON',longitude_deg=90,node_deg=0,witness=W)
C={}
def case(name,args,path,expected):
    C['F.'+name]=(args,path.split('.') if path else [],expected)
case('ahargana',dict(years=4960,months=9,tithis=7,year_origin='KALI_START',intercalation_adjustment=0),'kali_ahargana',1811945)
case('altitude',dict(day_measure_jya=3438,hour_angle_deg=0,day_radius_jya=3438,colatitude_jya=3438,witness=W),'altitude_deg',90)
case('amplitude',dict(declination_jya=100,colatitude_jya=3438),'signed_amplitude_jya',100)
case('angle_units',dict(longitude_deg='181.5'),'kala',30)
case('angular_motion',dict(orbit_yojana=324000),'motion_arcminutes_day',Q(M*21600,D))
case('arc_from_sine',dict(jya=225,witness=W),'principal_arc_degrees',Q(15,4))
case('armillary',dict(latitude_deg=20,witness=W,elapsed_naksatra_nadi=15),'drive.westward_rotation_deg',270)
case('ayana_season',dict(solar_deg=270),'ayana','UTTARAYANA')
case('ayanamsa',dict(elapsed_days=Q(D,2400),first_correction='ADD'),'ayanamsa_deg',27)
case('bhujantara',dict(true_longitude_deg=0,true_motion_arcmin_day=720,signed_solar_equation_arcmin=30),'signed_correction_arcmin',1)
case('cara',dict(declination_deg=20,equinoctial_shadow_angula=0,witness=W),'day_prana',10800)
case('cities',dict(subsolar_city='YAMAKOTI'),'city_events.LANKA','SUNRISE')
case('clocks',dict(sink_count=60,peacock_release_count=15),'elapsed_prana',21600)
case('conj_status',CONJ,'event','FUTURE')
case('conjunction',CONJ,'signed_days',2)
case('contacts',LUNAR,'contacts.external_first.status','BRACKETED')
case('corner_altitude',dict(amplitude_jya=0,equinoctial_shadow_angula=0),'altitude_jya.radicand',3438**2)
case('correction_sequence',STATE,'stages.first_sighra.kind','SIGHRA')
case('crescent',dict(signed_base_digits=0,moon_diameter_digits=12,portion_width_digits=6,phase='WAXING'),'internal_edge.kind','STRAIGHT_LINE')
case('day_counts',{},'civil_days',D)
case('decl_from_agra',dict(signed_measure_of_amplitude_angula=0,hypotenuse_angula=12,colatitude_jya=3438,max_declination_jya=1397,quadrant=1,witness=W),'longitude_deg',0)
case('declination',DECL,'source_true_declination_deg',1)
case('desantara',dict(daily_motion_deg=12,eastward_distance_yojana=100,local_circumference_yojana=6000),'signed_longitude_correction_deg',Q(-1,5))
case('diameters',dict(sun_true_motion_arcmin_day=str(Q(SUN*21600,D)),moon_true_motion_arcmin_day=str(Q(M*21600,D))),'moon_arcmin',32)
case('digits',dict(daylight_ghatika=30,unnata_ghatika=15,measures_arcmin=[32]),'measures_angula.0',8)
case('directions',dict(morning_tip=[-3,4],afternoon_tip=[3,4]),'east_vector',[6,0])
case('drkkarma',dict(longitude_deg=30,latitude_arcmin=60,equinoctial_shadow_angula=6,meridian_distance_nadi=10,half_day_or_night_nadi=15,side='EAST',declination_plus_90_deg=24),'aksa_arcmin',-20)
case('earth_circumference',{},'radicand',10)
case('eclipse_colour',dict(kind='LUNAR',covered_fraction='4/5',stage='EGRESS',reading='RANGANATHA'),'source_colour','DARK_COPPER')
case('eclipse_condition',LUNAR,'magnitude.classification','TOTAL')
case('eclipse_magnitude',dict(eclipsed_arcmin=32,occulter_arcmin=80,latitude_arcmin=24),'covered_arcmin',32)
case('elapsed',{},'creation_years',47400*360)
case('epoch',{},'kali_elapsed_civil_days',714402296627)
case('equation_sign',CORR,'sign','ZERO')
case('gandanta',dict(moon_deg=120),'source_class','GANDANTA_FIRST_PADA')
case('geo_longitude',dict(observed_minus_computed_nadi=10,local_circumference_yojana=6000),'eastward_distance_yojana',1000)
case('gnomon',dict(shadow_angula=5),'hypotenuse_squared_angula',169)
case('gnomon_demo',dict(first_shadow_xy=[3,4],second_shadow_xy=[3,0],signed_gap_arcmin=96,daylight_ghatika=32,unnata_ghatika=0),'staff_exposed_angula',96)
case('grasa_at',dict(eclipsed_arcmin=30,occulter_arcmin=80,latitude_arcmin=3,relative_motion_arcmin_day=720,offset_ghatika='1/3'),'separation_arcmin.lower',5)
case('half_duration',dict(eclipsed_arcmin=6,occulter_arcmin=4,latitude_arcmin=3,relative_motion_arcmin_day=60),'external.half_ghatika.lower',4)
case('height',dict(orbit_yojana=600,earth_diameter_yojana=40,earth_circumference_yojana=120),'height_yojana',80)
case('heliacal_days',HEL,'source_linear_days',Q((17*60*30-20*1670)*1800,30*(-30)*1670))
case('heliacal_kalamsa',HEL,'time_degrees',Q(20*1670,1800))
case('heliacal_rule',dict(body='MARS',sun_motion_arcmin_day=60,body_motion_arcmin_day=30,horizon='WEST',reading='RECEIVED_NAMED_BRANCH'),'event','SETTING')
case('horn',dict(sun_declination_deg=5,moon_declination_deg=5,latitude_deg=0,moon_noon_hypotenuse_angula=12,witness=W),'hypotenuse_squared_angula',144)
case('hour_angle_from_shadow',dict(shadow_angula=0,hypotenuse_angula=12,colatitude_jya=3438,diurnal_radius_jya=3438,day_measure_jya=3438,side='WEST',witness=W),'signed_hour_angle_deg',0)
case('jupiter_cycle',dict(revolutions=6,sign_zero_based=3),'cycle_index_zero_based_from_vijaya',15)
case('jupiter_year',dict(event_day_moon_nakshatra='KRTTIKA',event='SETTING'),'year_name','KARTTIKA')
case('kalamsa',HEL,'threshold_time_degrees',17)
case('ksetramsa',dict(visibility_time_degrees=12,sign_rising_prana=1800),'visibility_arc_degrees',12)
case('lagna',dict(sun_deg=0,elapsed_prana=1670,rising_prana=RISE),'longitude_deg',30)
case('lambana',PAR,'lambana_ghatika_lower',4)
case('latitude',LAT,'latitude_arcmin',270)
case('latitude_direction',LAT,'direction','NORTH')
case('latitude_from_shadow',dict(signed_equinoctial_shadow_angula=0,witness=W),'latitude_deg_approx',0)
case('lords',{},'day_order_from_saturn.1','SUN')
case('lunar_eclipse',LUNAR,'status','SOURCE_CONTACT_BRACKETS')
case('madhyalagna',dict(sun_deg=0,signed_meridian_distance_nadi=0),'longitude_deg',0)
case('manda',CORR,'equation_deg',0)
case('mean_from_true',dict(true_sun_deg=78,apsis_deg=78,witness=W),'mean_longitude_deg_approx',78)
case('mean_longitude',dict(body='SUN',elapsed_civil_days=D,origin_deg=42),'mean_longitude_degrees',42)
case('measures',{},'mean_civil_days.SIDEREAL_DAY',Q(D,1582237828))
case('meeting_kind',dict(first='MOON',second='JUPITER'),'source_kind','MEETING')
case('month_names',dict(full_moon_nakshatra='KRTTIKA'),'month_name','KARTTIKA')
case('moon_bright',dict(elongation_deg=90,moon_diameter_digits=12),'portion_width_digits',6)
case('moon_rise_set',dict(sun_deg=0,moon_deg=40,sun_motion_arcmin_day=60,moon_motion_arcmin_day=780,rising_prana=RISE,phase='WAXING'),'event','MOONSET')
case('motion_class',dict(motion_arcmin_day=-5,mean_motion_arcmin_day=10,motion_trend_arcmin_day2=1),'source_class','VAKRĀ')
case('nati',{**PAR,'signed_drkksepa_jya':70,'latitude_rule':'DIVIDE_70'},'avanati_arcmin',1)
case('noon_shadow',dict(latitude_deg=20,declination_deg=20,witness=W),'shadow_direction','NONE')
case('noon_shadow_dir',dict(latitude_deg=10,declination_deg=20),'source_direction','SOUTH')
case('observed_ayanamsa',dict(observed_solar_longitude_deg=1,computed_solar_longitude_deg=359),'observed_minus_computed_deg',2)
case('orbit',dict(body='MOON'),'source_orbit_yojana',324000)
case('overhead_sun',dict(earth_circumference_yojana=5400,declination_deg=24,max_declination_deg=24),'polar_circle_distance_yojana',990)
case('panchanga',dict(sun_longitude_deg=0,moon_longitude_deg=12),'tithi_index_zero_based',1)
case('panchanga_end',dict(sun_longitude_deg=0,moon_longitude_deg=0,sun_true_motion_arcmin_day=60,moon_true_motion_arcmin_day=780),'next_boundary_nadi.tithi',60)
case('parallax_full',{**PAR,'signed_drkksepa_jya':3438},'avanati_arcmin',48)
case('pata',PATA,'events.0.residual_deg',0)
case('perceptible',dict(kind='LUNAR',covered_arcmin=3,diameter_arcmin=36,reading='RANGANATHA',horizon_context='ORDINARY'),'source_assertion','NOT_VISIBLE_AT_THRESHOLD')
case('phase_on_path',PATH,'intersection_status','CONCENTRIC_UNDERDETERMINED')
case('pitr_day',{},'synodic_month_mean_civil_days',Q(D,M-SUN))
case('pitr_paksa',dict(solar_deg=164),'in_remaining_virgo_arc',True)
case('planet_day',dict(motion_arcminutes_day=100,sign_rising_prana=1800),'planet_day_prana',21700)
case('planet_diameters',dict(body='MARS',fourth_hypotenuse=3438,reading='RADIUS_PLUS_FOURTH'),'corrected_arcmin',2)
case('polar_day',dict(latitude_deg=80,declination_deg=20,witness=W),'day_prana',21600)
case('pole',dict(latitude_deg=-20),'north_pole_altitude_deg',-20)
case('prime_vertical',dict(declination_jya=100,latitude_jya=200,colatitude_jya=3000,equinoctial_shadow_angula='4/5'),'hypotenuse_from_latitude_jya_angula',24)
case('projection',PATH,'radius.lower',5)
case('punyakala',dict(solar_diameter_arcmin=30,solar_true_motion_arcmin_day=60),'before_ingress_nadi',15)
case('retrogression',dict(body='MARS',commutation_deg=164),'state','RETROGRADE')
case('revolutions',dict(body='MOON'),'revolutions',M)
case('rising_times',dict(equinoctial_shadow_angula=0,witness=W),'rising_prana',RISE)
case('rohini_cart',dict(longitude_deg=47,latitude_deg=-3,reading='RANGANATHA_POINT'),'source_numeric_predicate',True)
case('sadasiti',{},'four_named_boundary_degrees',[266,352,78,164])
case('separation',dict(first_latitude_arcmin=-3,second_latitude_arcmin=5),'separation_arcmin',8)
case('shadow_base',dict(declination_jya=0,colatitude_jya=3438,equinoctial_shadow_angula=5,hypotenuse_angula=13),'signed_north_shadow_base_angula',5)
case('shadow_from_altitude',dict(altitude_jya=3438),'shadow_squared_angula',0)
case('shadow_path',dict(points=[[1,0],[0,1],[-1,0]]),'radius_squared',1)
case('shadow_tip',dict(shadow_length_angula=5,equinoctial_shadow_angula=3,signed_amplitude_angula=0,side='AFTERNOON'),'east_squared_angula',16)
case('sighra',{**CORR,'kind':'SIGHRA'},'equation_deg',0)
case('sine_interp',dict(angle_deg='15/8',witness=W),'jya',Q(225,2))
case('sine_recursion',{},'computed_table.1',225)
case('solar_eclipse',SOLAR,'status','SOURCE_LOCAL_CONTACTS')
case('star_catalogue',{},'junction_stars.0.polar_longitude_deg',8)
case('star_conjunction',dict(planet_apparent_deg=10,star_polar_deg=11,planet_motion_arcmin_day=-60),'signed_days',-1)
case('star_dhruvaka',dict(elapsed_asterisms=0,value_tens_arcmin=48),'polar_longitude_deg',8)
case('star_orbit',{},'printed_star_orbit_yojana',259890000)
case('star_visibility',dict(name='BHARANI',time_degrees=21,reading='RECEIVED_SANSKRIT'),'threshold_class','AT')
case('sun_from_shadow',dict(latitude_deg=20,zenith_distance_deg=20,shadow_direction='NORTH',max_declination_jya=1397,quadrant=2,witness=W),'longitude_deg',180)
case('sun_moon_true',{**STATE,'body':'SUN'},'latitude_arcmin',0)
case('tatkalika',dict(longitude_deg=359,daily_motion_deg=12,nadi=10),'longitude_degrees',1)
case('third_vyatipata',dict(sun_deg=100,moon_deg=120,longitude_frame='SOURCE_AYANAMSA_CORRECTED'),'within_seventeenth_yoga',True)
case('time_chain',dict(prana=21600),'nadi',60)
case('time_for_grasa',dict(eclipsed_arcmin=6,occulter_arcmin=4,latitude_arcmin=3,relative_motion_arcmin_day=60,source_grasa_arcmin=0),'offset_ghatika.lower',4)
case('time_from_lagna',dict(sun_longitude_deg=0,lagna_deg=30,rising_prana=RISE),'elapsed_since_sunrise_prana',1670)
case('tropics',dict(earth_circumference_yojana=5400),'distance_from_equator_yojana',360)
case('true_declination',DECL,'source_true_declination_deg',1)
case('true_motion',{**STATE,'body':'SUN'},'motion_direction','DIRECT')
case('valana',dict(observer_latitude_deg=0,hour_angle_deg=0,eclipsed_longitude_deg=90,witness=W),'valana_signed_angula',0)
case('variable_epicycle',{**CORR,'reference_deg':90},'epicycle_deg',72)
case('versine',dict(angle_deg=90,witness=W),'versine',3438)
case('vyatipata',PATA,'events.0.residual_deg',0)
case('weekday',dict(civil_days=8),'day_remainder_from_sunday',1)
case('weekday_start',dict(eastward_distance_yojana=1000,local_circumference_yojana=6000),'signed_offset_from_local_midnight_nadi',-10)
case('yuddha',dict(latitude_gap_arcmin=3,first_diameter_arcmin=2,second_diameter_arcmin=4,reading='RECEIVED_STRICT'),'half_sum_arcmin',3)
case('yugas',{},'kalpa_years',4320000000)

def literal(x):
    if isinstance(x,Q):return str(x)
    if isinstance(x,dict):return {k:literal(y) for k,y in x.items()}
    if isinstance(x,list):return [literal(y) for y in x]
    return x
def pathval(x,path):
    for k in path:x=x[int(k)] if isinstance(x,(list,tuple)) else x[k]
    return x
def steps():
    out=[]
    for ch in v.CHAPTERS:
        for f,g in v.GROUPS.items():
            if ch in g['chapters']:
                args,path,expected=C[f]
                out.append(dict(id=f'{ch}:{f}',chapter=ch,formula_id=f,operation=g['operations'][0],arguments=literal(args)))
    return out

class Accuracy08(unittest.TestCase):
    def test_every_group_all_chapters(self):
        self.assertEqual(set(C),set(v.GROUPS));self.assertEqual(len(C),125)
        z=v.engine_execute(steps())
        self.assertTrue(z['all_requested_chapters_executed']);self.assertEqual(z['executed_unique_groups'],125)
        self.assertEqual(len(z['chapters']),14)
        for r in z['steps']:
            f=r['formula_id'];_,path,expected=C[f]
            with self.subTest(step=r['id']):
                self.assertEqual(pathval(r['result'],path),expected)
                self.assertEqual(r['execution_status'],'EXECUTED_DECLARED_OPERATION')
    def test_cross_chapter_dependency_and_partial(self):
        st=[
            dict(id='mean',chapter=1,formula_id='F.mean_longitude',operation='mean_longitude',arguments=dict(body='SUN',elapsed_civil_days=0,origin_deg=0)),
            dict(id='lagna',chapter=3,formula_id='F.lagna',operation='lagna',arguments=dict(sun_deg={'$result':'mean','path':['mean_longitude_degrees']},elapsed_prana=1670,rising_prana=RISE)),
            dict(id='back',chapter=3,formula_id='F.time_from_lagna',operation='time_from_lagna',arguments=dict(sun_longitude_deg=0,lagna_deg={'$result':'lagna','path':['longitude_deg']},rising_prana=RISE))]
        z=v.engine_execute(st);self.assertFalse(z['all_requested_chapters_executed'])
        self.assertEqual(z['steps'][-1]['result']['elapsed_since_sunrise_prana'],1670)
        with self.assertRaises(ValueError):v.engine_execute(st[::-1])
        with self.assertRaises(ValueError):v.chapter_execute(2,st)
        with self.assertRaises(ValueError):v.engine_execute([{**st[0],'chapter':3}])
        with self.assertRaises(ValueError):v.engine_execute([{**st[0],'operation':'chapter_execute'}])
        with self.assertRaises(ValueError):v.engine_execute([{**st[0],'formula_id':[]}])
        with self.assertRaises(ValueError):v.engine_execute([{**st[0],'operation':[]}])
        self.assertEqual(v.chapter_manifest()['unique_formula_groups'],125)
        self.assertEqual(len(v.chapter_manifest(14)['chapters']),1)
    def test_native_solar_contact_residuals(self):
        z=v.tabular_solar_eclipse(**SOLAR)
        self.assertEqual(z['apparent_middle_day'],100)
        self.assertEqual(set(z['contacts']),{'external_first','external_last'})
        r=z['magnitude']['outer_radius_arcmin'];rate=790-60
        for side,name in [(-1,'external_first'),(1,'external_last')]:
            c=z['contacts'][name];h=c['latitude_half_ghatika'];x=c['offset_ghatika']
            # independent source equations V.13 / IV.12–13, V.8:
            b=Q(270)*s.jy(Q(793)*side*h/3600,W)/3438
            self.assertLess(abs((rate*h/60)**2+b*b-r*r),Q(1,10**6))
            L=4*s.jy(Q(60)*x/3600-360*x/60,W)/3438
            self.assertLessEqual(abs(x-(side*h-L)),Q(1,10**9))
        self.assertEqual(v.tabular_solar_eclipse(**{**SOLAR,'moon_deg':1})['status'],'UNKNOWN')
        self.assertEqual(v.tabular_solar_eclipse(**{**SOLAR,'node_deg':90})['status'],'NONE_AT_DECLARED_MIDDLE')
        self.assertEqual(v.tabular_solar_eclipse(**{**SOLAR,'reference_deg':90,'max_iterations':1})['status'],'UNKNOWN')
    def test_v7_unchanged_and_json(self):
        self.assertEqual(len(v.OPERATORS),145)
        self.assertTrue(all(v.OPERATORS[k] is fn for k,fn in old.OPERATORS.items()))
        z=run_accuracy_request(dict(mode='source_accuracy',profile=v.PROFILE,operation='chapter_execute',arguments=dict(chapter=1,steps=[x for x in steps() if x['chapter']==1])))
        self.assertTrue(z['result']['all_requested_chapters_executed'])
        json.dumps(z,allow_nan=False)
    def test_text_ledger(self):
        def read(n):
            with (ROOT/n).open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
        a=read('VERSE_ADJUDICATION_08.csv');b=read('TEXT_REVIEW_QUEUE_07.csv')
        self.assertEqual({x['verse_id'] for x in a},{x['verse_id'] for x in b});self.assertEqual(len(a),89)
        summary=json.loads((ROOT/'TEXT_ADJUDICATION_SUMMARY_08.json').read_text())
        self.assertEqual(len(read('TEXT_REVIEW_QUEUE_08.csv')),summary['open'])
        self.assertEqual(summary['open']+summary['resolved'],89)
        self.assertEqual(summary['critical_certified'],0)
        self.assertEqual(len(read('MASTER_VERSE_LEDGER.csv')),500)
        fs=read('MASTER_FORMULA_LEDGER.csv')
        self.assertEqual(len(fs),125)
        for f in fs:
            self.assertEqual(f.get('accuracy09_prior_binding',f['executable_binding']).split(';'),[v.PROFILE+':'+op for op in v.GROUPS[f['formula_id']]['operations']])
            self.assertEqual(f['astronomical_validation'],'NOT_CERTIFIED')
        self.assertTrue(all(c['chapter_certified']=='NO' for c in read('CHAPTER_STATUS.csv')))

if __name__=='__main__':unittest.main()
