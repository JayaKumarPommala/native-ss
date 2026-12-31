"""Finite cross-product and reference checks; no assertion of physical certification."""
import importlib.util,json,os,unittest
from datetime import datetime
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('lahiri_acceptance',ROOT/'benchmarks/ss-lahiri-eclipse-acceptance.py')
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
class EclipseAcceptanceTest(unittest.TestCase):
 @classmethod
 def setUpClass(cls):cls.x=json.loads((ROOT/'research/ss-accuracy/SS_LAHIRI_ECLIPSE_ACCEPTANCE.json').read_text())
 def test_exhaustive_distinct_unfitted_subsets(self):
  rows=self.x['scenarios'];self.assertEqual(len(rows),32)
  self.assertEqual(len({tuple(x['seeded_parameters']) for x in rows}),32)
  for r in rows:
   self.assertFalse(r['both_image_instants_total_in_source_geometry']);self.assertFalse(r['both_windows_total_candidate'])
   self.assertGreater(r['events']['2018_ESA']['at_source_opposition']['minimum_minus_inner_arcmin'],0)
  self.assertFalse(self.x['baseline_changed']);self.assertFalse(self.x['ss_constants_changed']);self.assertIn('UNRESOLVED',self.x['decision'])
 def test_swiss_model_totality_covers_reported_images(self):
  for k,t in [('2018_ESA','2018-07-27T21:03:00Z'),('2022_NASA_USGS','2022-05-16T04:22:38Z')]:
   ref=self.x['swiss_model_reference'][k];self.assertEqual(ref['type'],'total')
   self.assertLess(ref['U2_utc'],t);self.assertLess(t,ref['U3_utc'])
 def test_specific_source_replays(self):
  m.sw.set_ephe_path(os.environ.get('SS_SWISS_EPHE_PATH','/tmp/ss-swiss-eph'));m.sw.set_sid_mode(m.sw.SIDM_LAHIRI)
  core,anchor=m.m.initialize('UT')
  for k,day in [('2018_ESA',m.sw.julday(2018,7,27,21+3/60)),('2022_NASA_USGS',m.sw.julday(2022,5,16,4+22/60+38/3600))]:
   replay=m.m.evaluate(core,day,k);saved=self.x['scenarios'][-1]['events'][k]
   self.assertAlmostEqual(replay['source_minus_swiss_opposition_minutes'],saved['source_minus_swiss_opposition_minutes'],places=3)
   self.assertEqual(replay['at_source_opposition']['classification'],saved['at_source_opposition']['classification'])
if __name__=='__main__':unittest.main()
