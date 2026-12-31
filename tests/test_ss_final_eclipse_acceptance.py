import importlib.util
import json
import math
import tempfile
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
s=importlib.util.spec_from_file_location('final_eclipse_acceptance',ROOT/'benchmarks/ss-final-eclipse-acceptance.py')
audit=importlib.util.module_from_spec(s);s.loader.exec_module(audit)

class FinalEclipseAcceptanceTest(unittest.TestCase):
    def test_acceptance_replays_and_fails_closed_on_classification(self):
        with tempfile.TemporaryDirectory() as d:
            log=Path(d)/'trace.jsonl'
            result=audit.run(log)
            expected=json.loads((ROOT/'research/ss-accuracy/SS_FINAL_ECLIPSE_ACCEPTANCE.json').read_text())
            self.assertEqual(result,expected)
            self.assertEqual(result['gate_status'],'NOT_ACCEPTED_FOR_FOUR_ECLIPSE_ACCURACY')
            self.assertEqual(result['classification_match_count'],0)
            self.assertEqual(result['classification_disagreement_count'],4)
            self.assertFalse(result['constants_changed'])
            self.assertFalse(result['baseline_changed'])
            historical=result['historical_example']
            self.assertEqual(historical['strict']['status'],'BLOCKED_CALENDAR_CONFLICT')
            self.assertEqual(historical['stage_counts'],{'PASS':26,'CONDITIONAL_PASS':6,'DISAGREES':2})
            self.assertEqual(historical['strict']['calendar']['literal_minus_printed_days'],1)
            self.assertTrue(math.isclose(historical['conditional']['contact_arithmetic']['computed_square_arcmin2'],(27+55/60)**2,abs_tol=1e-9))
            self.assertEqual([e['id'] for e in result['events']],list(audit.DATES))
            rows=result['events']
            self.assertGreater(rows[0]['source_minimum_outer_margin_arcmin'],0)
            self.assertGreater(rows[1]['source_minimum_inner_margin_arcmin'],0)
            self.assertGreater(rows[2]['source_minimum_inner_margin_arcmin'],0)
            self.assertLess(rows[3]['source_minimum_inner_margin_arcmin'],0)
            self.assertTrue(all(x['comparison']=='CLASSIFICATION_DISAGREEMENT' for x in rows))
            self.assertGreater(len(log.read_text().splitlines()),10)
