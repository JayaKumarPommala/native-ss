import importlib.util
import json
import math
import tempfile
import unittest
from fractions import Fraction
from pathlib import Path
from ss_accuracy import api, eclipse_intersections, observation_holdout as h, observational_intersections as o, r94_workflows as r
from ss_recovered import ss_source_eclipse_rules as iv

ROOT=Path(__file__).resolve().parents[1]
s=importlib.util.spec_from_file_location('pilot',ROOT/'benchmarks/ss-observation-four-holdout.py')
pilot=importlib.util.module_from_spec(s);s.loader.exec_module(pilot)

class ObservationHoldoutTest(unittest.TestCase):
    def setUp(self):
        t=Fraction('2460246.3');core=o._AnchoredCore('UNVE_R94_DECLARED',1.2,-2.3,manda_witness='UNVE_R94_DECLARED')
        sun=core.corrected(t,'Sun')['longitude_deg'];moon=core.corrected(t,'Moon')['longitude_deg'];node=core.corrected(t,'Rahu')['longitude_deg']
        self.anchor={'jd_nominal_ut':str(t),'moon_minus_sun_deg':o._wrap(moon-sun),'moon_latitude_arcmin':iv.lunar_latitude_for_core(core,moon,node),'latitude_direction':'ASCENDING' if abs(o._wrap(moon-node))<90 else 'DESCENDING','source':'Synthetic source-model test, not measured','input_kind':'SYNTHETIC'}
        self.metadata={'frame_convention':'synthetic source plane','time_convention':'synthetic nominal clock','uncertainty_description':'exact simulation'}
        self.windows=[{'id':'one','start':'2460255','end':'2460280'}]
    def test_api_recovers_synthetic_state_and_preserves_source(self):
        args={'axis':r.AXIS,'anchor':self.anchor,'metadata':self.metadata,'windows':self.windows}
        result=api.run_accuracy_request({'mode':'source_accuracy','profile':h.PROFILE,'operation':'predict_lunar_holdouts','arguments':args})['result']
        self.assertEqual(result['status'],'COMPUTED')
        self.assertEqual(result['provenance_status'],'CALLER_DECLARED_NOT_INDEPENDENTLY_VERIFIED')
        self.assertAlmostEqual(result['initialization']['moon_mean_phase_offset_deg'],1.2,places=7)
        self.assertAlmostEqual(result['initialization']['lunar_node_phase_offset_deg'],-2.3,places=7)
        self.assertEqual(r.Core('UNVE_R94_DECLARED').kernel.laws['Rahu'].rate,r.RATES['Rahu']*3600)
        self.assertLess(abs(result['events'][0]['moon_minus_sun_phase_residual_deg']),1e-6)
    def test_leakage_missing_context_and_overlapping_windows_rejected(self):
        kwargs={'axis':r.AXIS,'anchor':self.anchor,'metadata':self.metadata,'windows':self.windows}
        with self.assertRaises(ValueError):h.predict_lunar_holdouts(**{**kwargs,'windows':[{'id':'bad','start':'2460240','end':'2460250'}]})
        with self.assertRaises(ValueError):h.predict_lunar_holdouts(**{**kwargs,'windows':[{'id':'bad','start':'2460255','end':'2460280','reference':'TOTAL'}]})
        with self.assertRaises(ValueError):h.predict_lunar_holdouts(**{**kwargs,'metadata':{'frame_convention':'x'}})
        with self.assertRaises(ValueError):h.predict_lunar_holdouts(**{**kwargs,'windows':[self.windows[0],{'id':'two','start':'2460270','end':'2460290'}]})
    def test_pilot_both_branches_and_reference_only_labels(self):
        with tempfile.TemporaryDirectory() as d:
            result=pilot.plain(pilot.run(Path(d)/'log.jsonl'))
            stored=json.loads((ROOT/'research/ss-accuracy/SS_OBSERVATION_FOUR_HOLDOUT.json').read_text())
            self.assertEqual(result,stored)
            self.assertEqual(result['status'],'REFERENCE_INITIALIZED_PILOT_NOT_MEASURED_VALIDATION')
            self.assertEqual([x['branch'] for x in result['cases']],['ASCENDING','DESCENDING'])
            self.assertEqual([x['classification_agreements'] for x in result['cases']],[4,0])
            self.assertAlmostEqual(result['projection']['sun_latitude_arcmin'],0,places=9)
            self.assertFalse(result['constants_changed'])
            self.assertFalse(result['baseline_changed'])
            self.assertTrue(all(len(x['results'])==4 for x in result['cases']))
