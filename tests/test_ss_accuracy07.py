"""Exact source-derived procedures and explicit remaining certification gates."""
import csv,json,unittest
from pathlib import Path
from fractions import Fraction as Q
from ss_accuracy import ss_v7 as v,ss_v6 as old,exact as e,ss_only as s
from ss_accuracy.api import run_accuracy_request
ROOT=Path(__file__).resolve().parents[1]/'research'/'ss-accuracy'
def read(name):
    with (ROOT/name).open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
class Accuracy07(unittest.TestCase):
    def test_motion_class(self):
        for x,d,label in [(-5,1,'VAKRĀ'),(-5,-1,'ATIVAKRĀ'),(0,1,'VIKALĀ'),(5,-1,'MANDATARĀ'),
                          (5,1,'MANDĀ'),(10,0,'SAMĀ'),(15,-1,'ŚĪGHRĀ'),(15,1,'ŚĪGHRATARĀ')]:
            with self.subTest(label=label):
                z=v.motion_classification(x,10,motion_trend_arcmin_day2=d)
                self.assertEqual(z['source_class'],label)
                self.assertEqual(z['ratio_to_mean'],Q(x,10))
        for x in (-5,5,15):
            self.assertIsNone(v.motion_classification(x,10,motion_trend_arcmin_day2=0)['source_class'])
            self.assertEqual(len(v.motion_classification(x,10)['candidates']),2)
        self.assertIsNone(v.motion_classification(0,10)['source_class'])
        self.assertEqual(v.motion_classification(0,10,at_direction_change=True)['source_class'],'VIKALĀ')
        with self.assertRaises(ValueError):v.motion_classification(5,10,at_direction_change=True)
        with self.assertRaises(ValueError):v.motion_classification(5,0)
        z=v.motion_from_samples(-9,-6,-2,10,previous_interval_days=1,next_interval_days=2)
        self.assertEqual(z['source_class'],'VAKRĀ')
        self.assertEqual(z['signed_motion_trend_arcmin_day2'],Q(8,3))
        self.assertFalse(z['instantaneous_derivative_certified'])
        self.assertIsNone(v.motion_from_samples(4,5,4,10,previous_interval_days=1,next_interval_days=1)['source_class'])
        self.assertEqual(v.motion_from_samples(-1,0,1,10,previous_interval_days=1,next_interval_days=1)['source_class'],'VIKALĀ')
        args=dict(prior_retrograde_start_deg=365,prior_retrograde_end_deg=350)
        self.assertTrue(v.paramesvara_motion_context(2,longitude_unwrapped_deg=361,**args)['anuvakra'])
        self.assertFalse(v.paramesvara_motion_context(-2,longitude_unwrapped_deg=361,**args)['anuvakra'])
        self.assertIsNone(v.paramesvara_motion_context(2)['numerical_cutoff'])
    def test_clocks(self):
        z=v.kapalaka_calibration(60)
        self.assertEqual(z['elapsed_nadi'],60);self.assertEqual(z['elapsed_prana'],21600)
        self.assertEqual(z['elapsed_mean_civil_days'],Q(e.CIVIL,e.SIDEREAL))
        self.assertEqual(z['vessel']['mass_pala'],10);self.assertEqual(z['vessel']['height_angula'],6)
        self.assertEqual(z['vessel']['mouth_diameter_angula'],12);self.assertEqual(z['vessel']['capacity_water_mass_pala'],60)
        self.assertEqual(z['calibration_pin']['mass_masa'],Q(10,3));self.assertEqual(z['calibration_pin']['length_angula'],4)
        self.assertIsNone(z['orifice_diameter_angula'])
        self.assertIsNone(v.kapalaka_calibration(60,day_basis='RECEIVED_AHORATRA_UNSPECIFIED')['elapsed_mean_civil_days'])
        z=v.clock_instrument_model(30,elapsed_nadi_fraction='1/2',peacock_release_count=15)
        self.assertEqual(z['elapsed_nadi'],Q(61,2));self.assertEqual(z['elapsed_ahoratra'],Q(61,120))
        self.assertEqual(z['peacock_marker_state']['remaining'],45)
        self.assertEqual(z['physical_device_accuracy'],'NOT_CERTIFIED')
        with self.assertRaises(ValueError):v.kapalaka_calibration(1,elapsed_nadi_fraction=1)
        with self.assertRaises(ValueError):v.clock_instrument_model(1,peacock_release_count=61)
    def test_armillary(self):
        for w in s.WITNESSES:
            z=v.armillary_assembly(20,w,axis_projection_angula=2,earth_radius_angula=1,
                other_star_declinations={'BRAHMA':40},planetary_nodes={'MOON':{'node_deg':355,'inclination_deg':5}},elapsed_naksatra_nadi=15)
            self.assertEqual(z['scale_circumference_angula'],360)
            self.assertEqual(z['meru_axis']['total_length_angula'],Q(593,5))
            self.assertEqual(len(z['unique_zodiac_parallel_circles']),7)
            self.assertEqual(len(z['star_day_circles']),35)
            self.assertEqual(sorted(l for ring in z['unique_zodiac_parallel_circles'] for l in ring['zodiac_boundary_longitudes_deg']),list(range(0,360,30)))
            for ring in z['unique_zodiac_parallel_circles']:
                self.assertEqual(ring['axis_offset_angula']**2+ring['radius_angula']['radicand'],z['scale_radius_angula']**2)
            self.assertEqual(z['planetary_paths']['MOON']['descending_node_deg'],175)
            self.assertEqual(z['extra_star_day_circles']['BRAHMA']['declination_deg'],40)
            self.assertEqual(z['drive']['westward_rotation_deg'],270)
            self.assertEqual(v.armillary_assembly(20,w,elapsed_naksatra_nadi=60)['drive']['westward_rotation_deg'],0)
            self.assertIsNone(v.armillary_assembly(20,w)['meru_axis']['total_length_angula'])
            self.assertEqual(z['drive']['hydraulic_or_other_mechanical_calibration'],'NOT_SPECIFIED')
    def test_ledger(self):
        f=read('SS_ONLY_BINDING_AUDIT_07.csv');g=read('SOURCE_GAP_RESOLUTION_07.csv')
        self.assertEqual(len(f),125);self.assertEqual(len(g),3)
        self.assertEqual({x['formula_id'] for x in g},{x['formula_id'] for x in f if x['accuracy07_prior_scope']=='TEXTUAL_CONSTRUCTION'})
        self.assertEqual(sum(x['present_scope']=='EXACT_DECLARED_ARITHMETIC' for x in f),78)
        self.assertEqual(sum(x['present_scope']=='DECLARED_PROCEDURE' for x in f),47)
        self.assertTrue(all(b.startswith(v.PROFILE+':') and b.split(':')[-1] in v.OPERATORS for x in f for b in x['executable_binding'].split(';')))
        self.assertEqual(len(v.OPERATORS),141);self.assertTrue(all(v.OPERATORS[k] is old.OPERATORS[k] for k in old.OPERATORS))
        rows=read('VERSE_ADJUDICATION_07.csv');queue=read('TEXT_REVIEW_QUEUE_07.csv');summary=json.loads((ROOT/'TEXT_ADJUDICATION_SUMMARY_07.json').read_text())
        self.assertEqual(len(rows),204);self.assertEqual(len({x['verse_id'] for x in rows}),204)
        self.assertEqual({x['verse_id'] for x in rows},{x['verse_id'] for x in read('TEXT_REVIEW_QUEUE_06.csv')})
        self.assertEqual(len(queue),summary['edition_reading_records_open'])
        self.assertEqual(len(rows)-len(queue),summary['edition_reading_records_resolved'])
        self.assertEqual(len(read('MASTER_VERSE_LEDGER.csv')),500)
        self.assertEqual(summary['critical_authentication_completed'],0)
    def test_api(self):
        z=run_accuracy_request(dict(mode='source_accuracy',profile=v.PROFILE,operation='motion_classification',
            arguments=dict(motion_arcmin_day=-5,mean_motion_arcmin_day=10,motion_trend_arcmin_day2=1)))
        self.assertEqual(z['result']['source_class'],'VAKRĀ');json.dumps(z,allow_nan=False)
if __name__=='__main__':unittest.main()
