import importlib.util
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location('kali_drift_holdout', ROOT/'benchmarks/ss-kali-drift-holdout.py')
m = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(m)


class KaliDriftHoldout(unittest.TestCase):
    def test_reference_node_orientation(self):
        self.assertAlmostEqual(m.node([1, 0, 0, 0, 1, 1]), 0.0)
        self.assertAlmostEqual(m.node([0, 1, 0, -1, 0, 1]), 90.0)
        with self.assertRaises(ValueError):
            m.node([1, 0, 0, 0, 1, 0])

    def test_training_fit_and_angular_branch_guard(self):
        training = [{'year':1400, 'phase_deg':1.0}, {'year':1500, 'phase_deg':2.0},
                    {'year':1600, 'phase_deg':3.0}]
        fit=m.linear_fit(training,'phase_deg')
        self.assertAlmostEqual(fit['slope_deg_per_century'],1.0)
        self.assertAlmostEqual(m.predicted(fit,1700),4.0)
        with self.assertRaises(ValueError):
            m.linear_fit([{'year':1400,'phase_deg':179}, {'year':1500,'phase_deg':-179}], 'phase_deg')

    def test_declared_split_and_source_identity(self):
        data=json.loads(m.INPUT.read_text())
        self.assertEqual(len(data['training']),96)
        self.assertEqual(len(data['holdout']),433)
        self.assertTrue(all(2232400 <= row['jd_ut'] < 2415385.5 for row in data['training']))
        self.assertTrue(all(2451544.5 <= row['jd_ut'] < 2461406.5 for row in data['holdout']))
        core=m.r.Core(m.WITNESS,manda_witness=m.WITNESS)
        for row in (data['training'][0],data['training'][-1],data['holdout'][-1]):
            result=m.compare(core,row)
            self.assertAlmostEqual(m.wrap(result['phase_deg'] - result['node_sun_deg'] - result['moon_node_deg']),0.0,places=8)
        self.assertEqual(core.reduced(m.r.EPOCH)['Rahu'],180.0)
        self.assertEqual(core.reduced(m.r.EPOCH)['Moon.apsis'],90.0)


if __name__=='__main__':
    unittest.main()
