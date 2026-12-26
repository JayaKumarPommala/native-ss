import copy
from fractions import Fraction
import json
import unittest
from pathlib import Path
import numpy as np
from native_model import wrap
from solver_v4 import run_request
from ss_accuracy import ss_only
from ss_accuracy.birth_calendar import jdn, gregorian, year_range, label, EPOCH_JD, REFERENCE_LONGITUDE_DEG
from ss_accuracy.birth_workflow import (Config, Evaluator, BODIES, PROFILE, SIGN_NAMES, NAKS,
    WitnessNative, bounds, run_birth_workflow, passes, source_replay)

ROOT=Path(__file__).resolve().parents[1]
EXAMPLE=json.loads((ROOT/'examples/birth_workflow_request.json').read_text())
TARGET=jdn(-1199,8,19)-.5+(4+37/60)/24-82.5/360-EPOCH_JD

def request(constraints,start=TARGET-2,end=TARGET+2,**kw):
    req={'mode':'birth_workflow','search_window':{'start_native_day':start,'end_native_day':end},
         'location':{'latitude_deg':25.3,'longitude_deg':82.5},'obliquity_deg':24.,
         'constraints':constraints,'solver':{'resolution_seconds':1,'max_results':10}}
    req.update(kw)
    return req

class BirthWorkflowTests(unittest.TestCase):
    def test_calendar_round_trip_bce_and_leap(self):
        for y,m,d in [(-9999,3,1),(-3101,2,18),(-1200,2,29),(0,2,29),(1,1,1),(1900,3,1),(2000,2,29),(2026,12,26)]:
            self.assertEqual(gregorian(jdn(y,m,d)),(y,m,d))
        a,b=year_range(0,0,0)
        self.assertEqual((b-a),366)
        self.assertEqual(label(a)['era'],'BCE');self.assertEqual(label(a)['year'],1)
        self.assertEqual(label(0,REFERENCE_LONGITUDE_DEG/360)['time'],'00:00:00')
    def test_witness_vector_exact_source_replay(self):
        for w in ('GRETIL_NUMBER_WORDS','RANGANATHA_RECURRENCE'):
            for sign in (-1,1):
                cfg=Config(request([{'kind':'tithi','number':1}],witness=w,ayana_sign=sign))
                for t in (-250000.123,0.,1872000.37,4000000.999):
                    ev,d=source_replay(cfg,t)
                    self.assertLess(d,1e-7)
                    self.assertEqual(len([ev.lon(b) for b in BODIES]),9)
    def test_derivative_bounds_sampled_both_witnesses(self):
        rng=np.random.default_rng(54321);t=rng.uniform(-2e6,3e6,2048);h=.0001
        for w in ('GRETIL_NUMBER_WORDS','RANGANATHA_RECURRENCE'):
            m=WitnessNative(w,-1);l,b,c=bounds(m)
            cfg=Config(request([{'kind':'tithi','number':1}],witness=w))
            a,z=Evaluator(cfg,t),Evaluator(cfg,t+h)
            for k in BODIES:
                self.assertLessEqual(np.max(abs(wrap(z.lon(k)-a.lon(k))))/h,l[k]+1e-5)
                self.assertLessEqual(np.max(abs(z.latitude(k)-a.latitude(k)))/h,b[k]+1e-5)
                if k in c:self.assertLessEqual(np.max(abs(wrap(z.commutation(k)-a.commutation(k))))/h,c[k]+1e-5)
    def test_hidden_bce_full_search(self):
        result=run_request(copy.deepcopy(EXAMPLE))
        self.assertEqual(result['status'],'FEASIBLE_UNIQUE_WINDOW')
        self.assertTrue(result['search_complete'])
        self.assertEqual(result['candidate_window_count'],1)
        c=result['results'][0];self.assertTrue(c['all_constraints_match_at_representative'])
        self.assertTrue(any(x['start_native_day']<=TARGET<=x['end_native_day'] for x in c['confirmed_intervals']))
        self.assertAlmostEqual(c['representative_native_day'],TARGET,delta=2/86400)
        self.assertEqual(c['birth_local']['year'],1200);self.assertEqual(c['birth_local']['era'],'BCE')
        self.assertLess(c['source_replay_max_difference_arcsec'],.00036)
        self.assertLess(c['candidate_window']['duration_seconds'],100)
        json.dumps(result,allow_nan=False)
    def test_sector_only_partial_and_pagination(self):
        cfg=Config(request([{'kind':'tithi','number':1}]))
        ev,_=source_replay(cfg,TARGET)
        s,m=ev.lon('Sun')[0],ev.lon('Moon')[0]
        req=request([{'kind':'rasi','body':'Sun','name':SIGN_NAMES[int(s/30)]},
                     {'kind':'nakshatra','body':'Moon','name':NAKS[int(m/(360/27))]},
                     {'kind':'tithi','number':int((m-s)%360/12)+1},
                     {'kind':'local_time','hour':4+37/60,'tolerance_minutes':20}],
                    TARGET-365*4,TARGET+365*4,solver={'resolution_seconds':60,'max_results':1})
        r=run_request(req);self.assertTrue(r['search_complete']);self.assertEqual(r['status'],'MULTIPLE_CANDIDATE_WINDOWS')
        self.assertGreater(r['confirmed_window_count'],1)
        req['solver']['max_results']=100
        all_r=run_request(req)
        self.assertTrue(any(c['candidate_window']['start_native_day']<=TARGET<=c['candidate_window']['end_native_day'] for c in all_r['results']))
        req['solver'].update(max_results=1,result_offset=1)
        self.assertEqual(run_request(req)['results'][0]['representative_native_day'],all_r['results'][1]['representative_native_day'])
    def test_wrapping_endpoint(self):
        cfg=Config(request([{'kind':'tithi','number':1}]))
        value=float(Evaluator(cfg,[TARGET]).lon('Moon')[0])
        r=run_request(request([{'kind':'longitude','body':'Moon','longitude_deg':value,'tolerance_deg':.001}],TARGET,TARGET+.02))
        self.assertEqual(r['status'],'FEASIBLE_UNIQUE_WINDOW')
        self.assertEqual(r['results'][0]['candidate_window']['start_native_day'],TARGET)
        # Direct circular check across 360, independent of the date search.
        c=Config(request([{'kind':'longitude','body':'Moon','longitude_deg':359.99,'tolerance_deg':.02}])).constraints[0]
        self.assertTrue(passes(c,.005))
    def test_no_match_and_budget(self):
        c=[{'kind':'longitude','body':'Sun','longitude_deg':0,'tolerance_deg':.01},
           {'kind':'longitude','body':'Sun','longitude_deg':180,'tolerance_deg':.01}]
        r=run_request(request(c));self.assertEqual(r['status'],'NO_MATCH_WITHIN_MODEL')
        req=request([{'kind':'tithi','number':1}],0,1000,solver={'max_nodes':1})
        r=run_request(req);self.assertEqual(r['status'],'SEARCH_BUDGET_EXHAUSTED')
        self.assertFalse(r['search_complete']);self.assertGreater(r['budget_unscreened_days'],0)
    def test_geometry_independent_cardinals(self):
        req=request([{'kind':'altitude','body':'Sun','altitude_deg':0,'tolerance_deg':1}],
                    location={'latitude_deg':0,'longitude_deg':75.78})
        cfg=Config(req);ev=Evaluator(cfg,[0,0,0]);ev._theta=np.array([0.,90.,180.])
        np.testing.assert_allclose(ev.altitude(np.zeros(3),np.zeros(3)),[90,0,-90],atol=1e-12)
        self.assertAlmostEqual(ev.asc()[0],90)
        self.assertFalse(run_request(request([{'kind':'longitude','body':'Sun','longitude_deg':0,'tolerance_deg':180}]))['model']['obliquity_is_epoch_constraint'])
    def test_validation_and_star_scope(self):
        invalid=[request([{'kind':'longitude','body':'Uranus','longitude_deg':0,'tolerance_deg':1}]),
                 request([{'kind':'star_conjunction','body':'Moon','star':'Rohini','tolerance_deg':1}]),
                 request([{'kind':'longitude','body':'Ascendant','longitude_deg':10,'tolerance_deg':1}],location={'latitude_deg':80,'longitude_deg':0}),
                 request([{'kind':'tithi','number':31}]),
                 request([{'kind':'tithi','number':1}],stars=[{'name':'ROHINI','coordinate_mode':'SOURCE_POLAR_LONGITUDE_PROXY'}]),
                 request([{'kind':'star_separation','body':'Moon','star':'Rohini','separation_deg':0,'tolerance_deg':1}],stars=[{'name':'Rohini','coordinate_mode':'SOURCE_POLAR_LONGITUDE_PROXY'}])]
        for r in invalid:
            with self.subTest(r=r):
                with self.assertRaises(ValueError):run_request(r)
        cfg=Config(request([{'kind':'star_conjunction','body':'Moon','star':'Rohiṇī','tolerance_deg':1}],stars=[{'name':'Rohini','coordinate_mode':'SOURCE_POLAR_LONGITUDE_PROXY'}]))
        self.assertEqual(cfg.stars['ROHINI'].mode,'SOURCE_POLAR_LONGITUDE_PROXY')
    def test_all_constraint_types_and_frame(self):
        a=[{'kind':'longitude','body':'Ascendant','longitude_deg':1,'tolerance_deg':180},
           {'kind':'rasi','body':'Sun','name':'Virgo'},{'kind':'nakshatra','body':'Moon','name':'Aśvinī','pada':1},
           {'kind':'tithi','number':1},{'kind':'karana','number':1},{'kind':'yoga','number':1},
           {'kind':'relative_longitude','first':'Sun','second':'Moon','difference_deg':0,'tolerance_deg':180},
           {'kind':'ecliptic_latitude','body':'Moon','latitude_deg':0,'tolerance_deg':90},
           {'kind':'star_conjunction','body':'Moon','star':'S','tolerance_deg':180},
           {'kind':'star_separation','body':'Moon','star':'S','separation_deg':90,'tolerance_deg':90},
           {'kind':'altitude','body':'Sun','altitude_deg':0,'tolerance_deg':90},
           {'kind':'star_altitude','star':'S','altitude_deg':0,'tolerance_deg':90},
           {'kind':'local_time','hour':4.5,'tolerance_minutes':720},
           {'kind':'commutation_motion','body':'Mars','state':'DIRECT'}]
        cfg=Config(request(a,zodiac='tropical',stars=[{'name':'S','coordinate_mode':'FIXED_NIRAYANA_ECLIPTIC','longitude_deg':0,'latitude_deg':3}]))
        ev=Evaluator(cfg,[TARGET,TARGET+.1])
        for c in cfg.constraints:
            self.assertEqual(ev.value(c).shape,(2,))
            self.assertTrue(np.all(np.isfinite(ev.value(c))))
        self.assertEqual(cfg.constraints[2].args[-1],'nirayana')
    def test_half_open_sector_edges(self):
        c=Config(request([{'kind':'rasi','body':'Sun','name':1}])).constraints[0]
        self.assertTrue(passes(c,0));self.assertFalse(passes(c,30))
    def test_candidate_time_basis(self):
        cfg=Config(request([{'kind':'local_time','hour':4+37/60,'tolerance_minutes':1}]))
        self.assertAlmostEqual(Evaluator(cfg,[TARGET]).value(cfg.constraints[0])[0]/15,4+37/60,places=6)
        req=request([{'kind':'local_time','hour':4.5,'tolerance_minutes':1,'basis':'OUTPUT_CLOCK'}],location={'latitude_deg':25.3,'longitude_deg':82.5,'utc_offset_minutes':0})
        cfg=Config(req);self.assertAlmostEqual(Evaluator(cfg,[TARGET]).value(cfg.constraints[0])[0]/15,(4+37/60-82.5/15)%24,places=6)
