"""Check source/reference separation, sample coverage and circular endpoint identities."""
import csv,json,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]/'research/ss-accuracy'
def wrap(x):return (x+180)%360-180
class IndependentBackwardTest(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.x=json.loads((ROOT/'SS_SWISS_LAHIRI_BACKWARD.json').read_text())
  with (ROOT/'SS_SWISS_LAHIRI_BACKWARD.csv').open() as f:cls.rows=list(csv.DictReader(f))
 def test_coverage_and_no_reference_initialization(self):
  self.assertEqual(len(self.rows),54);self.assertEqual(sum(q['label']=='century' for q in self.rows),51)
  self.assertEqual([q['label'] for q in self.rows[:2]],['2022','2018']);self.assertEqual(self.rows[-1]['label'],'KALI')
  self.assertFalse(self.x['swiss_values_passed_to_ss']);self.assertFalse(self.x['ss_constants_changed']);self.assertFalse(self.x['baseline_changed'])
  self.assertEqual((ROOT/'SS_SWISS_LAHIRI_BACKWARD.png').read_bytes()[:8],b'\x89PNG\r\n\x1a\n')
 def test_baseline_epoch_and_relative_identities(self):
  epoch=next(r for r in self.x['rows'] if r['label']=='KALI');s=epoch['ss_forward']
  self.assertAlmostEqual(wrap(s['sun_mean_deg']),0,places=7);self.assertAlmostEqual(wrap(s['moon_mean_deg']),0,places=7)
  self.assertAlmostEqual(s['lunar_node_mean_deg'],180,places=7);self.assertAlmostEqual(s['lunar_apogee_mean_deg'],90,places=7)
  for row in self.x['rows']:
   d=row['ss_minus_swiss'];self.assertAlmostEqual(wrap(d['moon_minus_sun_deg']-d['node_minus_sun_deg']-d['moon_minus_node_deg']),0,places=7)
 def test_endpoint_closure_and_file_provenance(self):
  for data in self.x['endpoint_modulo_closure'].values():
   for v in data.values():self.assertAlmostEqual(v['closure_error_deg'],0,places=8)
  self.assertGreaterEqual(len(self.x['ephemeris_file_sha256']),18)
  self.assertIn('semom30.se1',self.x['ephemeris_file_sha256']);self.assertIn('semo_12.se1',self.x['ephemeris_file_sha256'])
if __name__=='__main__':unittest.main()
