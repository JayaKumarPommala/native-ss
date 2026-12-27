"""Offline checks of II.39, II.47–49, IV.2–3 and both signed projections."""
import cmath
from fractions import Fraction as Q
import hashlib
import json
import math
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]/'benchmarks'
HERE = ROOT/'ss-karna-motion'
with patch.dict(sys.modules):
    sys.path[:0] = [str(HERE),str(ROOT/'ss-mandocca')]
    try:
        import karna_motion as km
        import compare_motion as external
        import diagnostics
    finally:
        del sys.path[:2]


class KarnaMotion(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.native = json.loads((HERE/'native.json').read_text())
        cls.scores = json.loads((HERE/'comparison.json').read_text())

    def test_inputs(self):
        self.assertEqual(diagnostics.verify(),self.native['base'])
        self.assertEqual(self.native['base'],self.scores['base'])
        self.assertEqual(hashlib.sha256((HERE/'native.json').read_bytes()).hexdigest(),
                         self.scores['native_sha256'])
        self.assertIsNone(self.native['historical_amplitudes'])

    def test_apsidal_identity(self):
        l,_,a,_ = km.mk.rates('REPOSITORY')
        rho = Q(4,45)
        for m,sign in [(0,1),(180,-1)]:
            s = km.state(Q(m))
            self.assertEqual(s['arc'],0.)
            self.assertEqual(s['projected'],0.)
            self.assertAlmostEqual(s['k'],float(1-sign*rho))
            self.assertAlmostEqual(s['speed'],float(1+sign*rho*(1-a/l)))
            self.assertAlmostEqual(s['disk_speed']/s['disk_k']-1,
                                   float(-sign*rho*a/l-rho*rho*(1-a/l)))
            self.assertAlmostEqual(s['speed'],s['local_speed'])
            self.assertLess(s['disk_speed'],s['disk_k'])

    def test_against_frozen_engine(self):
        for witness in km.ss.WITNESSES:
            for jd in (Q('2268943.5'),Q('2378496.5'),Q(2451545),Q('2461301.375')):
                trace = km.mk.rules.planet_trace(jd,'R94_NOMINAL_JD','MOON',km.ss.wkey(witness),
                                                 motion_radius='TRIJYA')
                s = km.state(km.prev.at_date(jd)[0],witness)
                self.assertAlmostEqual(s['speed']*km.MEAN*60,float(trace['traditional_motion_arcmin_day']),10)
                self.assertAlmostEqual(math.degrees(s['arc']),float(trace['stages']['single_manda']['equation_deg']),12)

    def test_local_derivative(self):
        l,_,a,_ = km.mk.rates('REPOSITORY')
        h = Q(1,10000)
        for m in [Q(x,7) for x in (10,304,696,958,1390,2050,2432)]:
            diff = km.state(m+h)['arc']-km.state(m-h)['arc']
            self.assertAlmostEqual(1+math.degrees(diff)*float((l-a)/(2*h*l)),km.state(m)['local_speed'],9)

    def test_separate_complex_modes(self):
        a,b = 0.04+0.06j,-0.1+0.011j
        phases = [math.tau*i/96 for i in range(96)]
        z = [a*cmath.exp(1j*t)+b*cmath.exp(-1j*t) for t in phases]
        r = km.pair(z,phases)
        self.assertLess(abs(complex(*r['positive'])-a),1e-14)
        self.assertLess(abs(complex(*r['negative'])-b),1e-14)

    def test_direct_two_angle_sum(self):
        # Independent of the factored implementation.
        ms = [Q(15*(2*i+1),8) for i in range(96)]
        ds = [Q(360*i,17) for i in range(17)]
        phases = [math.radians(2*d-m) for m in ms for d in ds]
        rows = [km.signals(km.state(m)) for m in ms]
        for name in km.MODELS:
            p = km.pair([s[name] for s in rows for _ in ds],phases)
            self.assertLess(max(p['positive_size'],p['negative_size']),1e-14)

    def test_sign_and_reproduction(self):
        replay = km.sample(960)
        expected = self.native['grids'][km.mk.TABLE+'_REPOSITORY']['960']
        for model in km.MODELS:
            for sign in ('positive','negative'):
                self.assertAlmostEqual(replay['models'][model]['M'][sign][0],
                                       expected['models'][model]['M'][sign][0],12)
        for group in self.native['grids'].values():
            for result in group.values():
                models = result['models']
                self.assertLess(models['triangle']['M']['positive'][0],0)
                self.assertGreater(models['motion']['M']['positive'][0],0)
                for item in models.values():
                    self.assertLess(item['M']['negative'][0],0)
                    self.assertLess(item['E']['longitude_deg'],1e-12)

    def test_comparison_archive(self):
        previous = json.loads((ROOT/'ss-joint-apsis/comparison.json').read_text())
        daily = self.scores['daily']
        self.assertEqual(daily['samples'],189926)
        for key in ('positive','negative'):
            self.assertAlmostEqual(daily['E']['distance'][key+'_size'],previous['daily']['mean_'+key],12)
        self.assertGreater(daily['E']['min_closure'],.008)
        self.assertLess(daily['max_speed_error_deg_day'],.001)
        self.assertEqual(sum(r['samples'] for r in self.scores['paired'].values()),14841)
        for y,r in self.scores['paired'].items():
            for key in ('positive','negative'):
                self.assertAlmostEqual(r['E']['distance'][key+'_size'],previous['paired'][y]['swiss'][key+'_size'],12)
            self.assertGreater(r['E']['closure'],self.native['windows'][y]['E']['closure'])

    def test_backend_and_speed_guard(self):
        class Bad:
            FLG_MOSEPH,FLG_TRUEPOS,FLG_NONUT,FLG_SPEED,MOON = 1,2,4,8,1
            @staticmethod
            def calc_ut(t,body,flags):
                return (5,0,1,12),flags
        with self.assertLogs('ss.mandocca',level='ERROR'):
            with self.assertRaisesRegex(ValueError,'SPEED_CHECK'):
                external.project(Bad,[Q(2451545)])
            with self.assertRaisesRegex(ValueError,'GRID_SIZE'):
                km.sample(0)
