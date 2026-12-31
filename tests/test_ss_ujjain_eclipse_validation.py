import importlib.util,json,unittest
from pathlib import Path
P=Path(__file__).resolve().parents[1]
HAS_SWISS=importlib.util.find_spec('swisseph') is not None
if HAS_SWISS:
 spec=importlib.util.spec_from_file_location('ujjain_validation',P/'benchmarks/ss-ujjain-eclipse-validation.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
@unittest.skipUnless(HAS_SWISS,'optional Swiss Ephemeris is not installed')
class UjjainCheck(unittest.TestCase):
 def test_site_clock_and_ist(self):
  self.assertAlmostEqual((m.SITE['longitude_east_deg']-(75+46/60))*240,-.28,places=6)
  self.assertAlmostEqual((82.5-m.SITE['longitude_east_deg'])*240,1616.28,places=5)
  self.assertEqual(m.iso(2451545,330),'2000-01-01T17:30:00')
 def test_results_keep_local_visibility_separate(self):
  d=json.loads((P/'research/ss-accuracy/SS_UJJAIN_ECLIPSE_VALIDATION.json').read_text())
  self.assertEqual(len(d['events']),9)
  self.assertTrue(all(e['source_visibility']=='UNKNOWN' for e in d['events']))
  x=[e for e in d['events'] if e['year']==2026 and e['kind']=='LUNAR' and e['swiss_local_match']]
  self.assertEqual(len(x),1);self.assertTrue(x[0]['swiss_local_match']['partial']);self.assertEqual(x[0]['source_event_count'],0)
  y=[e for e in d['events'] if e['year']==2027 and e['kind']=='SOLAR' and e['swiss_local_match']]
  self.assertEqual(len(y),1);self.assertTrue(y[0]['swiss_local_match']['partial']);self.assertEqual(y[0]['native_baseline_control']['event_count'],1)
if __name__=='__main__':unittest.main()
