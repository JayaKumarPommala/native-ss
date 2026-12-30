import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('recorded_lunar',ROOT/'benchmarks/ss-recorded-lunar-2024-2026.py')
audit=importlib.util.module_from_spec(spec);spec.loader.exec_module(audit)

class RecordedLunarAuditTest(unittest.TestCase):
    def test_photo_evidence_geometry_and_unresolved_cases(self):
        with tempfile.TemporaryDirectory() as d:
            log=Path(d)/'trace.jsonl';result=audit.run(log)
            events=[json.loads(line) for line in log.read_text().splitlines()]
        rows={x['id']:x for x in result['events']}
        self.assertEqual(len(rows),6)
        self.assertEqual(sum(x['observed_record'] is not None for x in rows.values()),5)
        self.assertEqual(rows['2024-03-25']['comparison'],'PENUMBRAL_NOT_IMPLEMENTED')
        self.assertEqual(rows['2024-09-18']['source_minimum_bounded_classification'],'NO_UMBRAL_OVERLAP')
        self.assertGreater(rows['2024-09-18']['source_minimum_outer_margin_arcmin'],0)
        for key in ('2025-03-14','2025-09-07'):
            self.assertEqual(rows[key]['source_minimum_bounded_classification'],'PARTIAL_OR_CONTAINED')
            self.assertGreater(rows[key]['source_minimum_inner_margin_arcmin'],0)
            self.assertLess(rows[key]['source_minimum_outer_margin_arcmin'],0)
        self.assertEqual(rows['2026-03-03']['comparison'],'CLASSIFICATION_MATCH')
        self.assertEqual(rows['2026-08-28']['comparison'],'CLASSIFICATION_DISAGREEMENT')
        self.assertLess(rows['2026-08-28']['source_minimum_inner_margin_arcmin'],0)
        self.assertEqual(len([x for x in events if x['event']=='recorded_lunar.event']),6)
        for row in rows.values():
            a=row['source_classical_modes']['derivative_recomputed']['classification_at_opposition']
            b=row['source_classical_modes']['ss_ii_47_49_iv_14_15']['classification_at_opposition']
            self.assertEqual(a,b)
        self.assertEqual(result['status'],'DISCREPANCIES_UNRESOLVED')

if __name__=='__main__':unittest.main()
