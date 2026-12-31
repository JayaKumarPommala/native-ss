import importlib.util
import json
import math
import tempfile
import unittest
from fractions import Fraction
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('common_frame',ROOT/'benchmarks/ss-common-frame-phase-audit.py')
audit=importlib.util.module_from_spec(spec);spec.loader.exec_module(audit)

class CommonFramePhaseTest(unittest.TestCase):
    def test_reference_solar_frame_is_rotation_invariant(self):
        sun=[3.,4.,0.];v=[-2.,5.,0.]
        def rotate(a):
            c,s=math.cos(a),math.sin(a)
            return lambda q:[c*q[0]-s*q[1],s*q[0]+c*q[1],q[2]]
        x=audit.solar_frame(sun,v)
        R=rotate(1.7);y=audit.solar_frame(R(sun),R(v))
        for a,b in zip(x,y):self.assertAlmostEqual(a,b,places=12)
        self.assertAlmostEqual(audit.solar_frame(sun,sun)[1],0,places=12)

    def test_kali_anchor_and_fractional_time(self):
        epoch=audit.epoch_rules.AXES['R94_NOMINAL_JD']
        self.assertEqual(audit.independent_mean(epoch,'Sun'),0)
        self.assertEqual(audit.independent_mean(epoch,'Moon'),0)
        self.assertEqual(audit.independent_mean(epoch,'Moon.apsis'),90)
        self.assertEqual(audit.independent_mean(epoch,'Rahu'),180)
        self.assertEqual(audit.independent_mean(epoch,'Sun.apsis'),Fraction(7713,100))
        self.assertNotEqual(audit.independent_mean(epoch+Fraction(1,4),'Moon'),0)

    def test_all_four_clock_phase_and_frame_results(self):
        with tempfile.TemporaryDirectory() as d:
            log=Path(d)/'trace.jsonl';result=audit.run(log)
            self.assertEqual(result,json.loads((ROOT/'research/ss-accuracy/SS_COMMON_FRAME_PHASE_AUDIT.json').read_text()))
            self.assertEqual(len(result['events']),4)
            self.assertFalse(result['baseline_changed'])
            self.assertFalse(result['source_constants_changed'])
            for e in result['events']:
                self.assertLess(abs(e['independent_root_minus_existing_seconds']),0.001)
                self.assertLess(e['max_independent_state_difference_arcsec'],0.001)
                self.assertLess(abs(e['direct_phase_residual_at_existing_root_arcsec']),0.001)
                self.assertEqual(e['frame']['plane'],'JPL_ECLIPTIC_J2000_ASSUMED_SHARED')
            self.assertGreater(len(log.read_text().splitlines()),4)
