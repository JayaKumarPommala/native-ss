import importlib.util,json,os,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
P=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('kali_init_trace',P/'benchmarks/ss-swiss-kali-init-trace.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)

class TraceTest(unittest.TestCase):
 def test_fixture_keeps_unverified_plane_out_of_claims(self):
  rows=json.loads((P/'research/ss-accuracy/SS_SWISS_KALI_INIT_TRACE.json').read_text())
  by={x['mode']:x for x in rows}
  self.assertEqual(by['j2000_plane']['admissibility'],'INVALID_MIXED_OR_UNVERIFIED_PLANE')
  self.assertGreater(abs(by['same_numeric_jd_tt']['events'][0]['phase_minus_nasa_greatest_min']-by['baseline']['events'][0]['phase_minus_nasa_greatest_min']),1000)
  self.assertEqual(len(by['baseline']['events']),4)
 @unittest.skipUnless(Path(os.environ.get('SS_SWISS_EPHE_PATH','/tmp/ss-swiss-eph')+'/semom36.se1').exists(),'Swiss files not available')
 def test_recomputed_anchor_and_four_events(self):
  m.s.set_ephe_path(os.environ.get('SS_SWISS_EPHE_PATH','/tmp/ss-swiss-eph'))
  row=m.scenario('baseline');self.assertEqual(len(row['events']),4)
  self.assertAlmostEqual(row['ss_minus_swiss_latitude_arcmin'],-4.17387656,places=3)
 def test_initialization_exception_is_logged_and_propagated(self):
  with tempfile.TemporaryDirectory() as folder:
   log=Path(folder)/'trace.jsonl'
   with patch.object(m.m,'initialize',side_effect=ValueError('bad initialization')):
    with self.assertRaisesRegex(ValueError,'bad initialization'): m.m.run(str(log))
   events=[json.loads(x) for x in log.read_text().splitlines()]
   self.assertTrue(any(x['event']=='swiss_kali_eclipses.error' and x['error']=='ValueError' for x in events))
if __name__=='__main__': unittest.main()
