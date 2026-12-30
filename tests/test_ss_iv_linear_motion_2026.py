import importlib.util
import json
import tempfile
import unittest
from datetime import datetime
from pathlib import Path

from ss_recovered import ss_source_eclipse_rules as iv

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('ss_iv_linear_trace', ROOT/'benchmarks/ss-iv-linear-motion-2026.py')
audit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(audit)


class LinearMotionWitnessTest(unittest.TestCase):
    def test_witness_and_retrograde_node_propagation(self):
        moon, node, lunar, retrograde, offset = 121.2, 100.4, 13.2, .053, 5.5
        lat = iv.linear_motion_latitude(moon, node, lunar, retrograde, witness='UNVE_R94_DECLARED')
        self.assertAlmostEqual(lat(offset), iv.lunar_latitude_arcmin(
            moon+lunar*offset/60, node-retrograde*offset/60, witness='UNVE_R94_DECLARED'))
        old = iv.linear_motion_latitude(moon, node, lunar, retrograde)
        self.assertAlmostEqual(old(offset), iv.lunar_latitude_arcmin(
            moon+lunar*offset/60, node-retrograde*offset/60))
        with self.assertRaises(ValueError):
            iv.linear_motion_latitude(moon, node, lunar, retrograde, witness='INVALID')

    def test_2026_source_methods_and_inverse_are_logged(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/'trace.jsonl'
            out = audit.run(path)
            records = [json.loads(line) for line in path.read_text().splitlines()]
        rows = {(x['scenario'], x['event']): x for x in out['rows']}
        self.assertEqual(len(rows), 4)
        self.assertEqual(sum(x['event']=='eclipse.iv.fixed_motion' for x in records), 4)
        for row in rows.values():
            self.assertGreater(row['inputs']['node_retrograde_daily_deg'], 0)
            for key, actual in row['linear_contacts'].items():
                self.assertEqual(actual['status'], row['recomputed_source_contacts'][key]['status'])
                self.assertEqual(actual['nominal_ut'], row['recomputed_source_contacts'][key]['nominal_ut'])
                other = row['ii47_49_daily_motion_reading']['linear_contacts'][key]
                self.assertEqual(actual['status'], other['status'])
                if actual['nominal_ut'] is not None:
                    delta = datetime.fromisoformat(actual['nominal_ut']) - datetime.fromisoformat(other['nominal_ut'])
                    self.assertLessEqual(abs(delta.total_seconds()), 1)
            for side in ('first', 'last'):
                inverse = row['zero_obscuration_inverse'][side]
                if inverse['status'] == 'COMPUTED':
                    self.assertAlmostEqual(inverse['forward_raw_obscuration_arcmin'], 0, places=5)
                    self.assertAlmostEqual(inverse['offset_minus_direct_ghatika'], 0, places=7)
        self.assertEqual(rows['march_reference_initialized', 'august']['linear_contacts']['internal_first']['status'], 'NO_SEED')
        self.assertEqual(rows['native_kali', 'august']['linear_contacts']['internal_first']['status'], 'COMPUTED')


if __name__ == '__main__':
    unittest.main()
