"""Offline regression for the coupled mandocca experiment and its external checks."""
import cmath
import csv
from fractions import Fraction as Q
import json
import math
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]/'benchmarks'
HERE = ROOT/'ss-joint-apsis'
with patch.dict(sys.modules):
    sys.path[:0] = [str(HERE),str(ROOT/'ss-mandocca')]
    try:
        import joint_apsis as j
        import apsis_events as peaks
        import joint_score as scoring
        import diagnostics
    finally:
        del sys.path[:2]


def read(name):
    return json.loads((HERE/name).read_text())


class JointApsis(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.native = read('native.json')
        cls.maxima = read('peaks.json')
        cls.scores = read('comparison.json')
        cls.grid = cls.native['grids'][j.mk.TABLE+'_REPOSITORY']

    def test_freeze(self):
        for result in (self.native,self.maxima,self.scores):
            self.assertEqual(result['base'],diagnostics.verify())
        self.assertIsNone(self.native['historical_amplitudes'])

    def test_table(self):
        for w in j.ss.WITNESSES:
            table = j.mk.exact.TABLES[j.ss.wkey(w)]
            for k in range(-1,193):
                m = Q(k*15,8)
                z,rho = j.triangle(math.radians(m),1.,table)
                self.assertLess(abs(z-j.prev.signal(m,w)),1e-12)
                self.assertTrue(j.LO<=rho<=j.HI)

    def test_geometry(self):
        h = self.native['h']
        for sign in (-1,1):
            for x in (0.,1.2,math.pi/2,4.5):
                m = 1.17
                z,rho,angle,n = j.trial(m,x,j.mk.TABLE,h,'lunar_axis_joint',sign)
                xi = x+cmath.phase(1+j.PARALLAX*cmath.exp(z+1j*(m-x)))
                u,v = 1-sign*h*math.cos(2*xi),-sign*h*math.sin(2*xi)
                base = j.prev.mk.geometry(Q(str(180-math.degrees(m-angle))),j.mk.TABLE)
                self.assertAlmostEqual(angle,math.atan2(v,u),12)
                self.assertLess(n,10)
                table = j.mk.exact.TABLES[j.ss.wkey(j.mk.TABLE)]
                expected = (32-abs(j.jy(math.pi-m+angle,table))/3)/360
                self.assertAlmostEqual(rho,math.hypot(u,v)*expected,12)
                b,c = [math.hypot(u,v)*float(base[k])/j.R for k in ('bhujaphala','kotiphala')]
                self.assertAlmostEqual(z.real,math.log(math.hypot(1+c,b)),12)
                self.assertAlmostEqual(z.imag,j.arc(b,table),12)

    def test_zero_and_reversed(self):
        for name in j.TRIALS:
            z,*_ = j.trial(1.,2.,j.mk.TABLE,0.,name)
            self.assertEqual(z,j.trial(1.,2.,j.mk.TABLE,0.,'received')[0])
        for sign,stored in ((1,self.grid['192']),(-1,self.native['reversed'])):
            actual = j.balanced(24,sign=sign)
            self.assertLess(actual['received']['negative_size'],1e-14)
            for name in j.TRIALS[1:]:
                for key in ('positive','negative'):
                    self.assertGreater(actual[name][key][0]*stored[name][key][0],0)
            self.assertEqual(actual['lunar_axis_ss']['outside'],0)
            self.assertGreater(actual['lunar_axis_joint']['outside'],0)

    def test_grid_stability(self):
        for key,grids in self.native['grids'].items():
            for name in j.TRIALS:
                a,b = grids['96'][name],grids['192'][name]
                for channel in ('positive_size','negative_size'):
                    self.assertLess(abs(a[channel]-b[channel]),2e-6,(key,name))
                self.assertLessEqual(b['iterations'],6)
        self.assertEqual(self.grid['384']['lunar_axis_joint']['outside'],139200)

    def test_dates(self):
        prior = read('../ss-mandocca/native.json')
        for year,window in self.native['windows'].items():
            for key in ('positive_size','negative_size','longitude_deg'):
                self.assertAlmostEqual(window['angle'][key],prior['windows'][year]['trials']['along'][key],11)
            trial = self.scores['paired'][year]['trials']['lunar_axis_joint']
            self.assertLess(abs(trial['positive']['phase_deg']),7)
            self.assertGreater(abs(trial['negative']['phase_deg']),170)

    def test_maxima(self):
        with (ROOT/'ss-mandocca/apogees.csv').open() as stream:
            rows = list(csv.DictReader(stream))
        for year,models in self.maxima['windows'].items():
            ref = peaks.fit([dict(axis_deg=float(r['axis_deg']),offset_deg=float(r['offset_deg']),
                                 log_radius=math.log(float(r['radius_au']))) for r in rows if r['year']==year])
            for key,value in ref.items():
                self.assertAlmostEqual(value,self.scores['paired'][year]['apogees'][key],10)
            self.assertGreater(ref['log_radius_cos'],0.)
            self.assertLess(models['lunar_axis_joint']['log_radius_cos'],0.)
            self.assertLess(models['lunar_axis_ss']['log_radius'],1e-10)
        replay = peaks.fit(peaks.events(2011,'lunar_axis_joint'))
        for key,value in replay.items():
            self.assertAlmostEqual(value,self.maxima['windows']['2011']['lunar_axis_joint'][key],7)

    def test_limits(self):
        with (ROOT/'ss-lunar-reflection/turns.csv').open() as stream:
            rows = list(csv.DictReader(stream))
        records = [(float(r['positive_turn']),float(r['negative_turn'])) for r in rows]
        mean = math.fsum(float(r['evection_deg']) for r in rows)/len(rows)
        self.assertAlmostEqual(mean,self.scores['daily']['mean_longitude_deg'],10)
        self.assertEqual(len(records),52)
        limits = j.bounds(j.mk.TABLE)
        for key,value in limits.items():
            self.assertAlmostEqual(value,self.native['bounds'][j.mk.TABLE][key],13)
        result = scoring.review(records,limits)
        self.assertTrue(result['reference_excluded'] and result['solar_only_excluded'])
        self.assertGreater(result['required_rms_deg'],math.degrees(limits['peak_shift_rad']))
        for key,value in result.items():
            self.assertAlmostEqual(value,self.scores['daily'][key],9)

    def test_logged_failures(self):
        with self.assertLogs('ss.mandocca',level='ERROR') as log:
            with self.assertRaisesRegex(ValueError,'AXIS_NONCONVERGENCE'):
                j.trial(1.,2.,j.mk.TABLE,0.1,'lunar_axis_ss',limit=0)
            with self.assertRaisesRegex(ValueError,'BAD_RADIAL_SCALE'):
                j.triangle(1.,-1.,[])
        self.assertEqual(len(log.records),2)
