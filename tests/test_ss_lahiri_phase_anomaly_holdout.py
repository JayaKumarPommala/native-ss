"""Guard finite opposition sample, source probes and witness comparisons."""
import csv,importlib.util,json,os,statistics,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('phaseholdout',ROOT/'benchmarks/ss-lahiri-phase-anomaly-holdout.py')
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
class PhaseAnomalyHoldoutTest(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  d=ROOT/'research/ss-accuracy';cls.x=json.loads((d/'SS_LAHIRI_PHASE_ANOMALY_HOLDOUT.json').read_text())
  with (d/'SS_LAHIRI_PHASE_ANOMALY_HOLDOUT.csv').open() as f:cls.rows=list(csv.DictReader(f))
 def test_full_moon_sequence_and_reference_associations(self):
  self.assertEqual(len(self.rows),334);self.assertEqual(len(self.rows),self.x['sample_count']);self.assertEqual(self.x['reference_eclipse_count'],61)
  spacings=[float(b['jd_ut'])-float(a['jd_ut']) for a,b in zip(self.rows,self.rows[1:])]
  self.assertTrue(all(29<d<30 for d in spacings))
  self.assertEqual({x['date'] for x in self.x['selected_eclipses']},{'2018-01-31','2018-07-27','2022-05-16','2022-11-08'})
  self.assertTrue(all(x['swiss_eclipse_type']=='total' for x in self.x['selected_eclipses']))
 def test_probe_correlation_and_split_counts(self):
  for split in ('2000–2012','2013–2026','all'):
   rs=[x for x in self.rows if split=='all' or x['split']==split]
   v=statistics.correlation([float(x['phase_residual_deg']) for x in rs],[float(x['ss_lunar_apsis_phase_sensitivity_deg_per_deg']) for x in rs])
   z=self.x['apsis_probe_correlations'][split];self.assertEqual(len(rs),z['count']);self.assertAlmostEqual(v,z['correlation_phase_residual_with_source_apsis_probe'],places=10)
   self.assertEqual(sum(q['count'] for q in self.x['groups'][split].values()),len(rs))
 def test_witness_control_and_original_flags(self):
  a=self.x['jyā_witness_sensitivities']['UNVE_R94_DECLARED'];b=self.x['jyā_witness_sensitivities']['V4_DECLARED']
  for d in a:
   self.assertAlmostEqual(a[d]['source_minus_reference_opposition_minutes'],b[d]['source_minus_reference_opposition_minutes'],places=4)
   self.assertEqual(a[d]['window_classification'],b[d]['window_classification'])
  self.assertFalse(self.x['ss_values_seeded_from_swiss']);self.assertFalse(self.x['ss_constants_changed']);self.assertFalse(self.x['baseline_changed'])
 def test_replay_actual_phase_roots(self):
  m.sw.set_ephe_path(os.environ.get('SS_SWISS_EPHE_PATH','/tmp/ss-swiss-eph'));m.sw.set_sid_mode(m.sw.SIDM_LAHIRI);core=m.r.Core(m.W,manda_witness=m.W)
  for row in self.x['selected_eclipses']:
   jd=row['jd_ut'];self.assertLess(abs(m.ref_phase(jd)),1e-6)
   self.assertAlmostEqual(m.source_phase(core,jd),row['phase_residual_deg'],places=7)
   source=jd+row['source_minus_reference_opposition_minutes']/1440
   self.assertLess(abs(m.source_phase(core,source)),1e-6)
if __name__=='__main__':unittest.main()
