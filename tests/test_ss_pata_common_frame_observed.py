import json,statistics,unittest
from pathlib import Path
P=Path(__file__).resolve().parents[1]
class PataFrameAudit(unittest.TestCase):
 def setUp(self):self.d=json.loads((P/'research/ss-accuracy/SS_PATA_COMMON_FRAME_OBSERVED.json').read_text())
 def test_train_holdout_are_disjoint_and_fit_uses_only_train(self):
  tr=self.d['training'];hold=self.d['holdout'];self.assertEqual([x['year'] for x in tr],list(range(1800,1901)))
  self.assertEqual([x['year'] for x in hold],list(range(2000,2027)))
  xm=statistics.fmean(x['year'] for x in tr);ym=statistics.fmean(x['node_residual_deg'] for x in tr)
  slope=100*sum((x['year']-xm)*(x['node_residual_deg']-ym) for x in tr)/sum((x['year']-xm)**2 for x in tr)
  self.assertAlmostEqual(slope,self.d['training_fit']['slope_deg_per_century'],places=10)
 def test_angle_decomposition(self):
  for p in self.d['events']:
   w=lambda x:(x+180)%360-180
   self.assertAlmostEqual(w(p['node_residual_deg']-p['sun_residual_deg']-p['node_minus_sun_residual_deg']),0,places=8)
   self.assertAlmostEqual(w(p['moon_residual_deg']-p['node_residual_deg']-p['moon_minus_node_residual_deg']),0,places=8)
   self.assertAlmostEqual(w(p['moon_minus_sun_residual_deg']-p['node_minus_sun_residual_deg']-p['moon_minus_node_residual_deg']),0,places=8)
 def test_scope_and_kali_epoch(self):
  self.assertEqual(self.d['source_epoch']['node_deg'],180)
  self.assertEqual(len(self.d['events']),3)
  self.assertIn('observed flash',self.d['events'][0]['label'])
  self.assertTrue(any('no source state' in x.lower() or 'never applied' in x.lower() for x in self.d['limitations']))
if __name__=='__main__':unittest.main()
