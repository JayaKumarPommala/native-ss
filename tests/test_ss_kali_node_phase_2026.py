import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('kali_node_phase',ROOT/'benchmarks/ss-kali-node-phase-2026.py')
audit=importlib.util.module_from_spec(spec);spec.loader.exec_module(audit)


class KaliNodePhaseTest(unittest.TestCase):
    def test_root_search_includes_sample_and_endpoints(self):
        self.assertEqual(audit.roots_on_grid(lambda x:x,[-2,-1,0,1,2]),[0])
        self.assertEqual(audit.roots_on_grid(lambda x:x+2,[-2,-1,0,1,2]),[-2])
        self.assertAlmostEqual(audit.roots_on_grid(lambda x:x-.25,[-1,0,1])[0],.25)

    def test_native_phase_node_trace(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'trace.jsonl';out=audit.run(path)
            log=[json.loads(x) for x in path.read_text().splitlines()]
        self.assertEqual(len(out['crossings']),14)
        self.assertEqual(sum(x['event']=='audit.kali_node_crossing' for x in log),14)
        self.assertEqual(sum(x['event']=='audit.august.node_phase_interval' for x in log),1)
        self.assertTrue(all(abs(x['source_node_residual_arcmin'])<1e-6 for x in out['crossings']))
        v=out['august_interval'];p=v['source_phase_decomposition_deg']
        self.assertAlmostEqual(v['source_minus_nasa_interval_hours'],
                               v['opposition_time_shift_hours']-v['node_time_shift_hours'],places=7)
        self.assertAlmostEqual(p['crossing_argument']+p['moon_mean_advance']+
                               p['lunar_manda_change']-p['node_advance'],v['source_moon_minus_pata_deg'],places=8)
        self.assertLess(v['source_node_to_opposition_hours'],v['nasa_node_to_opposition_hours'])
        self.assertEqual(out['status'],'FALSE_TOTALITY_UNRESOLVED')


if __name__=='__main__':unittest.main()
