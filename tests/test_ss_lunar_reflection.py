"""Offline tests for the hypothesis and the ordinary anomaly control."""
import cmath
import csv
from fractions import Fraction as Q
import importlib.util
import json
import math
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]/'benchmarks/ss-lunar-reflection'


def module(name):
    spec = importlib.util.spec_from_file_location('reflection_'+name,ROOT/(name+'.py'))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


model,score,carrier = map(module,('predict','compare','carrier'))
SS = json.loads((ROOT/'ss.json').read_text())
REPORT = json.loads((ROOT/'comparison.json').read_text())


class ReflectionTest(unittest.TestCase):
    def test_independent_controls(self):
        expected = json.loads((ROOT/'carrier.json').read_text())
        for w in model.ss.WITNESSES:
            for key,record in carrier.control(w).items():
                for metric,value in record.items():
                    self.assertAlmostEqual(value,expected[w][key][metric],places=10)
                self.assertTrue(.99<record['gain']<1.01)
            for profile in model.mk.COUNTS:
                for metric,value in model.derive(profile,w).items():
                    self.assertAlmostEqual(value,SS['derivation'][profile][w][metric],places=11)
        with self.assertRaises(ValueError):
            model.response(2,1)
        with self.assertRaises(ValueError):
            model.derive(n=97)
        with self.assertRaises(ValueError):
            carrier.describe(1j,0)

    def test_projection_identity(self):
        # Check the derivative of the integrated drift by finite differences.
        for rate in (float(model.ph.A),float(model.ph.N)):
            s = float(model.ph.S)
            for sign in (1,-1):
                def vector(t):
                    return cmath.exp(1j*rate*t)-sign*model.response(rate,s)*cmath.exp(1j*(2*s-rate)*t)
                for t in (.7,2.1):
                    axis = cmath.exp(1j*s*t)*(1 if sign==1 else 1j)
                    v = 1j*rate*cmath.exp(1j*rate*t)
                    h = 1e-5
                    self.assertLess(abs((vector(t+h)-vector(t-h))/(2*h)
                                        -2*axis*(v/axis).real),1e-9)

    def test_full_complex_log_against_separated_result(self):
        n = 96
        prediction = model.derive(n=n)
        for sign in (1,-1):
            plus,minus = 0j,0j
            for i in range(n):
                z,rho,_ = model.epicycle(Q(360*i,n),model.mk.TABLE)
                for j in range(n):
                    turn = cmath.exp(-1j*math.tau*j/n)
                    w = cmath.log(1+sign*rho*prediction['apse_factor']*turn/z)
                    plus += w*turn
                    minus += w*turn.conjugate()
            self.assertLess(abs(plus)/n**2,1e-12)
            self.assertLess(abs(minus/n**2-sign*prediction['along_log_range']),1e-12)

    def test_native_and_sign_controls(self):
        self.assertIsNone(SS['historical_amplitudes_deg'])
        for year,window in SS['windows'].items():
            jd,_ = next(model.rs.grid(int(year)))
            m = SS['derivation']['REPOSITORY'][model.mk.TABLE]
            p = model.positions(jd,m)
            native = model.mk.state(jd-model.ph.AXIS,'REPOSITORY')
            for v,expected in zip(p['received'],(native['longitude_deg'],native['latitude_arcmin']/60,
                                                 native['karna']/model.mk.R)):
                self.assertAlmostEqual(v,float(expected),places=11)
            self.assertEqual(p['node_only'][0],p['received'][0])
            self.assertEqual(p['apse_only'][0],p['along'][0])
            self.assertEqual(set(window),set(model.TRIALS))
            self.assertLess(window['node_only']['evection_deg'],.00001)
            self.assertLess(window['apse_only']['pole_deg'],.0001)
            report = REPORT['paired'][year]
            self.assertLess(abs(report['ordinary']['ss']['gain']-1),.005)
            self.assertGreater(report['ordinary']['swiss']['gain'],2)
            for key,(a,b) in model.TRIALS.items():
                trial = report[key]
                if a:
                    self.assertAlmostEqual(window[key]['gain'],1,places=4)
                    self.assertEqual(abs(trial['longitude']['phase_error_deg'])<10,a==-1)
                if b:
                    self.assertEqual(abs(trial['pole']['phase_error_deg'])<10,b==1)

    def test_two_turns(self):
        with (ROOT.parent/'ss-lunar-inverse/decades.csv').open() as f:
            original = list(csv.DictReader(f))
        recomputed = list(score.ledger())
        self.assertEqual(len(recomputed),52)
        self.assertEqual(sum(r['samples'] for r in recomputed),189926)
        with (ROOT/'turns.csv').open() as f:
            for raw,r,saved in zip(original,recomputed,csv.DictReader(f),strict=True):
                for k,v in r.items():
                    self.assertAlmostEqual(v,float(saved[k]),places=11)
                x,y = (complex(float(raw[k+'_real']),float(raw[k+'_imag'])) for k in ('radius','longitude'))
                plus,minus = score.split(x,y)
                for t in (0.,1.,3.):
                    u = cmath.exp(1j*t)
                    self.assertLess(abs(plus*u+minus/u-complex((x*u).real,(y*u).real)),1e-14)
                self.assertGreater(abs(plus),.006)
                self.assertGreater(abs(minus),.016)
