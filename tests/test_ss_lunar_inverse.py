"""Offline reproduction of the inverse lunar experiment."""
import cmath
import csv
import importlib.util
import json
import math
from pathlib import Path
import unittest

HERE = Path(__file__).resolve().parents[1]/'benchmarks/ss-lunar-inverse'
spec = importlib.util.spec_from_file_location('lunar_experiment',HERE/'invert.py')
inv = importlib.util.module_from_spec(spec)
spec.loader.exec_module(inv)


def read(name):
    with (HERE/(name+'.csv')).open() as f:
        return list(csv.DictReader(f))


class InverseTest(unittest.TestCase):
    def test_sign_scale_phase(self):
        angles = [math.tau*i/50 for i in range(1001)]
        values = [11+3*math.cos(a)-2*math.sin(a) for a in angles]
        self.assertLess(abs(inv.coefficient(values,angles)-(3+2j)),1e-12)
        # Independent arbitrary orientation and both sidebands.
        u = [x*1.932 for x in angles]
        main,lower,upper = .08+.03j,.002-.001j,.0001+.0002j
        v = [(cmath.exp(1j*x)*(main+lower*cmath.exp(-1j*y)+upper*cmath.exp(1j*y))).imag
             for x,y in zip(u,angles)]
        for actual,expected in zip(inv.latitude_modes(u,angles,v),(main,lower,upper)):
            self.assertLess(abs(actual-expected),1e-13)
        for phase in (1.,2.,3.):
            rot = cmath.exp(1j*phase)
            self.assertLess(abs(inv.tilt(main,lower)-inv.tilt(rot*main,rot*lower)),1e-14)

    def test_rejection(self):
        with self.assertRaises(ValueError):
            inv.latitude_modes([1.]*30,[0.]*30,[0.]*30)
        with self.assertRaises(ValueError):
            inv.calibrate(dict(radius=0.,longitude=1.))
        with self.assertRaises(ValueError):
            inv.tilt(0,0)
        for rows in ([(i,2.,0.,0.,5.) for i in range(4)],
                     [(i,2.,0.,1.,5.) for i in [0,1,3]]):
            with self.assertRaises(ValueError):
                inv.measure(rows)

    def test_paired_controls_and_training(self):
        training = inv.measure(inv.archive(inv.TRAIN,'swiss'))
        gain = inv.calibrate(training)
        self.assertEqual(training['samples'],2474)
        self.assertEqual(read('calibration'),[r for r in read('matched') if r['year']=='2011'])
        self.assertAlmostEqual(abs(gain),2.265274604,places=8)
        for name,source in [('native','ss'),('matched','swiss')]:
            for row in read(name):
                yr = int(row['year'])
                actual = inv.record(yr,inv.measure(inv.archive(yr,source)),gain)
                for k,v in actual.items():
                    self.assertAlmostEqual(v,float(row[k]),places=10)
        # Replacing the score channels cannot change either reconstruction.
        data = inv.measure(inv.archive(2021,'swiss'))
        altered = dict(data,longitude=0j,pole=0j)
        for k in ('range_deg','latitude_deg'):
            self.assertEqual(inv.score(data,gain)[k],inv.score(altered,gain)[k])

    def test_decades(self):
        report = json.loads((HERE/'summary.json').read_text())
        self.assertIsNone(report['historical_amplitudes_deg'])
        gain = complex(report['empirical_gain']['real'],report['empirical_gain']['imag'])
        tests = read('decades')
        self.assertEqual(tuple(int(r['year']) for r in tests),inv.TEST)
        replay = []
        for r in tests:
            year = int(r['year'])
            self.assertTrue(year+10<=inv.TRAIN or year>=inv.TRAIN+10)
            self.assertEqual(int(r['samples']),inv.start(year+10)-inv.start(year))
            data = {k:complex(float(r[k+'_real']),float(r[k+'_imag']))
                    for k in ('longitude','pole','radius','main','lower','upper')}
            replay.append(inv.record(year,dict(samples=int(r['samples']),**data),gain))
            for k,x in replay[-1].items():
                self.assertAlmostEqual(x,float(r[k]),places=12)
        checked = inv.summarize(replay)
        self.assertEqual(checked['samples'],189926)
        for k,v in checked.items():
            if isinstance(v,dict):
                for metric,x in v.items():
                    self.assertAlmostEqual(x,report['swiss'][k][metric],places=12)
        self.assertLess(checked['range_vector_error_deg']['max'],.00036)
        self.assertLess(checked['latitude_vector_error_deg']['max'],.00042)
        self.assertGreater(checked['square_vector_error_deg']['min'],.035)
