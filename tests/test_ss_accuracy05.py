"""One named assertion per outstanding SS-ACCURACY-04 formula group.
Each computes declared-input source procedure; not a claim of historical sky accuracy.
"""
import csv,json,unittest
from pathlib import Path
from fractions import Fraction as Q
from ss_accuracy import ss_v5 as v,ss_only as s
from ss_accuracy.api import run_accuracy_request
from ss_accuracy import r94_workflows as r
from ss_recovered import ss_source_projection_rules as x
W='RANGANATHA_RECURRENCE'
ROOT=Path(__file__).resolve().parents[1]
def op(name,**args):return v.OPERATORS[name](**args)
def hel(body='MARS',rate=30):return s.heliacal(body,0,20,20,60,rate,s.LANKA,horizon='WEST',reference='SUNSET')
def lunar():return v.tabular_lunar_eclipse(100,0,180,180,60,790,-3,W)
def solar():return r.eclipse_pipeline('2460762.5','2460766.5',r.AXIS,{'latitude':0,'longitude':0,'model':'SS_NOMINAL'},kind='solar',variant='NONAGESIMAL_GEOMETRIC')['source_result']
def state():return s.planet_state(123,'MARS',W,motion_radius='TRIJYA')
def path():return v.projection_path([-3,4],[0,5],[3,4],obscuration_digits=2,eclipsed_diameter_digits=6,eclipsing_diameter_digits=8)
CASES={
'armillary':lambda:len(v.armillary(12,W)['day_circles'])==12,
'ayana_season':lambda:op('ayana_season',solar_deg=270)['ayana']=='UTTARAYANA',
'cities':lambda:op('cities',subsolar_city='YAMAKOTI')['city_events']['LANKA']=='SUNRISE',
'clocks':lambda:v.clocks(60)['elapsed_day_night']==1 and v.clocks(1)['vessel_calibration']=='UNKNOWN',
'conjunction':lambda:s.conjunction(359,1,120,60)['signed_days']==2,
'contacts':lambda:all(c['status']=='BRACKETED' and c['inside_residual']<=0<=c['outside_residual'] and c['day_upper']-c['day_lower']<=Q(1,60*10**9) for c in lunar()['contacts'].values()),
'correction_sequence':lambda:set(state()['stages'])>={'first_sighra','first_manda','third_manda','fourth_sighra'},
'crescent':lambda:op('crescent',signed_base_digits=0,moon_diameter_digits=12,portion_width_digits=6,phase='WAXING')['internal_edge']['kind']=='STRAIGHT_LINE',
'digits':lambda:v.projection_digits(30,15,[32])['measures_angula']==[8] and v.projection_digits(30,0,[30])['measures_angula']==[10],
'directions':lambda:s.directions([-3,4],[3,4])['east_vector']==[6,0],
'eclipse_colour':lambda:v.eclipse_colour('LUNAR','4/5','EGRESS',reading='RANGANATHA')['source_colour']=='DARK_COPPER' and v.eclipse_colour('LUNAR','3/5','EGRESS',reading='RANGANATHA')['source_colour']=='BLACK',
'eclipse_condition':lambda:v.tabular_lunar_eclipse(0,0,179,180,60,790,-3,W)['status']=='UNKNOWN' and lunar()['magnitude']['classification']=='TOTAL',
'eclipse_magnitude':lambda:v.eclipse_magnitude(32,80,56)['classification']=='TANGENT' and v.eclipse_magnitude(32,80,24)['classification']=='TOTAL',
'gnomon':lambda:s.gnomon(5)['hypotenuse_angula_approx']==13,
'gnomon_demo':lambda:op('gnomon_demo',altitude_jya=Q(4*3438,5),zenith_distance_jya=Q(3*3438,5))['shadow_hasta']==3,
'grasa_at':lambda:v.eclipse_at_offset(30,80,3,720,'1/3')['separation_arcmin']['lower']==5,
'half_duration':lambda:v.eclipse_half_duration(6,4,3,60)['external']['half_ghatika']['lower']==4,
'heliacal_days':lambda:hel()['source_linear_days'] is not None,
'heliacal_kalamsa':lambda:hel()['time_degrees']==Q(20*1670,1800),
'heliacal_rule':lambda:hel('VENUS',100)['event']=='RISING',
'horn':lambda:s.horn(5,5,0,12,W)['hypotenuse_squared_angula']==144,
'jupiter_year':lambda:op('jupiter_heliacal_year',event_day_moon_nakshatra='KRTTIKA',event='SETTING')['year_name']=='KARTTIKA',
'kalamsa':lambda:hel()['threshold_time_degrees']==17,
'lambana':lambda:v.parallax_tabular(90,0,0,720,W,latitude_rule='MEAN_MOTION')['lambana_ghatika_lower']==4,
'latitude_from_shadow':lambda:s.latitude_from_shadow(0,W)['latitude_deg_approx']==0,
'lunar_eclipse':lambda:lunar()['status']=='SOURCE_CONTACT_BRACKETS',
'mean_from_true':lambda:abs(s.mean_from_true(80,78,W)['residual_deg'])<Q(1,10**19),
'meeting_kind':lambda:op('meeting_kind',first='MOON',second='JUPITER')['source_kind']=='MEETING',
'moon_rise_set':lambda:s.moon_rise_set(0,40,60,780,s.LANKA,phase='WAXING')['event']=='MOONSET',
'motion_class':lambda:len(s.motion_classes(-1)['classes'])==8 and s.motion_classes(-1)['specific_class'] is None,
'nati':lambda:v.parallax_tabular(0,0,70,720,W,latitude_rule='DIVIDE_70')['avanati_arcmin']==1,
'noon_shadow':lambda:s.noon_shadow(20,20,W)['shadow_direction']=='NONE',
'overhead_sun':lambda:op('overhead_sun',earth_circumference_yojana=5400,declination_deg=24,max_declination_deg=24)['polar_circle_distance_yojana']==990,
'parallax_full':lambda:v.parallax_tabular(90,0,3438,720,W,latitude_rule='MEAN_MOTION')['avanati_arcmin']==48 and v.parallax_tabular(90,0,3438,720,W,latitude_rule='MEAN_MOTION')['lambana_ghatika_upper']==0,
'pata':lambda:s.pata_duration(100,30,30,60,660)['half_nadi']==3,
'perceptible':lambda:v.historical_perceptibility('LUNAR',3,36,reading='RECEIVED_SANSKRIT')['source_assertion']=='VISIBLE_AT_THRESHOLD' and v.historical_perceptibility('LUNAR',3,36,reading='RANGANATHA')['source_assertion']=='NOT_VISIBLE_AT_THRESHOLD',
'phase_on_path':lambda:path()['intersection_status']=='CONCENTRIC_UNDERDETERMINED',
'polar_day':lambda:v.polar_day(80,20,W)['day_prana']==21600 and v.polar_day(-80,20,W)['day_prana']==0,
'projection':lambda:path()['radius']['lower']==5 and x.contact_projection('solar','ingress',0,0,30,44)['distance']==37,
'rohini_cart':lambda:v.rohini(47,-3,reading='RANGANATHA_POINT')['source_numeric_predicate'] and not v.rohini(47,-6,reading='RANGANATHA_POINT')['source_numeric_predicate'],
'shadow_from_altitude':lambda:s.shadow_from_altitude(3438)['shadow_angula_approx']==0,
'shadow_tip':lambda:s.shadow_tip(5,3,0,'AFTERNOON')['east_angula_approx']==4,
'sighra':lambda:s.correction('MARS','SIGHRA',0,0,W)['equation_deg']==0,
'solar_eclipse':lambda:solar()['status']=='COMPUTED' and len(solar()['events'])==1,
'star_catalogue':lambda:len(v.star_catalogue()['junction_stars'])==28 and all(a['junction_star_description'] for a in v.star_catalogue()['junction_stars']),
'star_conjunction':lambda:s.star_conjunction(10,11,-60)['event']=='PAST',
'star_visibility':lambda:hel('SVATI',0)['text_says_never_lost'] and hel('SVATI',0)['actual_visibility']=='UNKNOWN',
'sun_from_shadow':lambda:op('sun_from_shadow',latitude_deg=20,zenith_distance_deg=20,shadow_direction='NORTH',max_declination_jya=1397,quadrant=2,witness=W)['longitude_deg']==180,
'time_for_grasa':lambda:v.time_for_grasa(6,4,3,60,0)['offset_ghatika']['lower']==4,
'true_motion':lambda:state()['traditional_motion_arcmin_day']!=0,
'valana':lambda:v.valana_tabular(0,0,90,W)['valana_signed_angula']==0,
'vyatipata':lambda:s.pata_duration(100,30,30,60,660)['end_day']==Q(2001,20),
'yuddha':lambda:op('yuddha',separation_deg='1/2',touching=True,division=False,mingling_rays=False,one_faint=True)['candidate_source_classifications']==['ULLEKHA','APASAVYA'],
}
class Accuracy05(unittest.TestCase):
    def test_all_53_groups(self):
        with (ROOT/'research/ss-accuracy/MASTER_FORMULA_LEDGER.csv').open(encoding='utf-8-sig') as f:
            rows=list(csv.DictReader(f))
        previous={z['formula_id'][2:] for z in rows if z['accuracy04_prior_scope']=='PARTIAL_EXECUTABLE_BINDING'}
        # Accuracy-04 prior scope refers to accuracy-03; use the frozen 04 result
        # field added to this ledger by the 05 updater when available.
        if 'accuracy05_prior_scope' in rows[0]:
            previous={z['formula_id'][2:] for z in rows if z['accuracy05_prior_scope']=='PARTIAL_EXECUTABLE_BINDING'}
        else:
            previous={z['formula_id'][2:] for z in rows if z['present_scope']=='PARTIAL_EXECUTABLE_BINDING'}
        self.assertEqual(set(CASES),previous);self.assertEqual(len(CASES),53)
        for key,case in CASES.items():
            with self.subTest(formula=key):
                self.assertTrue(case())
    def test_radicals(self):
        for a in (Q(0),Q(9,49),Q(2),Q(1,10**200),Q(10**150)+1):
            z=v.radical(a)
            self.assertLessEqual(z['lower']**2,a);self.assertGreaterEqual(z['upper']**2,a)
            self.assertLessEqual(z['upper']-z['lower'],Q(1,10**60))
    def test_api(self):
        obj=run_accuracy_request(dict(mode='source_accuracy',profile=v.PROFILE,operation='projection_digits',arguments=dict(daylight_ghatika=30,unnata_ghatika=15,measures_arcmin=[32])))
        self.assertEqual(obj['result']['measures_angula'],[{'numerator':8,'denominator':1}])
        json.dumps(obj,allow_nan=False)
    def test_exact_circumcircle_nonconcentric(self):
        p=v.projection_path([0,0],[2,0],[2,2],obscuration_digits=1,eclipsed_diameter_digits=2,eclipsing_diameter_digits=2)
        self.assertEqual(p['center'],[1,1]);self.assertEqual(p['intersection_status'],'TWO_CANDIDATES')
        self.assertEqual(p['perpendicular_multiplier']['radicand'],Q(7,16))
        self.assertEqual(v.projection_path([0,0],[1,1],[2,2])['status'],'UNKNOWN')
    def test_source_audit(self):
        with (ROOT/'research/ss-accuracy/VERSE_AUTHENTICATION_05.csv').open(encoding='utf-8-sig') as f:rows=list(csv.DictReader(f))
        self.assertEqual(len(rows),500)
        self.assertEqual(len({r['verse_id'] for r in rows}),500)
        self.assertTrue(all(r['gretil_digest_verified']=='YES' and r['critical_status']=='OPEN' for r in rows))
if __name__=='__main__':unittest.main()
