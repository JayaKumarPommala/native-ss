import importlib.util
import json
import tempfile
import unittest
from pathlib import Path
from ss_recovered import ss_source_eclipse_rules as iv

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('kali_august_pata',ROOT/'benchmarks/ss-kali-august-pata-trace.py')
audit=importlib.util.module_from_spec(spec);spec.loader.exec_module(audit)


class KaliAugustPataTraceTest(unittest.TestCase):
    def test_source_threshold_and_comparison_are_traced_without_initialization(self):
        with tempfile.TemporaryDirectory() as tmp:
            log=Path(tmp)/'trace.jsonl'
            data=audit.run(log)
            records=[json.loads(line) for line in log.read_text().splitlines()]
        self.assertEqual(data['status'],'FALSE_TOTALITY_UNRESOLVED')
        self.assertEqual(len([x for x in records if x['event']=='audit.august.source_state']),6)
        self.assertEqual(len([x for x in records if x['event']=='audit.august.comparison']),1)
        source=data['source_opposition'];boundary=data['source_threshold_diagnostic']
        self.assertAlmostEqual(source['moon_minus_node_deg'],
                               audit.wrap(source['true_moon_deg']-source['lunar_pata_deg']),places=10)
        self.assertAlmostEqual(source['source_latitude_arcmin'],iv.lunar_latitude_arcmin(
            source['true_moon_deg'],source['lunar_pata_deg'],witness=audit.W),places=9)
        self.assertAlmostEqual(iv.lunar_latitude_arcmin(boundary['source_totality_limit_node_distance_deg'],0,witness=audit.W),
                               boundary['source_inner_threshold_arcmin'],places=7)
        self.assertLess(data['source_minimum']['separation_arcmin'],boundary['source_inner_threshold_arcmin'])
        self.assertGreater(data['nasa_published_axis_arcmin'],25.736)
        self.assertGreater(abs(data['nasa_comparison']['source_minus_nasa_latitude_proxy_arcmin']),20)
        self.assertEqual(data['checkpoints'][0]['lunar_pata_deg'],180)
        self.assertEqual(data['checkpoints'][0]['lunar_mandocca_deg'],90)


if __name__=='__main__':unittest.main()
