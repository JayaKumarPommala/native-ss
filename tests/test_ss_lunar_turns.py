"""Two signed rotations and the scope of SS II. Tests need no external ephemeris."""
import cmath
import importlib.util
import json
import math
from fractions import Fraction as Q
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

HERE = Path(__file__).resolve().parents[1]/'benchmarks/ss-lunar-turns'


def load(name):
    spec = importlib.util.spec_from_file_location(name,HERE/(name+'.py'))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


s = load('ss_turns')
limits = load('limits')
with patch.dict(sys.modules,ss_turns=s):
    scoring = load('compare_turns')
archive = json.loads((HERE/'ss.json').read_text())


class TurnTests(unittest.TestCase):
    def test_signed_basis(self):
        plus,minus = .17-.3j,-.4+.06j
        modes = s.Modes()
        for _,t in s.phases(96):
            modes.add(plus*t+minus*t.conjugate(),t)
        for key,x in [('positive',plus),('negative',minus)]:
            self.assertLess(abs(complex(*modes.finish()[key])-x),1e-14)
        r,l = plus+minus.conjugate(),(plus-minus.conjugate())/1j
        self.assertLess(max(abs(a-b) for a,b in zip(s.split(r,l),(plus,minus))),1e-14)

    def test_all_motion_definitions(self):
        triples = [(-3,-2,-1),(-1,-2,-3),(-1,0,1),(1,2,3),(3,2,1),
                   (3,4,5),(5,6,7),(7,6,5)]
        self.assertEqual(tuple(s.gati.classify(*row,4)[0] for row in triples),s.CLASSES)
        for w,row in archive['lunar'].items():
            v = row['960']
            self.assertGreater(v['rate_bound_deg_day'][0],0)
            self.assertEqual(sum(r['anomalies'] for r in v['by_class'].values()),960)
            self.assertEqual({k for k,r in v['by_class'].items() if r['anomalies']},
                             {'MANDĀ','MANDATARĀ','ŚĪGHRĀ','ŚĪGHRATARĀ','UNRESOLVED'})
            for r in v['by_class'].values():
                if r['anomalies']:
                    self.assertLess(max(r['E']['positive_size'],r['E']['negative_size']),1e-14)
                else:
                    self.assertIsNone(r['E'])
            # Separate phase grid includes endpoints at the table quadrants.
            for check in (v,s.lunar_grid(w,48)):
                for key in ('E','time_correction_control'):
                    self.assertLess(max(check[key]['positive_size'],check[key]['negative_size']),1e-14)

    def test_planet_trace_and_stage_sum(self):
        with self.assertRaises(ValueError):
            s.planet_stage('MOON',0,90,s.mk.TABLE)
        for body in s.p.PLANETS:
            for day in (Q(0),Q(1234567,11)):
                t = s.p.planet_trace(day,'KALI_CIVIL_AHARGANA',body,s.ss.wkey(s.mk.TABLE),
                                     motion_radius='TRIJYA')
                q = t['mean_state']
                l = q['mean_longitude_deg']
                m,d = l-q['apsis_deg']-180,l-q['sighrocca_deg']
                a,b,h = s.planet_stage(body,m,d,s.mk.TABLE)
                self.assertEqual((l+a+b)%360,t['true_longitude_deg'])
                self.assertEqual(h,t['stages']['fourth_sighra']['hypotenuse_approx'])
            grid = archive['planets'][body]
            for key in ('positive','negative'):
                for result in grid.values():
                    parts = sum(complex(*result[k][key]) for k in ('manda','sighra','log_H'))
                    self.assertLess(abs(parts-complex(*result['combined'][key])),1e-12)
                a,b = (grid[n]['combined'][key+'_size'] for n in ('48','96'))
                self.assertGreater(b,0)
                self.assertLess(abs(a/b-1),.01)

    def test_epicycle_limits(self):
        data = json.loads((HERE/'limits.json').read_text())
        for w in s.ss.WITNESSES:
            bound = limits.bound(w)
            self.assertEqual(bound,data[w])
            self.assertLess(bound['each_turn_upper'],.000857)
            self.assertEqual(bound['half_span'],'1/2160')
            mid = (Q(bound['rho_max'])+Q(bound['rho_min']))/2
            for m,_ in s.phases(192):
                stage = s.lunar_stage(m,w)
                j,k = stage['jya'],stage['kojya']
                def output(r):
                    return complex(math.log(s.triangle(r*j,r*k)/s.R),
                                   math.radians(s.p.inv(r*j,s.ss.wkey(w))))
                center = output(mid)
                for x in ('rho_min','rho_max'):
                    self.assertLess(abs(output(Q(bound[x]))-center),bound['each_turn_upper'])
            for key in ('positive','negative'):
                expected = bound['raw_continuous_'+key]
                actual = archive['lunar'][w]['960']['M']['raw_CB'][key][0]
                self.assertLess(abs(actual/expected-1),.002)

    def test_component_cancellation_and_reversal(self):
        for w,grids in archive['reflection'].items():
            for v in grids.values():
                self.assertGreater(v['B_only']['positive'][0],.0026)
                self.assertLess(v['C_only']['positive'][0],-.0026)
                self.assertLess(v['both']['positive_size'],6e-6)
                self.assertGreater(v['both']['negative_size'],.005)
            first,second = (s.reflected(w,24,sign) for sign in (-1,1))
            for name in s.EXPERIMENTS:
                for k in ('positive','negative'):
                    self.assertLess(abs(complex(*first[name][k])+complex(*second[name][k])),1e-12)

    def test_swiss_replay(self):
        sys.path.insert(0,str(HERE.parent/'ss-lunar-inverse'))
        try:
            result = scoring.benchmark()
        finally:
            sys.path.pop(0)
        prior = json.loads((HERE/'comparison.json').read_text())
        self.assertIsNone(result['historical_amplitudes'])
        self.assertEqual(result['daily_samples'],189926)
        for year,row in result['windows'].items():
            for source in ('ss','swiss'):
                for phase in ('M','E'):
                    for sign in ('positive_size','negative_size'):
                        self.assertAlmostEqual(row[source][phase][sign],
                            prior['windows'][year][source][phase][sign],places=11)
        for sign in ('positive','negative'):
            self.assertLess(result['swiss'][sign]['size_only_upper_fraction'],.14)
