"""SS06 tests cover the new procedures and deliberately unresolved gates."""
import csv,json,unittest
from pathlib import Path
from fractions import Fraction as Q
from ss_accuracy import ss_v6 as v,ss_v5 as old,ss_only as s
from ss_accuracy.api import run_accuracy_request
ROOT=Path(__file__).resolve().parents[1]/'research'/'ss-accuracy'
W='GRETIL_NUMBER_WORDS'
def read(name):
    with (ROOT/name).open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
class Accuracy06(unittest.TestCase):
    def test_armillary(self):
        z=v.armillary_construction(60,20,W)
        self.assertEqual(len(z['zodiac_day_circles']),12)
        self.assertEqual(len(z['junction_star_circles']),29)
        self.assertEqual(z['equator']['radius_angula']['lower'],60)
        self.assertEqual(z['north_pole_altitude_deg'],20)
        for ring in z['zodiac_day_circles']:
            self.assertEqual(ring['radius_angula']['radicand']+ring['signed_axis_offset_angula']**2,3600)
        self.assertEqual(z['other_circles']['SAPTARSI']['status'],'UNKNOWN')
    def test_clocks(self):
        z=v.clock_register(60)
        self.assertEqual(z['elapsed_ahoratra'],1)
        self.assertEqual(z['elapsed_prana'],21600)
        self.assertEqual(z['orifice_diameter'],'UNKNOWN')
        observation=dict(shadow_angula=5,hypotenuse_angula=13,colatitude_jya=3438,diurnal_radius_jya=3438,day_measure_jya=3438,side='WEST',witness=W)
        result=v.clock_register(1,clear_sun=True,shadow_observation=observation)
        self.assertEqual(result['shadow_observation_status'],'SOURCE_HOUR_ANGLE_COMPUTED')
        self.assertEqual(result['shadow_time'],s.OPERATORS['hour_angle_from_shadow'](**observation))
    def test_eclipse_colour(self):
        for f,phase,color in [(0,'INGRESS','NO_OBSCURATION'),('1/4','INGRESS','SMOKY'),('1/2','INGRESS','UNSPECIFIED'),
                              ('3/4','EGRESS','BLACK'),('4/5','EGRESS','DARK_COPPER'),(1,'MIDDLE','TAWNY')]:
            self.assertEqual(v.colour_rule('LUNAR',f,phase,reading='RANGANATHA')['source_colour'],color)
        self.assertEqual(v.colour_rule('SOLAR','1/5','MIDDLE',reading='RANGANATHA')['source_colour'],'BLACK')
    def test_gnomon_demo(self):
        z=v.gnomon_construction([3,4],[3,0],96,32,0)
        self.assertEqual(z['mirror_xy'],[[-3,-4],[-3,0]])
        self.assertEqual(z['staff_exposed_angula'],96)
        self.assertTrue(z['common_observer_exact'])
        self.assertEqual(z['rods'][0]['ray_length']['lower'],104)
        self.assertFalse(v.gnomon_construction([3,4],[3,0],0,32,0)['common_observer_exact'])
    def test_heliacal_rule(self):
        for rate,expected,threshold in [(-1,'SETTING',8),(30,'SETTING',None),(90,'RISING',10)]:
            z=v.heliacal_class('VENUS',60,rate,'WEST',reading='RANGANATHA_RELATIVE_SPEED')
            self.assertEqual((z['event'],z['threshold_time_degrees']),(expected,threshold))
        self.assertEqual(v.heliacal_class('VENUS',60,30,'EAST',reading='RECEIVED_NAMED_BRANCH')['status'],'UNKNOWN')
        self.assertEqual(v.heliacal_class('VENUS',60,60,'EAST',reading='RANGANATHA_RELATIVE_SPEED')['status'],'UNKNOWN')
    def test_motion_class(self):
        for rate,kind in [(-10,'RETROGRADE'),(0,'STATIONARY'),(1,'DIRECT'),(100,'DIRECT')]:
            z=v.motion_taxonomy(rate,10)
            self.assertEqual(z['direction'],kind)
            self.assertEqual(z['numeric_subclass'],'UNKNOWN')
            self.assertEqual(z['exact_ratio'],Q(rate,10))
            self.assertEqual(len(z['classes']),8)
    def test_pata(self):
        for witness in s.WITNESSES:
            z=v.pata_linear(0,30,0,180,0,60,780,-3,witness,branch_window_deg=60,secondary_equator_window_deg=5)
            self.assertGreaterEqual(len(z['events']),2)
            self.assertTrue(all(x['residual_deg']==0 for x in z['events']))
            self.assertEqual(len({x['offset_day'] for x in z['events']}),len(z['events']))
            self.assertTrue(all(0<x['offset_day']<=30 for x in z['events']))
            # Partition invariance, including an exact endpoint root and two
            # different source tables. No roots dropped by crossing a cell.
            a=v.pata_linear(0,15,0,180,0,60,780,-3,witness,branch_window_deg=60,secondary_equator_window_deg=5)
            b=v.pata_linear(15,30,0,180,0,60,780,-3,witness,branch_window_deg=60,secondary_equator_window_deg=5)
            self.assertEqual(z['events'],a['events']+b['events'])
        self.assertEqual(s.pata_duration(100,30,30,60,660)['half_nadi'],3)
    def test_vyatipata(self):
        z=v.pata_iterate(0,180,180,60,780,-3,W)
        self.assertEqual(z['status'],'CONVERGED')
        self.assertEqual(z['residual_deg'],0)
        self.assertEqual(v.pata_iterate(1,180,180,60,780,-3,W)['status'],'UNKNOWN')
        z=v.pata_iterate(20,160,25,60,780,-3,W,max_iterations=4)
        self.assertIn(z['status'],('CONVERGED','UNKNOWN'))
        self.assertLessEqual(len(z['trace']),4)
    def test_perceptible(self):
        self.assertEqual(v.perceptibility_rule('LUNAR',3,36,reading='RECEIVED_SANSKRIT',horizon_context='ORDINARY')['source_assertion'],'VISIBLE_AT_THRESHOLD')
        self.assertEqual(v.perceptibility_rule('LUNAR',3,36,reading='RANGANATHA',horizon_context='ORDINARY')['source_assertion'],'NOT_VISIBLE_AT_THRESHOLD')
        self.assertEqual(v.perceptibility_rule('SOLAR',3,30,reading='RANGANATHA',horizon_context='SUNRISE_OR_SUNSET')['source_assertion'],'VISIBLE_AT_THRESHOLD')
    def test_rohini_cart(self):
        for l,b,ans in [(47,-3,True),(46,-3,False),(47,-5,False),(47,-2,False)]:
            self.assertEqual(v.rohini_cart_rule(l,b,reading='RANGANATHA_POINT')['source_numeric_predicate'],ans)
        self.assertTrue(v.rohini_cart_rule('93/2',-3,reading='RECEIVED_ORDINAL_BIN')['source_numeric_predicate'])
    def test_star_catalogue(self):
        self.assertEqual(len(old.star_catalogue()['junction_stars']),28)
        a=[dict(id='a',diameter_arcmin=1),dict(id='b',diameter_arcmin=2)]
        self.assertEqual(v.star_identification('SATABHISA',a)['candidate_ids'],['b'])
        self.assertEqual(v.star_identification('SATABHISA',a,reading='RANGANATHA')['status'],'UNKNOWN')
        a[0]['diameter_arcmin']=2
        self.assertEqual(v.star_identification('SATABHISA',a)['status'],'UNKNOWN')
    def test_star_visibility(self):
        for context,res in [(None,'CONTEXT_UNESTABLISHED'),(True,'APPLIES_IN_DECLARED_READING')]:
            self.assertEqual(v.star_visibility_rule('SVATI',13,reading='RANGANATHA',observer_at_commentary_aksamana=context)['never_lost_rule'],res)
        self.assertEqual(v.star_visibility_rule('BHARANI',21,reading='RECEIVED_SANSKRIT')['threshold_class'],'AT')
    def test_yuddha(self):
        self.assertIn('ULLEKHA',v.yuddha_geometry(3,2,4,reading='RECEIVED_STRICT')['source_candidates'])
        self.assertIn('BHEDA',v.yuddha_geometry(2,2,4,reading='RECEIVED_STRICT')['source_candidates'])
        self.assertIsNone(v.yuddha_geometry(2,2,4,reading='RECEIVED_STRICT')['apasavya_manifest'])
        self.assertNotIn('APASAVYA',v.yuddha_geometry(60,2,4,reading='RECEIVED_STRICT')['source_candidates'])
        self.assertTrue(v.yuddha_geometry(60,2,4,reading='RANGANATHA_INCLUSIVE',one_small=True)['apasavya_manifest'])
        self.assertTrue(v.yuddha_geometry(61,2,4,reading='RANGANATHA_INCLUSIVE',both_large=True)['samagama_manifest'])
    def test_ledgers(self):
        f=read('MASTER_FORMULA_LEDGER.csv');g=read('SOURCE_GAP_RESOLUTION_06.csv')
        self.assertEqual(len(f),125);self.assertEqual(len(g),13)
        self.assertEqual({a['formula_id'] for a in g},{a['formula_id'] for a in f if a['accuracy06_prior_scope']=='TEXTUAL_CONSTRUCTION'})
        self.assertTrue(all(b.split(':')[-1] in v.OPERATORS for a in read('SS_ONLY_BINDING_AUDIT_06.csv') for b in a['executable_binding'].split(';')))
        rows=read('VERSE_ADJUDICATION_06.csv')
        self.assertEqual(len(rows),311);self.assertEqual(len({r['verse_id'] for r in rows}),311)
        self.assertEqual(len(read('MASTER_VERSE_LEDGER.csv')),500)
        self.assertEqual(len(read('TEXT_REVIEW_QUEUE_06.csv')),204)
        self.assertEqual(sum(r['edition_decision']=='NUMBERING_CORRECTED_EDITION_SCOPED' for r in rows),2)
        self.assertTrue(all(r['critical_status'].startswith('OPEN') for r in rows))
    def test_api(self):
        z=run_accuracy_request(dict(mode='source_accuracy',profile=v.PROFILE,operation='gnomon_construction',
            arguments=dict(first_shadow_xy=[3,4],second_shadow_xy=[3,0],signed_gap_arcmin=96,daylight_ghatika=32,unnata_ghatika=0)))
        self.assertEqual(z['result']['staff_exposed_angula'],{'numerator':96,'denominator':1})
        json.dumps(z,allow_nan=False)
if __name__=='__main__':unittest.main()
