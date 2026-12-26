"""Lossless phase-family gates, true-position replay and budget fallback."""
from fractions import Fraction as Q
import json
import math
from pathlib import Path
import unittest
import numpy as np

from native_model import REV, wrap, EPS
from solver_v4 import run_request
from ss_accuracy.birth_workflow import Config, Evaluator, BODIES
from ss_accuracy.birth_time import clock_zone, parse_instant
from ss_accuracy.phase_clock import (
    Rotor, mean_hand, correction_bounds, ayana_line, ayana_segments,
    AYA_RATE, phase_windows, apply_gate, Gate, prepare, initial_cells,
    rotor,
)
from native_model import AC, NODE_KALPA, D

ROOT = Path(__file__).resolve().parents[1]
EXAMPLE = ROOT / 'examples/birth_workflow_sector_clock.json'

def fixture():
    return json.loads(EXAMPLE.read_text())

def target_day():
    return float(parse_instant({'datetime':'-1199-08-19T04:37:00',
        'timezone':'LOCAL_MEAN_TIME'},clock_zone('UTC'),82.5))

def contains(intervals,t):
    return any(lo<=t<=hi for lo,hi in intervals)

class PhaseClockTests(unittest.TestCase):
    def test_mean_rotors_match_native_forward_at_signed_days(self):
        cfg=Config(fixture())
        days=np.array([-3e6,-123456.789,-1.,0.,1.25,10.,1234567.89,3e6])
        for body in set(REV)|{'Ketu'}:
            r=mean_hand(body)
            q=[float(r.at(Q.from_float(float(t)))%360) for t in days]
            v=cfg.m.graha(days,body) if body=='Ketu' else cfg.m.mean(days,body)
            np.testing.assert_allclose(wrap(q-v),0,atol=1e-9)
        for body,revs in AC.items():
            h=rotor(revs,1000*D,True)
            q=[float(h.at(Q.from_float(float(t)))%360) for t in days]
            np.testing.assert_allclose(wrap(q-cfg.m.ap(days,body)),0,atol=1e-9)
        for body,revs in NODE_KALPA.items():
            h=rotor(-revs,1000*D,True)
            q=[float(h.at(Q.from_float(float(t)))%360) for t in days]
            np.testing.assert_allclose(wrap(q-cfg.m.mean_node(days,body)),0,atol=1e-9)

    def test_exact_wrap_reverse_zero_and_tangent(self):
        for rate in (Q(1),Q(-1)):
            actual,_=phase_windows(Rotor(Q(0),rate),Q(0),Q(1),Q(-2),Q(362),20)
            self.assertEqual(sorted(actual),[(Q(-1),Q(1)),(Q(359),Q(361))])
        self.assertEqual(phase_windows(Rotor(Q(359),Q(0)),Q(0),Q(1),Q(1),Q(9),3)[0],[(Q(1),Q(9))])
        self.assertEqual(phase_windows(Rotor(Q(358),Q(0)),Q(0),Q(1),Q(1),Q(9),3)[0],[])
        self.assertEqual(phase_windows(Rotor(Q(0),Q(1)),Q(0),Q(1),Q(1),Q(2),3)[0],[(Q(1),Q(1))])
        self.assertIsNone(phase_windows(Rotor(Q(0),Q(1)),Q(0),Q(1),Q(-1000),Q(1000),1)[0])

    def test_piecewise_ayana_at_both_turns_and_signed_days(self):
        req=fixture()
        for sign in (-1,1):
            req['ayana_sign']=sign
            cfg=Config(req)
            days=[Q(k)/AYA_RATE for k in (-450,-270,-90,0,90,180,270,360,450)]
            for a,b in zip(days,days[1:]):
                for lo,hi,r in ayana_segments(a,b,sign):
                    for t in (lo,(lo+hi)/2,hi):
                        native=float(cfg.m.ayana(np.array([float(t)]))[0])
                        self.assertAlmostEqual(native,float(r.at(t)),places=8)
            # Exercise a gate spanning several turning points.
            for t in days:
                h=mean_hand('Sun')
                obs=(h.at(t)+ayana_line(t,sign).at(t))%360
                g=Gate('turn','longitude',h,True,obs,Q('0.001'),Q(0))
                ranges,_=apply_gate([(t-1,t+1)],g,sign,100)
                self.assertTrue(contains(ranges,t))

    def test_correction_envelope_both_witnesses(self):
        req=fixture()
        rng=np.random.default_rng(219)
        days=rng.uniform(-3e6,3e6,3000)
        for witness in ('GRETIL_NUMBER_WORDS','RANGANATHA_RECURRENCE'):
            req['witness']=witness
            cfg=Config(req);m,tot=correction_bounds(cfg)
            for body in BODIES:
                native=cfg.m.graha(days,body)
                mean=(cfg.m.mean(days,'Rahu')+180 if body=='Ketu' else cfg.m.mean(days,body))
                self.assertLessEqual(max(abs(wrap(native-mean))),float(tot[body])+1e-7)
                if body in cfg.cb:
                    self.assertLessEqual(max(abs(cfg.m.planet_stages(days,body)['full_manda'])),float(m[body]))

    def test_generated_true_longitudes_and_sectors_survive_clock(self):
        req=fixture();req['geometry']=False;req['stars']=[]
        req['location']['timezone']='UTC'
        req['search_window']={'start_native_day':-100000,'end_native_day':100000}
        rng=np.random.default_rng(561)
        for witness in ('GRETIL_NUMBER_WORDS','RANGANATHA_RECURRENCE'):
            for sign in (-1,1):
                for t in rng.uniform(-90000,90000,3):
                    req['witness']=witness;req['ayana_sign']=sign;req['zodiac']='tropical'
                    req['constraints']=[{'id':'seed','kind':'longitude','body':'Sun','longitude_deg':0,'tolerance_deg':.1}]
                    cfg=Config(req);ev=Evaluator(cfg,[t])
                    req['constraints']=[{'id':b,'kind':'longitude','body':b,'longitude_deg':float(ev.lon(b,'tropical')[0]),
                                         'tolerance_deg':.00001} for b in BODIES]
                    from ss_accuracy.birth_workflow import NAKS, SIGN_NAMES
                    req['constraints'] += [{'kind':'nakshatra','body':'Moon','name':NAKS[int(ev.lon('Moon')[0]/(360/27))],
                                             'pada':int(ev.lon('Moon')[0]/(360/108))%4+1},
                                           {'kind':'rasi','body':'Jupiter','name':SIGN_NAMES[int(ev.lon('Jupiter','tropical')[0]/30)]}]
                    cfg=Config(req);ranges,d=prepare(cfg)
                    self.assertTrue(contains(ranges,t),(witness,sign,t,d))
                    self.assertLess(d['surviving_phase_days'],d['search_days_before'])

    def test_initial_partition_includes_point_and_caps_without_gaps(self):
        cells,_=initial_cells([(0.,0.),(1.,200.),(300.,310.)],.125,cap=10)
        self.assertLessEqual(len(cells),10)
        self.assertTrue(np.any(np.all(cells==[0.,0.],axis=1)))
        for a,b in ((1.,200.),(300.,310.)):
            self.assertTrue(contains(cells,a));self.assertTrue(contains(cells,b))
            for t in np.linspace(a,b,100):self.assertTrue(contains(cells,t))

    def test_clock_synthetic_all_23_constraints(self):
        result=run_request(fixture())
        self.assertEqual(result['status'],'FEASIBLE_UNIQUE_WINDOW')
        self.assertTrue(result['search_complete'])
        self.assertEqual(result['confirmed_window_count'],1)
        self.assertEqual(result['solver_strategy'],'SECTOR_CLOCK')
        c=result['results'][0];t=target_day()
        self.assertTrue(c['all_constraints_match_at_representative'])
        self.assertTrue(all(q['matches'] for q in c['constraints']))
        self.assertEqual(len(c['constraints']),23)
        self.assertTrue(contains([(q['start_native_day'],q['end_native_day']) for q in c['confirmed_intervals']],t))
        self.assertAlmostEqual(c['representative_native_day'],t,delta=2/86400)
        self.assertEqual(c['birth_local']['iso_astronomical'],'-1199-08-19T04:37:00')
        self.assertEqual(set(c['sector_clock']['graha_needles']),set(BODIES))
        self.assertEqual(c['sector_clock']['sector_rings']['pada_count'],108)
        self.assertAlmostEqual(c['sector_clock']['earth_clock']['local_mean_clock_deg']/15,4+37/60,delta=2/3600)
        for b in BODIES:
            self.assertEqual(c['sector_clock']['graha_needles'][b]['rasi'],c['grahas'][b]['rasi'])
        self.assertEqual(len(c['sky_geometry']['rays']),9)
        self.assertLess(result['diagnostics']['evaluated_intervals'],100)
        json.dumps(result,allow_nan=False)

    def test_budget_fallback_and_deferred_horizon_constraints(self):
        req=fixture();req['solver']['max_clock_windows']=1
        cfg=Config(req);ranges,d=prepare(cfg)
        self.assertTrue(contains(ranges,target_day()))
        self.assertTrue(any(g['status']=='SKIPPED_BUDGET_RETAINED_ALL' for g in d['phase_gates']))
        self.assertTrue(any(g['kind']=='altitude' for g in d['deferred_constraints']))
        # Small bounded example: both solvers must still recover the target.
        t=target_day()
        req['search_window']={'start_native_day':t-1,'end_native_day':t+1}
        r=run_request(req)
        self.assertTrue(r['search_complete']);self.assertEqual(r['status'],'FEASIBLE_UNIQUE_WINDOW')
        self.assertTrue(r['results'][0]['all_constraints_match_at_representative'])

    def test_repeated_sector_families_not_forced_into_one_birth(self):
        req=fixture();req['geometry']=False;req['stars']=[]
        req['search_window']={'start_native_day':0,'end_native_day':800}
        req['constraints']=[{'kind':'rasi','body':'Sun','name':'SIMHA'}]
        req['solver']['resolution_seconds']=60
        r=run_request(req)
        self.assertTrue(r['search_complete'])
        self.assertEqual(r['status'],'MULTIPLE_CANDIDATE_WINDOWS')
        self.assertGreater(r['candidate_window_count'],1)
        req['solver']['strategy']='INTERVAL_SCREEN'
        old=run_request(req)
        self.assertEqual(r['candidate_window_count'],old['candidate_window_count'])
        new_windows=sorted((c['candidate_window']['start_native_day'],c['candidate_window']['end_native_day'])
                            for c in r['results'])
        old_windows=sorted((c['candidate_window']['start_native_day'],c['candidate_window']['end_native_day'])
                            for c in old['results'])
        np.testing.assert_allclose(new_windows,old_windows,rtol=0,atol=120/86400)

    def test_no_false_match_in_nonsynthetic_four_longitudes(self):
        req=fixture();req['zodiac']='tropical';req['stars']=[]
        req['obliquity_deg']=math.degrees(EPS)
        req['constraints']=[{'kind':'longitude','body':b,'longitude_deg':l,'tolerance_deg':tol}
                            for b,l,tol in [('Sun',124,.035),('Moon',3,.035),('Jupiter',359,.05),('Saturn',40,.05)]]
        for sign in (-1,1):
            req['ayana_sign']=sign
            r=run_request(req)
            self.assertTrue(r['search_complete'])
            self.assertEqual(r['status'],'NO_MATCH_WITHIN_MODEL')
            self.assertEqual(r['candidate_window_count'],0)
