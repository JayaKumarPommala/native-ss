import importlib.util
import tempfile
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('calendar_august_audit',ROOT/'benchmarks/ss-calendar-august-2026-audit.py')
audit=importlib.util.module_from_spec(spec);spec.loader.exec_module(audit)

class CalendarAugustAuditTest(unittest.TestCase):
    def test_reference_comparison_does_not_replace_source_state(self):
        with tempfile.TemporaryDirectory() as d:
            result=audit.run(str(Path(d)/'trace'))
            self.assertTrue((Path(d)/'trace-replay.jsonl').is_file())
            self.assertTrue((Path(d)/'trace-node.jsonl').is_file())
        self.assertEqual(result['calendar']['status'],'CONFLICT')
        t=result['calendar']['source_tithi_boundary_trace']
        self.assertLess(t['washington_midnight_true'],14)
        self.assertGreater(t['washington_midnight_mean'],14)
        self.assertGreater(result['august_source_containment']['margin_at_source_opposition_arcmin'],20)
        self.assertLess(result['august_node_interval']['source_node_to_opposition_hours'],2)
        self.assertGreater(result['august_node_interval']['nasa_node_to_opposition_hours'],9)
        rows=[x for x in result['source_workflow_readings'] if x['event']=='august']
        self.assertEqual(len(rows),2)
        self.assertTrue(all(x['source_classification_at_opposition']=='total' for x in rows))
        self.assertEqual(next(x for x in result['nasa_2026_events'] if x['id']=='2026-08-28-lunar')['nasa_type'],'PARTIAL')

if __name__=='__main__':unittest.main()
