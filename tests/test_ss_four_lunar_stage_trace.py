import importlib.util
import json
import tempfile
import unittest
from pathlib import Path
from ss_accuracy import exact

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('four_lunar_trace',ROOT/'benchmarks/ss-four-lunar-stage-trace.py')
trace=importlib.util.module_from_spec(spec);spec.loader.exec_module(trace)

class FourLunarStagesTest(unittest.TestCase):
    def test_stages_and_threshold_inverse(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/'trace.jsonl';result=trace.run(path)
            logs=[json.loads(line) for line in path.read_text().splitlines()]
        self.assertEqual(result['status'],'FOUR_DISCREPANCIES_UNRESOLVED')
        self.assertEqual(len(result['events']),4)
        self.assertEqual(len([x for x in logs if x['event']=='lunar.four.stage']),4)
        for row in result['events']:
            self.assertLess(max(abs(v) for v in row['source_identity_checks'].values()),1e-5)
            self.assertEqual(row['initial_node_kali0_deg'],180)
            self.assertEqual(row['initial_lunar_mandocca_kali0_deg'],90)
            for name,kind in [('fixed_geometry_inner_node_distance_deg','source_inner_radius_arcmin'),
                              ('fixed_geometry_outer_node_distance_deg','source_outer_radius_arcmin')]:
                beta=float(exact.sine_sample(str(row[name]),trace.W)['jya'])*270/exact.RADIUS
                self.assertAlmostEqual(beta,row[kind],places=8)
            self.assertGreater(row['fixed_geometry_min_node_distance_change_deg'],0)
        self.assertEqual([x['diagnostic_boundary'] for x in result['events']],
                         ['OUTER_TO_ENTER','INNER_TO_ENTER','INNER_TO_ENTER','INNER_TO_EXIT'])

if __name__=='__main__':unittest.main()
