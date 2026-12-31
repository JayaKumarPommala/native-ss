import copy
import importlib.util
import json
import math
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from ss_accuracy import api, observation_frame_v2 as guard

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('frame_guard_bench',ROOT/'benchmarks/ss-frame-guard-four-eclipses.py')
bench=importlib.util.module_from_spec(spec);spec.loader.exec_module(bench)

class FrameGuardTest(unittest.TestCase):
    def setUp(self):
        self.args=json.loads((ROOT/'examples/ss_reference_lunar_holdouts.json').read_text())['arguments']
        anchor=self.args['anchor'];metadata=self.args['metadata']
        self.args['reference_frame']={'jd_nominal_ut':anchor['jd_nominal_ut'],'coordinate_frame':metadata['frame_convention'],
            'sun_latitude_arcmin':0.0,'sun_latitude_uncertainty_arcmin':0.05,
            'source':anchor['source'],'input_kind':'EPHEMERIS_REFERENCE'}
    def test_matching_trial_is_conditional_and_preserves_four_states(self):
        output=guard.predict_lunar_holdouts(**self.args)
        self.assertEqual(output['status'],'COMPUTED')
        self.assertEqual(output['frame_check']['status'],'ZERO_CONSISTENT_NOT_FRAME_CERTIFIED')
        self.assertEqual(len(output['result']['events']),4)
        self.assertEqual(output['result']['initialization']['input_kind'],'EPHEMERIS_REFERENCE')
    def test_nonzero_sun_refused_before_initialization(self):
        request=copy.deepcopy(self.args);request['reference_frame']['sun_latitude_arcmin']=19.4012
        with patch.object(guard.legacy,'predict_lunar_holdouts',side_effect=AssertionError('initializer must not run')):
            out=guard.predict_lunar_holdouts(**request)
        self.assertEqual(out['status'],'FRAME_INCONSISTENT');self.assertEqual(out['events'],[])
        self.assertIsNone(out['initialization'])
        request['reference_frame']['sun_latitude_arcmin']=-19.4012
        self.assertEqual(guard.predict_lunar_holdouts(**request)['status'],'FRAME_INCONSISTENT')
    def test_missing_or_mismatched_frame_and_time_are_rejected(self):
        r=copy.deepcopy(self.args);del r['reference_frame']['sun_latitude_arcmin']
        with self.assertRaises(ValueError):guard.predict_lunar_holdouts(**r)
        r=copy.deepcopy(self.args);r['reference_frame']['coordinate_frame']='different plane'
        with self.assertRaises(ValueError):guard.predict_lunar_holdouts(**r)
        r=copy.deepcopy(self.args);r['reference_frame']['jd_nominal_ut']='2460000'
        with self.assertRaises(ValueError):guard.predict_lunar_holdouts(**r)
        for x in (-1,float('nan'),True):
            r=copy.deepcopy(self.args);r['reference_frame']['sun_latitude_uncertainty_arcmin']=x
            with self.assertRaises(ValueError):guard.predict_lunar_holdouts(**r)
    def test_api_legacy_warns_and_v2_requires_evidence(self):
        legacy=copy.deepcopy(self.args);del legacy['reference_frame']
        req={'mode':'source_accuracy','profile':'SS_OBSERVATION_HOLDOUT_V1','operation':'predict_lunar_holdouts','arguments':legacy}
        result=api.run_accuracy_request(req)
        self.assertEqual(result['reference_frame_guard'],'NOT_CHECKED_LEGACY_PROFILE_USE_SS_OBSERVATION_HOLDOUT_V2')
        req['profile']=guard.PROFILE
        with self.assertRaises(TypeError):api.run_accuracy_request(req)
        req['arguments']=self.args
        self.assertEqual(api.run_accuracy_request(req)['result']['frame_check']['status'],'ZERO_CONSISTENT_NOT_FRAME_CERTIFIED')
    def test_reproducible_four_eclipses_and_direction_invariance(self):
        with tempfile.TemporaryDirectory() as d:
            out=bench.run(Path(d)/'log.jsonl')
            self.assertEqual(out,json.loads((ROOT/'research/ss-accuracy/SS_FRAME_GUARD_FOUR_ECLIPSES.json').read_text()))
            self.assertEqual(out['ss_table_tilt_result']['status'],'FRAME_INCONSISTENT')
            self.assertEqual(out['classification_matches'],4)
            self.assertFalse(out['source_constants_changed']);self.assertFalse(out['baseline_changed'])
            self.assertTrue(56<out['physical_reference_moon_antisun_separation_arcmin']<57)
            self.assertTrue(all(e['conditional_category_match'] for e in out['four_eclipses']))
