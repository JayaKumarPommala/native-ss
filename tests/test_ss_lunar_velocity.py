"""Check the velocity decomposition and independently integrated lunar rotations."""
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
HERE = ROOT/'ss-lunar-velocity'
with patch.dict(sys.modules):
    sys.path[:0] = [str(HERE),str(ROOT/'ss-mandocca')]
    try:
        import diagnostics
        import velocity as v
        import swiss_velocity as external
    finally:
        del sys.path[:2]


class LunarVelocity(unittest.TestCase):
    def test_native_table_and_rates(self):
        for witness in v.ss.WITNESSES:
            tab = v.mk.exact.TABLES[v.ss.wkey(witness)]
            for i in range(96):
                m = Q(15*i,4)+Q(7,5)
                z,dz = v.curve(math.radians(m),tab)
                self.assertLess(abs(z-v.prev.signal(m,witness)),1e-13)
                h = Q(1,10000)
                rate = (v.prev.signal(m+h,witness)-v.prev.signal(m-h,witness))/(2*math.radians(h))
                self.assertLess(abs(dz-rate),1e-9)

    def test_cartesian_velocity(self):
        # Rebuild positions from the original engine and difference Cartesian coordinates.
        def point(jd):
            s = v.mk.state(jd-v.ph.AXIS,'REPOSITORY')
            r = float(s['karna']/v.mk.R)
            beta = math.radians(s['latitude_arcmin']/60)
            lon = math.radians(s['longitude_deg'])
            return (r*math.cos(lon)*math.cos(beta),r*math.sin(lon)*math.cos(beta),r*math.sin(beta))
        for jd in (Q('2268943.5'),Q('2378496.5'),Q('2451545'),Q('2461301.375')):
            h = Q(1,10000)
            xyz = point(jd)
            speed = [(a-b)/float(2*h) for a,b in zip(point(jd+h),point(jd-h))]
            m,e,z,dz,terms = v.native(jd)
            r = math.hypot(*xyz)
            self.assertAlmostEqual(math.exp(z.real),r,12)
            self.assertAlmostEqual(math.hypot(*speed),v.MEAN*math.exp(terms[3]),8)
            self.assertAlmostEqual(sum(x*y for x,y in zip(speed,xyz))/r**2,dz.real,8)
            self.assertAlmostEqual((speed[1]*xyz[0]-speed[0]*xyz[1])/(xyz[0]**2+xyz[1]**2),
                                   v.MEAN+dz.imag,8)

    def test_projection_identity(self):
        for radial in (0.,-0.02,.02):
            inv,lat,proj,path,fraction = v.components(1.4,radial,.24,.04,.003)
            self.assertAlmostEqual(inv+lat+proj+path,1.4)
            self.assertAlmostEqual(proj,math.log1p(-fraction**2)/2)
        self.assertEqual(v.components(0.,0.,v.MEAN,0.,0.),(0.,)*5)

    def test_independent_integrals(self):
        for witness in v.ss.WITNESSES:
            r = v.independent(v.mk.exact.TABLES[v.ss.wkey(witness)],16)
            self.assertLess(r['error'],5e-13)
            self.assertLess(r['evection']['longitude_deg'],1e-12)
            self.assertLess(r['velocity']['positive'][0],0.)
            self.assertLess(r['velocity']['negative'][0],-.08)

    def test_synthetic_rotations(self):
        # Known independent modes with nonzero phases and an arbitrary log-distance unit.
        a,b = .003-.002j,-.012+.008j
        step = math.tau/v.FREQ['M']/42
        rows = []
        for i in range(421):
            t = step*i
            u = cmath.exp(1j*v.FREQ['M']*t)
            z = a*u+b/u+2
            dz = 1j*v.FREQ['M']*(a*u-b/u)
            rows.append((v.FREQ['M']*t,v.FREQ['E']*t,z,dz,
                         v.components(z.real,dz.real,v.MEAN+dz.imag,0.,0.)))
        r = v.spectrum(rows,step)['M']
        for key,expected in [('positive',a),('negative',b)]:
            self.assertLess(abs(complex(*r['velocity'][key])-expected),1e-13)

    def test_bad_speed_and_backend(self):
        class Bad:
            FLG_MOSEPH,FLG_TRUEPOS,FLG_NONUT,FLG_SPEED,MOON = 1,2,4,8,1
            @staticmethod
            def calc_ut(t,body,flags):
                return (10,0,1,13,0,0),flags
        with self.assertLogs('ss.mandocca',level='ERROR'):
            with self.assertRaisesRegex(ValueError,'SWISS_SPEED'):
                external.measure(Bad,[1,2,3,4])
            with self.assertRaisesRegex(ValueError,'INVALID_VELOCITY'):
                v.components(0.,float('nan'),.2,0.,0.)
            with self.assertRaisesRegex(ValueError,'BAD_SUBDIVISION'):
                v.independent(parts=0)

    def test_frozen_archives(self):
        raw = (HERE/'native.json').read_bytes()
        native = json.loads(raw)
        swiss = json.loads((HERE/'comparison.json').read_text())
        self.assertEqual(native['base'],diagnostics.verify())
        self.assertEqual(swiss['native_sha256'],hashlib.sha256(raw).hexdigest())
        self.assertEqual(swiss['daily']['samples'],189926)
        self.assertEqual(sum(r['samples'] for r in swiss['paired'].values()),14841)
        prev = json.loads((ROOT/'ss-karna-motion/comparison.json').read_text())
        for key in v.FREQ:
            x = swiss['daily'][key]
            self.assertGreater(x['min_path_speed_term'],x['max_projection_term'])
            self.assertLess(x['max_rate_error'],1e-5)
            for sign in ('positive_size','negative_size'):
                self.assertAlmostEqual(x['position'][sign],prev['daily'][key]['distance'][sign],10)
