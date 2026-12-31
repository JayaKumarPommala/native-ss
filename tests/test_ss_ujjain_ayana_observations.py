import json,unittest
from fractions import Fraction as Q
from pathlib import Path
from ss_accuracy import ayana_frame,exact,r94_workflows as r,ss_only
P=Path(__file__).resolve().parents[1]
class AyanaBranch(unittest.TestCase):
 def test_4533_commentary_checkpoint_and_native_unchanged(self):
  d=Q(4533*exact.CIVIL,exact.MY);a=ayana_frame.CommentarySubtractCore('UNVE_R94_DECLARED',manda_witness='UNVE_R94_DECLARED');b=r.Core('UNVE_R94_DECLARED',manda_witness='UNVE_R94_DECLARED')
  self.assertAlmostEqual(a.ayana(r.EPOCH+d),13.995,places=8);self.assertAlmostEqual(b.ayana(r.EPOCH+d),-13.995,places=8)
  for body in ('Sun','Moon','Rahu'):self.assertEqual(a.corrected(r.EPOCH+d,body),b.corrected(r.EPOCH+d,body))
 def test_quadrants_and_continuity(self):
  a=ayana_frame.CommentarySubtractCore();period=Q(exact.CIVIL,600)
  for q,expected in ((0,0),(1,-27),(2,0),(3,27),(4,0)):
   t=r.EPOCH+period*q/4;self.assertAlmostEqual(a.ayana(t),expected,places=9)
   self.assertLess(abs(a.ayana(t+Q(1,86400))-a.ayana(t-Q(1,86400))),.001)
 def test_evidence_scope_and_equal_umbral_contacts(self):
  d=json.loads((P/'research/ss-accuracy/SS_UJJAIN_AYANA_OBSERVATIONS.json').read_text())
  self.assertFalse(d['recorded_evidence_2022']['independent_contact_time_available'])
  for item in d['cases']:
   self.assertEqual(item['native']['source_events'][0]['contacts'],item['commentary_subtract']['source_events'][0]['contacts'])
   self.assertEqual(item['commentary_subtract']['visibility'],'UNKNOWN')
   self.assertTrue(item['swiss']['local_max_ist'].endswith('+05:30'))
if __name__=='__main__':unittest.main()
