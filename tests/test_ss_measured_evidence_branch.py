import importlib.util
import json
import tempfile
import unittest
from pathlib import Path
from ss_accuracy import api, observation_holdout as h, r94_workflows as r

ROOT=Path(__file__).resolve().parents[1]
s=importlib.util.spec_from_file_location('evidence_audit',ROOT/'benchmarks/ss-measured-evidence-branch-audit.py')
audit=importlib.util.module_from_spec(s);s.loader.exec_module(audit)

class MeasuredBranchTest(unittest.TestCase):
    def setUp(self):
        self.meta={'frame_convention':'test common frame','time_convention':'nominal JD','uncertainty_description':'explicit synthetic bounds'}
        def sample(jd,beta,error=0.1,terr=1):
            return {'jd_nominal_ut':jd,'latitude_arcmin':beta,'latitude_uncertainty_arcmin':error,'time_uncertainty_seconds':terr,'source':'synthetic test','input_kind':'SYNTHETIC'}
        self.neg=sample('2460000',-2);self.pos=sample('2460000.2',2);self.sample=sample
    def run_branch(self,samples):
        return h.infer_branch_from_signed_crossing(r.AXIS,samples=samples,metadata=self.meta)
    def test_signed_crossing_branch_both_directions(self):
        self.assertEqual(self.run_branch([self.neg,self.pos])['branch'],'ASCENDING')
        p=self.sample('2460000',2);n=self.sample('2460000.2',-2)
        self.assertEqual(self.run_branch([p,n])['branch'],'DESCENDING')
        self.assertEqual(self.run_branch([self.neg,self.pos])['status'],'CONDITIONAL_BRANCH')
        req={'mode':'source_accuracy','profile':h.PROFILE,'operation':'infer_branch_from_signed_crossing',
             'arguments':{'axis':r.AXIS,'samples':[self.neg,self.pos],'metadata':self.meta}}
        self.assertEqual(api.run_accuracy_request(req)['result']['branch'],'ASCENDING')
    def test_uncertain_sign_time_overlap_and_wrong_data_are_not_guessed(self):
        uncertain=self.sample('2460000.2',0.05,error=0.1)
        self.assertEqual(self.run_branch([self.neg,uncertain])['status'],'INDETERMINATE')
        overlap=self.sample('2460000.00001',2,terr=1)
        self.assertEqual(self.run_branch([self.neg,overlap])['reason'],'time intervals overlap')
        with self.assertRaises(ValueError):self.run_branch([self.neg,self.sample('2460002',2)])
        data=json.loads(audit.MEASURED.read_text())
        with self.assertRaises(ValueError):self.run_branch(data['measured_entries'][:2])
    def test_observed_evidence_cannot_be_confused_with_anchor(self):
        data=json.loads(audit.MEASURED.read_text());summary=audit.validate_craters(data)
        self.assertEqual(summary['entries'],24);self.assertEqual(summary['exits'],7)
        self.assertFalse(summary['usable_as_initializer'])
        with tempfile.TemporaryDirectory() as d:
            result=audit.run(Path(d)/'trace.jsonl')
            stored=json.loads((ROOT/'research/ss-accuracy/SS_MEASURED_EVIDENCE_BRANCH_AUDIT.json').read_text())
            self.assertEqual(result,stored)
            self.assertFalse(result['measured_evidence']['used_to_initialize'])
            self.assertEqual(result['reference_branch']['branch'],'ASCENDING')
            self.assertEqual(result['conditional_classification_agreements'],4)
            self.assertEqual(result['alternative_descending_agreements'],0)
            self.assertGreater(result['timing']['minimum_possible_maximum_error_for_one_uniform_label_shift_minutes'],54)
            self.assertFalse(result['constants_changed']);self.assertFalse(result['baseline_changed'])
