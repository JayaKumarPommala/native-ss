"""SS three-layer geometry and lossless relative-longitude search gates."""
import copy
import json
import math
from pathlib import Path
import unittest
import numpy as np

from solver_v4 import run_request
from ss_accuracy.sky_geometry import (catalogue, polar_star, to_equatorial, coordinates,
                                      unit, separation, RADII)
from ss_accuracy.birth_time import clock_zone, parse_instant

ROOT=Path(__file__).resolve().parents[1]
EXAMPLE=ROOT/'examples/birth_workflow_complete_23_constraints.json'
VALUES=[('Sun',124.,.035),('Moon',3.,.035),
        ('Jupiter',359.,.05),('Saturn',40.,.05)]

def observed():
    return {"mode":"sky_geometry","profile":"SS_SKY_GEOMETRY_V1","zodiac":"tropical",
            "constraints":[{"kind":"longitude","body":b,"longitude_deg":l,"tolerance_deg":t}
                           for b,l,t in VALUES]}

class SkyGeometryTests(unittest.TestCase):
    def test_observed_geometry_wrap_and_no_missing_planet_inference(self):
        r=run_request(observed())
        self.assertEqual(r['status'],'GEOMETRY_READY_DATE_UNDETERMINED')
        self.assertEqual(r['adjacency']['tropical']['ordered_bodies'],['Moon','Saturn','Sun','Jupiter'])
        neighbors={x['body']:x for x in r['adjacency']['tropical']['neighbors']}
        self.assertAlmostEqual(neighbors['Moon']['preceding']['gap_deg'],4.)
        self.assertAlmostEqual(neighbors['Moon']['following']['gap_deg'],37.)
        self.assertEqual(set(r['unobserved_grahas']),{'Mercury','Venus','Mars','Rahu','Ketu'})
        self.assertAlmostEqual(r['sun_moon_elongation'][0]['moon_minus_sun_deg'],239.)
        self.assertEqual(r['sun_moon_elongation'][0]['possible_tithis'],[20])
        rays={x['body']:x for x in r['rays']}
        self.assertIsNone(rays['Moon']['unit_direction_xyz'])
        self.assertEqual(rays['Moon']['model_latitude_range_deg'],[-4.5,4.5])
        self.assertEqual(rays['Sun']['latitude_deg'],0)
        self.assertEqual(r['star_layer']['status'],'AYANA_UNRESOLVED_POLAR_CATALOGUE_ONLY')
        self.assertEqual(r['star_layer']['catalogue_size'],35)
        json.dumps(r,allow_nan=False)

    def test_ray_crosses_all_shells_at_same_direction(self):
        req=observed()
        req['constraints'].append({'kind':'ecliptic_latitude','body':'Moon','latitude_deg':-4.2,'tolerance_deg':.1})
        r=run_request(req)
        moon=next(x for x in r['rays'] if x['body']=='Moon')
        v=np.array(moon['unit_direction_xyz'])
        self.assertAlmostEqual(np.linalg.norm(v),1)
        for k,rad in RADII.items():
            np.testing.assert_allclose(moon['shell_intersections_xyz'][k],rad*v,atol=1e-14)

    def test_source_polar_coordinate_reconstruction(self):
        eps=23.9751819037
        for a in (-27,0,27):
            for row in catalogue():
                u,decl=polar_star(row,a,eps)
                if u is None:
                    self.assertGreater(abs(decl),90)
                    continue
                ra,dec=coordinates(to_equatorial(u,eps))
                base_ra,base_dec=coordinates(to_equatorial(unit(float(row['polar_longitude_deg'])+a,0),eps))
                self.assertAlmostEqual(float((ra-base_ra+180)%360-180),0,places=9)
                self.assertAlmostEqual(dec-base_dec,float(row['polar_latitude_deg']),places=9)

    def test_nearest_envelope_contains_sampled_true_nearest(self):
        r=run_request(observed())
        reports={x['body']:x for x in r['sun_moon_star_layer']}
        rng=np.random.default_rng(123)
        for body,l,t in VALUES[:2]:
            reported={s['name'] for s in reports[body]['source_star_candidates']['possible_nearest']}
            for _ in range(60):
                a=rng.uniform(-27,27);b=0 if body=='Sun' else rng.uniform(-4.5,4.5)
                u=unit(l+rng.uniform(-t,t),b)
                scores=[]
                for row in catalogue():
                    v,_=polar_star(row,a,r['obliquity_deg'])
                    if v is not None:scores.append((float(separation(u,v)),row['name']))
                self.assertIn(min(scores)[1],reported)

    def test_known_ayana_star_shell_frame(self):
        req=observed();req['zodiac']='nirayana';req['ayana_deg']=13.2
        r=run_request(req)
        sun=r['sun_moon_star_layer'][0]
        for s in sun['source_star_candidates']['nearest_center_rays']:
            self.assertEqual(s['shell_frame'],'nirayana')
            u=unit(s['nirayana_longitude_deg'],s['ecliptic_latitude_deg'])
            np.testing.assert_allclose(s['star_shell_xyz'],3*u,atol=1e-12)
            dist=float(separation(unit(VALUES[0][1],0),u))
            self.assertAlmostEqual(dist,s['angular_separation_deg'],places=9)
        self.assertEqual(len(r['star_layer']['resolved_directions_by_frame']['nirayana']),35)

    def test_geometry_enabled_preserves_synthetic_birth(self):
        req=json.loads(EXAMPLE.read_text())
        plain=run_request(copy.deepcopy(req))
        req['geometry']={'nearest_count':3}
        r=run_request(req)
        self.assertEqual(plain['status'],r['status'])
        self.assertEqual(r['status'],'FEASIBLE_UNIQUE_WINDOW')
        self.assertTrue(r['search_complete'])
        self.assertEqual(r['candidate_window_count'],1)
        self.assertEqual(r['results'][0]['representative_native_day'],plain['results'][0]['representative_native_day'])
        self.assertEqual(r['results'][0]['grahas'],plain['results'][0]['grahas'])
        self.assertEqual(len(r['results'][0]['constraints']),23)
        self.assertGreater(r['diagnostics']['geometry_prefilter']['derived_constraints'],0)
        self.assertEqual(r['observed_geometry']['scope'],'OBSERVED_BEFORE_DATE_SEARCH')
        self.assertEqual(len(r['results'][0]['sky_geometry']['rays']),9)
        self.assertEqual(r['results'][0]['sky_geometry']['unobserved_grahas'],[])
        json.dumps(r,allow_nan=False)

    def test_no_match_remains_no_match_after_prefilter(self):
        from native_model import EPS
        req={'mode':'birth_workflow','zodiac':'tropical','witness':'GRETIL_NUMBER_WORDS',
             'ayana_sign':-1,'search_window':{'start_year':-4999,'end_year':2026},
             'location':{'latitude_deg':0,'longitude_deg':75.78,'timezone':'UTC'},
             'obliquity_deg':math.degrees(EPS),'constraints':observed()['constraints'],
             'solver':{'max_nodes':3000000,'resolution_seconds':1},'geometry':True}
        for sign in (-1,1):
            req['ayana_sign']=sign
            r=run_request(req)
            self.assertEqual(r['status'],'NO_MATCH_WITHIN_MODEL')
            self.assertTrue(r['search_complete'])
            self.assertEqual(r['candidate_window_count'],0)
            self.assertEqual(len(r['observed_geometry']['rays']),4)
            self.assertEqual(r['diagnostics']['geometry_prefilter']['derived_constraints'],5)

    def test_overlap_and_mixed_frame_dont_invent_adjacency(self):
        req=observed();req['constraints'][1]['longitude_deg']=359.02
        req['constraints'][2]['frame']='tropical'
        req['constraints'][3]['frame']='nirayana'
        r=run_request(req)
        self.assertTrue(r['adjacency']['tropical']['center_order_only'])
        self.assertIn(['Jupiter','Moon'],r['adjacency']['tropical']['possibly_overlapping_bands'])
        self.assertEqual(r['adjacency']['nirayana']['ordered_bodies'],['Saturn'])
        self.assertIsNone(r['adjacency']['nirayana']['neighbors'][0]['preceding'])

    def test_sector_observations_remain_bands(self):
        r=run_request({"mode":"sky_geometry","constraints":[
            {"kind":"rasi","body":"Sun","name":"SIMHA"},
            {"kind":"nakshatra","body":"Moon","name":"ROHINI","pada":2}]})
        rays={x["body"]:x for x in r["rays"]}
        self.assertEqual(rays["Sun"]["longitude_basis"],"INPUT_SECTOR")
        self.assertEqual(rays["Sun"]["longitude_half_width_deg"],15.)
        self.assertAlmostEqual(rays["Moon"]["longitude_half_width_deg"],360/216)
        self.assertEqual(rays["Moon"]["direction_status"],"LONGITUDE_FAN")

    def test_invalid_geometry_input(self):
        req=observed();req['ayana_deg']=45
        with self.assertRaises(ValueError):run_request(req)
        req=observed();req['constraints'][0]['body']='Neptune'
        with self.assertRaises(ValueError):run_request(req)
        req=observed();req['constraints'][0]['longitude_deg']=361
        with self.assertRaises(ValueError):run_request(req)
