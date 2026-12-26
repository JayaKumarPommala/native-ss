import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from ss_accuracy import diagnostics as diag, ss_v9 as v
from ss_accuracy.api import run_accuracy_request
from test_ss_accuracy09 import steps


class SourceDiagnostics(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name)/'events.jsonl'
        self.request = dict(mode='source_accuracy',profile=v.PROFILE,
                            operation='engine_execute',arguments={'steps':steps()[:1]})

    def records(self):
        return [json.loads(line) for line in self.path.read_text().splitlines()]

    def test_no_output_change(self):
        expected = run_accuracy_request(self.request)
        with diag.json_log(self.path):
            self.assertEqual(expected,run_accuracy_request(self.request))
        records = self.records()
        self.assertEqual([r['event'] for r in records],['step.done','request.done'])
        self.assertEqual(records[0]['request_id'],records[1]['request_id'])
        self.assertIn('elapsed_ns',records[0])
        with self.assertRaises(FileExistsError), diag.json_log(self.path):
            self.fail('old log was reopened')

    def test_dependency_failure_preserves_exception(self):
        self.request['arguments']['steps'][0]['arguments'] = {'x':{'$result':'confidential','path':[]}}
        with diag.json_log(self.path), self.assertRaisesRegex(ValueError,'earlier resolved step'):
            run_accuracy_request(self.request)
        step,request = self.records()
        self.assertEqual(step['stage'],'dependency')
        self.assertEqual(step['event'],'step.error')
        self.assertEqual(step['request_id'],request['request_id'])
        self.assertNotIn('confidential',self.path.read_text())

    def test_operation_and_serialization(self):
        op = self.request['arguments']['steps'][0]['operation']
        def fail(**kwargs):
            raise ArithmeticError('private message')
        with diag.json_log(self.path):
            with patch.dict(v.OPERATORS,{op:fail}), self.assertRaises(ArithmeticError):
                run_accuracy_request(self.request)
            with patch.dict(v.OPERATORS,{op:lambda **kw:float('nan')}), self.assertRaises(ValueError):
                run_accuracy_request(self.request)
        records = self.records()
        self.assertEqual(records[0]['stage'],'operation')
        self.assertEqual(records[-1]['stage'],'serialization')
        self.assertNotIn('private message',self.path.read_text())

    def test_classification_is_distinct(self):
        markers = list(diag.limit_paths({'classification':'PARTIAL','nested':[{'status':'NO_SEED'}]},v.LIMITS))
        self.assertEqual([r['kind'] for r in markers],['classification','source_limit'])
        self.assertEqual(markers[-1]['path'],'$.nested[0].status')
        candidate = list(diag.limit_paths({'candidate':'PARTIAL_CANDIDATE'},v.LIMITS))
        self.assertEqual(candidate[0]['kind'],'candidate')
