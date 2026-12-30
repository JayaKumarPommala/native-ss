import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('phase_shadow_audit', ROOT/'benchmarks/ss-phase-shadow-audit-2026.py')
audit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(audit)


class PhaseShadowAuditTest(unittest.TestCase):
    def test_scenarios_geometry_and_structured_trace(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/'trace.jsonl'
            result = audit.run(path)
            logs = [json.loads(line) for line in path.read_text().splitlines()]
        rows = {(x['scenario'], x['event']): x for x in result['rows']}
        self.assertEqual(len(rows), 4)
        samples = [x for x in logs if x['event'] == 'eclipse.phase_shadow.audit']
        self.assertEqual(len(samples), 4)
        self.assertTrue(all(x['request_id'] for x in samples))
        for row in rows.values():
            geom = row['source_geometry_arcmin']
            self.assertAlmostEqual(geom['inner_clearance'], geom['center_separation']-geom['inner_threshold'])
            self.assertAlmostEqual(geom['outer_clearance'], geom['center_separation']-geom['outer_threshold'])
        self.assertEqual(rows['native_kali', 'august']['nasa_geometry_arcmin']['classification'], 'PARTIAL')
        self.assertEqual(len(rows['native_kali', 'august']['source_contacts']['inner_totality']), 2)
        self.assertEqual(len(rows['march_reference_initialized', 'august']['source_contacts']['inner_totality']), 0)
        self.assertAlmostEqual(rows['march_reference_initialized', 'march']['phase_at_nasa_greatest']['source_minus_nasa_arcmin'], 0, places=7)


if __name__ == '__main__':
    unittest.main()
