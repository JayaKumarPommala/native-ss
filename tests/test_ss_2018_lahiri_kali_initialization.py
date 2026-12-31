"""Test epoch alignment, explicit sidereal solar apsis and held-out windows."""
import importlib.util,json,tempfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('lahiri_kali_init',ROOT/'benchmarks/ss-2018-lahiri-kali-initialization.py')
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
class LahiriKaliInitializationTest(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  with tempfile.TemporaryDirectory() as d:cls.x=m.run(str(Path(d)/'trace.jsonl'))
  cls.saved=json.loads((ROOT/'research/ss-accuracy/SS_2018_LAHIRI_KALI_INITIALIZATION.json').read_text())
 def test_solar_apsis_is_converted_from_tropical(self):
  for key in ('anchor_ut_hypothesis','anchor_tt_hypothesis'):
   a=self.x[key]
   self.assertAlmostEqual(m.wrap(a['solar_apogee_tropical_deg']-a['lahiri_ayanamsa_deg']-a['mean_solar_apogee_deg']),0,places=9)
   self.assertAlmostEqual(a['mean_solar_apogee_deg'],63.018,places=2)
 def test_target_sun_moon_replay(self):
  for key in ('anchor_ut_hypothesis','anchor_tt_hypothesis'):
   a=self.x[key]
   self.assertLess(max(abs(x) for x in a['source_epoch_longitude_closure_deg'].values()),1e-7)
   self.assertNotAlmostEqual(a['source_epoch_latitude_arcmin'],a['moon_latitude_arcmin'],places=2)
 def test_independent_holdout_vs_baseline(self):
  cases=self.x['cases']
  self.assertEqual(cases['ss_baseline']['2018_ESA']['at_source_opposition']['classification'],'partial_candidate')
  self.assertEqual(cases['ss_baseline']['2022_NASA_USGS']['at_source_opposition']['classification'],'total_candidate')
  for name in ('lahiri_kali_ut_hypothesis','lahiri_kali_tt_hypothesis'):
   for event in ('2018_ESA','2022_NASA_USGS'):
    self.assertEqual(cases[name][event]['at_source_opposition']['classification'],'no_umbral_candidate')
    self.assertEqual(cases[name][event]['at_evidence_time']['classification'],'no_umbra')
  self.assertFalse(self.x['baseline_changed']);self.assertFalse(self.x['ss_constants_changed'])
  self.assertAlmostEqual(self.saved['swiss_model_delta_t_seconds'],self.x['swiss_model_delta_t_seconds'],places=4)
if __name__=='__main__':unittest.main()
