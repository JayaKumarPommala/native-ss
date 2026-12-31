"""Check annual descriptive rates and explicitly unmodified SS model."""
import csv,gzip,json,statistics,unittest
from pathlib import Path
from ss_accuracy import r94_workflows as r
ROOT=Path(__file__).resolve().parents[1]/'research/ss-accuracy'
class DriftRateTest(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.data=json.loads((ROOT/'SS_LAHIRI_DRIFT_RATES.json').read_text())
  with gzip.open(ROOT/'SS_LAHIRI_DRIFT_RATES.csv.gz','rt') as f:cls.rows=list(csv.DictReader(f))
 def test_coverage_and_original_rates(self):
  self.assertEqual(len(self.rows),self.data['method']['year_rows'])
  self.assertEqual(sum(int(x['sample_count']) for x in self.rows),self.data['method']['sample_count'])
  for k in ('Sun','Moon','Rahu'):self.assertAlmostEqual(self.data['source_mean_rates_deg_per_day'][k],float(r.RATES[k]),places=13)
  self.assertFalse(self.data['ss_values_seeded_from_swiss']);self.assertFalse(self.data['ss_constants_changed']);self.assertFalse(self.data['baseline_changed'])
 def test_annual_slope_from_data(self):
  for key in ('node_residual_deg','phase_deg'):
   values=[(int(z['astronomical_year'])+.5,float(z[key])) for z in self.rows if 1800<=int(z['astronomical_year'])<=2026 and z['complete_calendar_year']=='True']
   xbar=statistics.mean(x for x,y in values);ybar=statistics.mean(y for x,y in values)
   slope=100*sum((x-xbar)*(y-ybar) for x,y in values)/sum((x-xbar)**2 for x,y in values)
   self.assertAlmostEqual(slope,self.data['annual_mean_fit']['1800_2026'][key]['slope_deg_per_century'],places=9)
 def test_phase_cadence_and_clock_sensitivity(self):
  a=self.data['annual_mean_fit']['2000_2026']['phase_deg']['slope_deg_per_century'];b=self.data['modern_5day_phase_cadence_check']['fit']['slope_deg_per_century']
  self.assertLess(abs(a-b),0.01)
  d=self.data['phase_endpoint_diagnostic'];self.assertGreater(d['endpoint_ratio_deg_per_century'],0);self.assertLess(d['tt_endpoint_ratio_deg_per_century'],0)
  self.assertEqual((ROOT/'SS_LAHIRI_DRIFT_RATES.png').read_bytes()[:8],b'\x89PNG\r\n\x1a\n')
if __name__=='__main__':unittest.main()
