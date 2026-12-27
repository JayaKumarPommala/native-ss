"""Offline mandocca checks, including injected failures and independent phase sums."""
import cmath
import csv
from fractions import Fraction as Q
import json
import math
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

HERE = Path(__file__).resolve().parents[1]/'benchmarks/ss-mandocca'
with patch.dict(sys.modules):
    sys.path.insert(0,str(HERE))
    try:
        import diagnostics as diag
        import displacement as d
        import score as sc
    finally:
        sys.path.pop(0)


def read(name):
    return json.loads((HERE/name).read_text())


class MandoccaTests(unittest.TestCase):
    def test_freeze_and_failure_logging(self):
        self.assertEqual(diag.verify(),read('native.json')['base'])
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            with self.assertLogs(diag.LOG,level='ERROR') as records:
                with self.assertRaisesRegex(ValueError,'FROZEN_FILE_MISSING'):
                    diag.verify(root)
                first = root/next(iter(read('freeze.json')['sha256']))
                first.parent.mkdir(parents=True)
                first.write_bytes(b'injected')
                with self.assertRaisesRegex(ValueError,'FROZEN_FILE_CHANGED'):
                    diag.verify(root)
                with self.assertRaisesRegex(ValueError,'MANIFEST_CHANGED'):
                    diag.verify(root,first)
                with self.assertRaisesRegex(ValueError,'E_PHASE_MISMATCH'):
                    with diag.stage('angle_check'):
                        d.angle_phase(5,10,0)
                with self.assertRaisesRegex(ValueError,'NONFINITE'):
                    d.transfer(lambda _:math.nan)
                with self.assertRaisesRegex(ValueError,'APOGEE_BRACKET'):
                    sc.peak(lambda t:t,0.,1.)
                with self.assertRaisesRegex(ValueError,'APOGEE_RANK'):
                    d.harmonic([dict(axis_deg=10,offset_deg=2)]*5)
            self.assertEqual([json.loads(r.getMessage())['event'] for r in records.records],
                ['FROZEN_FILE_MISSING','FROZEN_FILE_CHANGED','MANIFEST_CHANGED',
                 'E_PHASE_MISMATCH','FAILED','NONFINITE','APOGEE_BRACKET','APOGEE_RANK'])

    def test_angular_shift_identity(self):
        # A nonsinusoidal displacement taking whole grid steps. Direct calculation
        # reindexes the full nonlinear table for each solar angle independently.
        n = 96
        z = [d.signal(Q(360*j,n),d.mk.TABLE) for j in range(n)]
        a,b = d.modes(z,[math.tau*j/n for j in range(n)])
        for offsets in ([0]*n, [(j*j+3*j)%17-8 for j in range(n)], [2*j for j in range(n)]):
            plus = minus = 0j
            for j,offset in enumerate(offsets):
                for k in range(n):
                    u = cmath.exp(1j*math.tau*(k-2*j)/n)
                    value = z[(k-offset)%n]
                    plus += value*u.conjugate()
                    minus += value*u
            g = d.transfer(lambda x:math.tau*offsets[round(n*x/math.tau)%n]/n,n)
            self.assertLess(abs(g),1+1e-12)
            self.assertLess(abs(plus/n**2-a*g),1e-12)
            self.assertLess(abs(minus/n**2-b*g.conjugate()),1e-12)

    def test_bounds_and_tables(self):
        archive = read('native.json')
        for w,c in archive['carriers'].items():
            coarse = d.carrier(w,384)
            self.assertLess(abs(coarse['positive_size']-c['positive_size']),coarse['quadrature_bound'])
            self.assertLess(c['positive_upper'],.000294)
            for profile in d.mk.COUNTS:
                t = d.theory(w,c,profile)
                self.assertEqual(t['trials']['received']['positive_size'],0)
                for name in ('along','across'):
                    row = t['trials'][name]
                    self.assertAlmostEqual(row['positive_size']/row['negative_size'],c['rotation_ratio'],places=12)
                    self.assertAlmostEqual(row['longitude_deg'],
                        archive['balanced'][w][profile]['trials'][name]['longitude_deg'],places=11)
            # Both angular directions maximize radius at the true apogee, not perigee.
            self.assertAlmostEqual(d.signal(Q(180),w).real,math.log(49/45),places=13)
            self.assertAlmostEqual(d.signal(Q(0),w).real,math.log(41/45),places=13)

    def test_archived_series(self):
        saved = read('native.json')
        prior = json.loads((HERE.parent/'ss-lunar-turns/comparison.json').read_text())
        for y,window in saved['windows'].items():
            for trial,source in [('received','ss'),('swiss','swiss')]:
                value = window['trials'][trial] if trial=='received' else read('comparison.json')['windows'][y]
                for sign in ['positive','negative']:
                    self.assertLess(abs(complex(*value[sign])-complex(*prior['windows'][y][source]['E'][sign])),1e-12)
            for name,sign in d.SIGNS.items():
                fit = d.native_peaks(int(y),sign,d.angular_response('REPOSITORY'))
                self.assertAlmostEqual(fit['amplitude_deg'],window['trials'][name]['apogees']['amplitude_deg'],places=10)
            for jd,_ in list(d.rs.grid(int(y)))[::500]:
                m,_,_,_ = d.at_date(jd)
                v = d.mk.state(jd-d.ph.AXIS,'REPOSITORY')
                self.assertLess(abs(d.signal(m,d.mk.TABLE)-
                    complex(math.log(v['karna']/d.mk.R),math.radians(v['manda_deg']))),1e-12)

    def test_swiss_replay(self):
        ref = read('comparison.json')
        with self.assertLogs(diag.LOG,level='WARNING'):
            replay = sc.review(read('native.json'))
        self.assertTrue(replay['insufficient'])
        self.assertEqual(replay['samples'],189926)
        self.assertAlmostEqual(replay['mean_positive'],ref['archive']['mean_positive'],places=12)
        with (HERE/'apogees.csv').open() as f:
            rows = [{k:float(v) for k,v in row.items()} for row in csv.DictReader(f)]
        self.assertEqual(len(rows),795)
        for year,window in ref['windows'].items():
            subset = [r for r in rows if r['year']==int(year)]
            for r in subset:
                _,_,x,_ = d.at_date(Q(str(r['jd_ut'])))
                self.assertAlmostEqual(float(2*x%360),r['axis_deg'],places=10)
                self.assertAlmostEqual((r['moon_deg']-r['mean_apogee_deg']+180)%360-180,r['offset_deg'],places=10)
            fit = d.harmonic(subset)
            self.assertAlmostEqual(fit['amplitude_deg'],window['apogees']['amplitude_deg'],places=10)
            self.assertTrue(4.5<fit['amplitude_deg']<4.55)

    def test_audit_log(self):
        for name in ('native','comparison'):
            events = [json.loads(v) for v in (HERE/(name+'.jsonl')).read_text().splitlines()]
            self.assertFalse(any(r['level']=='ERROR' for r in events))
            self.assertEqual(sum(r['event']=='FREEZE_VERIFIED' for r in events),2)
            self.assertEqual(events[-1]['event'],'PASS')
