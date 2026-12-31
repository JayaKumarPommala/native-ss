import copy
import importlib.util
import json
import tempfile
import unittest
from fractions import Fraction
from pathlib import Path
from ss_accuracy import api, measured_epoch as gate, observational_intersections as obs, r94_workflows as r
from ss_recovered import ss_source_eclipse_rules as iv

ROOT=Path(__file__).resolve().parents[1]
s=importlib.util.spec_from_file_location('independent_epoch_bench',ROOT/'benchmarks/ss-independent-epoch-four-eclipses.py')
bench=importlib.util.module_from_spec(s);s.loader.exec_module(bench)

class IndependentEpochTest(unittest.TestCase):
    def test_real_crater_evidence_cannot_become_lunar_anchor(self):
        e=json.loads((ROOT/'research/ss-accuracy/MEASURED_CRATER_2022_TESKE.json').read_text())
        out=gate.predict_from_measured_epoch(r.AXIS,evidence=e,windows=[])
        self.assertEqual(out['status'],'BLOCKED_INCOMPLETE_MEASURED_STATE');self.assertEqual(out['events'],[])
        self.assertIn('signed geocentric lunar latitude',out['missing'])
        self.assertEqual(gate.predict_from_measured_epoch(r.AXIS,evidence={'evidence_type':'EPHEMERIS_REFERENCE'},windows=[])['status'],'BLOCKED_UNSUPPORTED_EVIDENCE')
    def test_unverified_claim_and_uncertainty_never_reported_certified(self):
        t=Fraction('2460246.3');core=obs._AnchoredCore('UNVE_R94_DECLARED',1.2,-2.3,manda_witness='UNVE_R94_DECLARED')
        sun=core.corrected(t,'Sun')['longitude_deg'];moon=core.corrected(t,'Moon')['longitude_deg'];node=core.corrected(t,'Rahu')['longitude_deg']
        # Simulated values intentionally labelled as a hypothetical claimant,
        # never used as historical observations or an astronomical benchmark.
        anchor={'jd_nominal_ut':str(t),'moon_minus_sun_deg':obs._wrap(moon-sun),'moon_latitude_arcmin':iv.lunar_latitude_for_core(core,moon,node),
                'latitude_direction':'ASCENDING' if abs(obs._wrap(moon-node))<90 else 'DESCENDING','source':'SIMULATED_TEST_ONLY','input_kind':'MEASURED'}
        metadata={'frame_convention':'synthetic model plane','time_convention':'synthetic JD','uncertainty_description':'synthetic numerical bounds'}
        ref={'jd_nominal_ut':str(t),'coordinate_frame':metadata['frame_convention'],'sun_latitude_arcmin':0,'sun_latitude_uncertainty_arcmin':0.1,'source':'SIMULATED_TEST_ONLY','input_kind':'MEASURED'}
        e={'evidence_type':'MEASURED_GEOCENTRIC_RELATIVE_STATE','anchor':anchor,'reference_frame':ref,'metadata':metadata,
           'uncertainties':{'time_seconds':1,'moon_sun_longitude_deg':0.01,'moon_latitude_arcmin':0.1},'branch_source':'SIMULATED_TEST_ONLY'}
        w=[{'id':'synthetic holdout','start':'2460255','end':'2460280'}]
        req={'mode':'source_accuracy','profile':gate.PROFILE,'operation':'predict_from_measured_epoch','arguments':{'axis':r.AXIS,'evidence':e,'windows':w}}
        out=api.run_accuracy_request(req)['result'];self.assertEqual(out['status'],'COMPUTED')
        self.assertEqual(out['provenance_review'],'CALLER_DECLARED_NOT_INDEPENDENTLY_AUTHENTICATED')
        self.assertEqual(out['uncertainty_propagation'],'NOT_IMPLEMENTED')
        bad=copy.deepcopy(e);bad['anchor']['input_kind']='EPHEMERIS_REFERENCE'
        with self.assertRaises(ValueError):gate.predict_from_measured_epoch(r.AXIS,evidence=bad,windows=w)
        bad=copy.deepcopy(e);bad['uncertainties']['time_seconds']=-1
        with self.assertRaises(ValueError):gate.predict_from_measured_epoch(r.AXIS,evidence=bad,windows=w)
    def test_replay_does_not_claim_measured_validation(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);out=bench.run(p/'measured.jsonl',p/'reference.jsonl')
            self.assertEqual(out,json.loads((ROOT/'research/ss-accuracy/SS_INDEPENDENT_EPOCH_FOUR_ECLIPSES.json').read_text()))
            self.assertEqual(out['independent_measured_holdout_count'],0)
            self.assertEqual(out['nasa_reference_holdout_count'],4)
            self.assertEqual(out['measured_epoch']['status'],'BLOCKED_INCOMPLETE_MEASURED_STATE')
            self.assertEqual(out['nasa_reference_only_control']['classification_matches'],4)
            self.assertFalse(out['constants_changed']);self.assertFalse(out['baseline_changed'])
            self.assertTrue((p/'measured.jsonl').exists());self.assertTrue((p/'reference.jsonl').exists())
