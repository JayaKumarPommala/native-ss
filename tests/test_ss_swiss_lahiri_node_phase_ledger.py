"""Verify node unwrap, clock sensitivity bookkeeping and SS phase identities."""
import csv,gzip,json,unittest
from fractions import Fraction as Q
from pathlib import Path
from ss_accuracy import r94_workflows as r
ROOT=Path(__file__).resolve().parents[1]/'research/ss-accuracy'
def wrap(x):return (x+180)%360-180
class NodePhaseLedgerTest(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.x=json.loads((ROOT/'SS_LAHIRI_NODE_PHASE_LEDGER.json').read_text())
  with gzip.open(ROOT/'SS_LAHIRI_NODE_PHASE_LEDGER.csv.gz','rt') as f:cls.rows=list(csv.DictReader(f))
 def test_source_independent_and_complete(self):
  self.assertFalse(self.x['ss_values_seeded_from_swiss']);self.assertFalse(self.x['ss_constants_changed']);self.assertFalse(self.x['baseline_changed'])
  self.assertEqual(len(self.rows),self.x['samples']);self.assertGreater(len(self.rows),5100)
  self.assertAlmostEqual(self.x['source_node_rate_deg_per_day'],float(r.RATES['Rahu']),places=14)
  self.assertEqual((ROOT/'SS_LAHIRI_NODE_PHASE_LEDGER.png').read_bytes()[:8],b'\x89PNG\r\n\x1a\n')
 def test_node_unwrap_and_endpoints(self):
  for a,b in zip(self.rows,self.rows[1:]):
   self.assertLess(float(b['jd_ut_like'])-float(a['jd_ut_like']),366)
   self.assertLess(abs(wrap(float(b['swiss_mean_node_deg'])-float(a['swiss_mean_node_deg']))),90)
   self.assertAlmostEqual(wrap(float(b['node_residual_unwrapped_deg'])-float(b['node_residual_wrapped_deg'])),0,places=6)
  for label,end in self.x['node_endpoints'].items():
   self.assertAlmostEqual(end['initial_residual_deg']+end['accumulated_relative_motion_deg'],end['final_residual_deg'],places=8)
   self.assertAlmostEqual(end['final_residual_deg'],self.x['phase_and_reference_sensitivities'][label]['UT_mean_apparent']['source_node_minus_reference_node_deg'],places=7)
 def test_phase_identity_and_time_sensitivity(self):
  for s in self.x['phase_and_reference_sensitivities'].values():
   for mode in ('UT_mean_apparent','TT_mean_apparent','UT_true_node_apparent','UT_mean_geometric'):
    d=s[mode];self.assertAlmostEqual(wrap(d['source_mean_minus_reference_true_phase_deg']+d['source_manda_difference_deg']-d['source_true_phase_minus_reference_true_deg']),0,places=7)
  kali=self.x['phase_and_reference_sensitivities']['KALI']
  self.assertGreater(abs(wrap(kali['UT_mean_apparent']['source_true_phase_minus_reference_true_deg']-kali['TT_mean_apparent']['source_true_phase_minus_reference_true_deg'])),10)
if __name__=='__main__':unittest.main()
