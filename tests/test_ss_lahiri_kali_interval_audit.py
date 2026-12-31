"""Validate interval trace identities and intervention accounting."""
import csv,gzip,json,math,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]/'research/ss-accuracy'
def wrap(x):return (x+180)%360-180
class IntervalAuditTest(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.summary=json.loads((ROOT/'SS_LAHIRI_KALI_INTERVALS.json').read_text())
  with gzip.open(ROOT/'SS_LAHIRI_KALI_INTERVALS.csv.gz','rt') as f:cls.rows=list(csv.DictReader(f))
 def test_coverage_and_chart(self):
  self.assertEqual(len(self.rows),892);self.assertEqual(len(self.rows),self.summary['sample_count'])
  self.assertIn('seeded_sun_rate_deg_per_day',self.rows[0]);self.assertIn('seeded_moon_rate_deg_per_day',self.rows[0]);self.assertEqual(self.rows[0]['date'],'1800-01-01');self.assertEqual(self.rows[-1]['date'],'2022-10-01')
  for name in ('SS_LAHIRI_KALI_INTERVALS.png','SS_LAHIRI_KALI_MOTION_CLOCK.png'):
   self.assertEqual((ROOT/name).read_bytes()[:8],b'\x89PNG\r\n\x1a\n')
  self.assertEqual(len(self.summary['source_only_century_samples']),48)
 def test_relative_angle_decomposition(self):
  for row in self.rows:
   for p in ('baseline','seeded'):
    d=lambda key:float(row[p+'_'+key])
    self.assertAlmostEqual(wrap(d('phase_residual_deg')-d('node_sun_residual_deg')-d('moon_node_residual_deg')),0,places=6)
 def test_node_offset_and_sensitivity(self):
  offset=self.summary['epoch_anchor']['inferred_epoch_offsets_deg']['Rahu']
  for image in self.summary['images'].values():
   self.assertAlmostEqual(wrap(image['seeded']['node']-image['baseline']['node']),offset,places=7)
   cases=image['interventions'];self.assertAlmostEqual(cases['restore_node']['source_minus_swiss_opposition_minutes'],cases['seeded']['source_minus_swiss_opposition_minutes'],places=4)
   self.assertLess(abs(cases['restore_node']['at_evidence_time']['source_latitude_arcmin']),abs(cases['seeded']['at_evidence_time']['source_latitude_arcmin']))
  self.assertFalse(self.summary['baseline_changed']);self.assertFalse(self.summary['ss_constants_changed'])
if __name__=='__main__':unittest.main()
