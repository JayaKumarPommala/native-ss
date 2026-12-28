"""Offline regression of SS II.47–49, both harmonics, and external controls."""
import csv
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
HERE = ROOT/'ss-instant-speed'
with patch.dict(sys.modules):
    sys.path[:0] = [str(HERE),str(ROOT/'ss-mandocca')]
    try:
        import diagnostics
        import instant_speed as ss
        import speed_trace
        import compare_speed as external
    finally:
        del sys.path[:2]


class InstantaneousSpeed(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.native = json.loads((HERE/'native.json').read_text())
        cls.external = json.loads((HERE/'comparison.json').read_text())
        cls.primary = cls.native['variants'][ss.mk.TABLE+'_REPOSITORY']

    def test_freeze_and_scale(self):
        self.assertEqual(self.native['base'],diagnostics.verify())
        self.assertEqual(self.external['base'],self.native['base'])
        self.assertEqual(hashlib.sha256((HERE/'native.json').read_bytes()).hexdigest(),
                         self.external['native_sha256'])
        self.assertIsNone(self.native['instantaneous_distance_law'])
        self.assertEqual(ss.C,15*21600)
        self.assertAlmostEqual(self.native['mean_yojana_day'],float(ss.mk.rates('REPOSITORY')[0])*900,9)

    def test_burgess_example(self):
        # II.47–49, anomaly 10 signs 18°46′15″, speeds rounded to arcseconds/day.
        m = math.radians(180-(318+46/60+15/3600))
        rate = ss.local(m)[1]
        self.assertEqual(round(math.degrees(rate)*3600),-(53*60+31))
        self.assertEqual(round(math.degrees(ss.N+rate)*3600),737*60+4)

    def test_frozen_engine(self):
        for witness in ss.ss.WITNESSES:
            key = ss.ss.wkey(witness)
            for y in ss.rs.YEARS:
                for jd,_ in list(ss.rs.grid(y))[::417]:
                    trace = ss.mk.rules.planet_trace(jd,'R94_NOMINAL_JD','MOON',key,motion_radius='TRIJYA')
                    _,rate = ss.local(math.radians(ss.prev.at_date(jd)[0]),ss.mk.exact.TABLES[key])
                    self.assertAlmostEqual(math.degrees(ss.N+rate)*60,
                                           float(trace['traditional_motion_arcmin_day']),9)

    def test_piecewise_integral(self):
        # Integrate the linear rate over each interval without differentiating the primitive.
        for i in range(96):
            a,b = ss.STEP*i,ss.STEP*(i+1)
            self.assertAlmostEqual(ss.local(b)[0]-ss.local(a)[0],
                                   ss.local((a+b)/2)[1]*(b-a)/ss.W,13)
            m = a+.31*ss.STEP
            # One day spans several table cells.
            cuts = [m]+[k*ss.STEP for k in range(i+1,i+6) if k*ss.STEP<m+ss.W]+[m+ss.W]
            step = sum(ss.local((l+r)/2)[1]*(r-l)/ss.W for l,r in zip(cuts,cuts[1:]))
            self.assertAlmostEqual(step,ss.forward(m),13)

    def test_commentary_and_trace(self):
        with (HERE/'speed-trace.csv').open() as f:
            rows = list(csv.reader(f))[1:]
        self.assertEqual(len(rows),240)
        for row,calculated in zip(rows,speed_trace.trace(),strict=True):
            for x,y in zip(row,calculated,strict=True):
                self.assertAlmostEqual(float(x),y,10)
        for i in range(96):
            m = (i+.3)*ss.STEP
            def term(t):
                sample = ss.mk.exact.sine_sample(Q(str(180-math.degrees(t))),ss.ss.wkey(ss.mk.TABLE))
                j = float(sample['jya'])
                return math.radians(j*(32-abs(j)/ss.R/3)/360/60)
            self.assertAlmostEqual(ss.commentary(m),term(m+ss.W)-term(m),12)

    def test_independent_rates(self):
        result = ss.derive(parts=8)
        for k in ('local','forward','integrated'):
            for sign in ('positive','negative'):
                self.assertAlmostEqual(result[k][sign][0],self.primary['grids']['8'][k][sign][0],12)
        for item in self.native['variants'].values():
            for r in item['grids'].values():
                self.assertLess(r['max_error'],1e-9)
                self.assertLess(r['evection']['longitude_deg'],1e-12)
                self.assertLess(r['midpoint_rms_arcmin_day'],r['start_rms_arcmin_day'])
            self.assertGreater(item['limits']['inverse_radius_jump'],0)
            for counts in item['limits']['classes'].values():
                self.assertEqual(sum(counts.values()),960)
        self.assertAlmostEqual(result['apparent_phase_lead_deg'],math.degrees(ss.W)/2,9)
        self.assertAlmostEqual(result['daily_attenuation'],math.sin(ss.W/2)/(ss.W/2),11)

    def test_independent_solar_phase(self):
        # Direct product sum, including a non-sinusoidal real distance term.
        for sign in (1,-1):
            values = []
            for i in range(96):
                m = (i+.5)*ss.STEP
                arc = ss.local(m)[0]
                for j in range(37):
                    e = 2*math.tau*j/37-m
                    values.append(complex(math.cos(3*m)+.1*math.sin(m),arc)*cmath.exp(-1j*sign*e))
            self.assertLess(abs(sum(values)/len(values)),1e-14)

    def test_range_invariant(self):
        for group in self.external['paired'].values():
            joint = group['E']['joint']
            p,n = (complex(*joint[k]) for k in ('positive','negative'))
            minimum = abs(p-n.conjugate())/math.sqrt(2)
            optimum = (p+n.conjugate())/2
            self.assertAlmostEqual(minimum,group['E']['minimum_pair_error_if_zero_angle'])
            self.assertAlmostEqual(minimum,math.hypot(abs(p-optimum),abs(n-optimum.conjugate())))
            self.assertGreater(minimum,.015)

    def test_archive(self):
        daily = self.external['daily']
        self.assertEqual(daily['samples'],189926)
        self.assertEqual(sum(w['samples'] for w in self.external['paired'].values()),14841)
        prior = json.loads((ROOT/'ss-lunar-velocity/comparison.json').read_text())['daily']
        for key in ss.FREQ:
            self.assertAlmostEqual(daily[key]['log_path_speed'],prior[key]['path_speed_term'],11)
            for sign in ('positive_size','negative_size'):
                self.assertAlmostEqual(daily[key]['joint'][sign],prior[key]['position'][sign],11)
        self.assertAlmostEqual(external.angular_step(357.,10.),13.)

    def test_diagnostics(self):
        with self.assertLogs('ss.mandocca',level='ERROR'):
            with self.assertRaisesRegex(ValueError,'BAD_RATE_INPUT'):
                ss.local(float('nan'))
            with self.assertRaisesRegex(ValueError,'BAD_GRID'):
                ss.derive(parts=0)
