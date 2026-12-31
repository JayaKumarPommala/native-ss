"""Acceptance-gate conclusions and frozen observations must not be overstated."""
import json,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
class FiniteAcceptanceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.x=json.loads((ROOT/'research/ss-accuracy/SS_FINITE_ECLIPSE_ACCEPTANCE.json').read_text())
    def test_historical_gate_fails_closed(self):
        h=self.x['historical_replay'];self.assertEqual(h['strict_status'],'BLOCKED_CALENDAR_CONFLICT')
        self.assertEqual(h['counts'],{'PASS':26,'CONDITIONAL_PASS':6,'DISAGREES':2})
        self.assertEqual(len(h['conditional_disagreements']),2)
    def test_holdouts_have_both_branches_and_are_not_measured_anchor(self):
        a=self.x['hybrid_anchor'];self.assertIn('NOT_COMPLETE_MEASURED_STATE',a['classification'])
        b={p['branch']:p for p in self.x['hybrid_branch_results']};self.assertEqual(set(b),{'ASCENDING','DESCENDING'})
        self.assertEqual([e['matches_reported_type'] for e in b['ASCENDING']['result']['result']['events']],[True,True,True])
        self.assertEqual([e['matches_reported_type'] for e in b['DESCENDING']['result']['result']['events']],[False,False,False])
        contacts=b['ASCENDING']['2025_contact_comparison'];self.assertTrue(all(c['prediction_minus_observed_minutes'] < -100 for c in contacts))
        self.assertFalse(self.x['constants_changed']);self.assertFalse(self.x['baseline_changed'])
    def test_kali_results_and_overall_disposition(self):
        expect={'2019-01-21':'TOTAL','2022-11-08':'TOTAL','2025-03-14':'PARTIAL','2026-08-28':'TOTAL'}
        self.assertEqual({k:v['classification'] for k,v in self.x['kali_origin'].items()},expect)
        self.assertEqual(self.x['gate_status'],'NOT_ACCEPTED')
if __name__=='__main__':unittest.main()
