"""Known missed off-opposition grazing and unchanged default workflow."""
import unittest
from unittest.mock import patch
from fractions import Fraction
from ss_accuracy import api, lunar_off_syzygy as addon, r94_workflows as r
from ss_recovered.source_lunar_events import source_lunar_eclipses

class LunarOffSyzygyTests(unittest.TestCase):
    def test_known_1981_syzygy_only_gap_and_opt_in_recovery(self):
        mid='2444802.661617655';t=Fraction(mid)
        sess=r.Session(str(t-2),str(t+2),'UNVE_R94_DECLARED',manda_witness='UNVE_R94_DECLARED')
        baseline=source_lunar_eclipses(sess)
        self.assertEqual(len(baseline['events']),0)
        self.assertEqual(len(baseline['no_overlap_at_syzygy']),1)
        kwargs=dict(opposition_jd=mid,axis=r.AXIS,latitude_witness='UNVE_R94_DECLARED',manda_witness='UNVE_R94_DECLARED')
        out=addon.lunar_off_syzygy_window(**kwargs)
        self.assertEqual(out['classification'],'OFF_SYZYGY_UMBRAL_OVERLAP')
        w=out['window'];self.assertGreater(w['opposition_separation_arcmin'],w['outer_threshold_arcmin'])
        self.assertLess(w['minimum']['separation_arcmin'],w['outer_threshold_arcmin'])
        self.assertEqual(len(w['outer_contact_offsets_ghatika']),2)
        self.assertEqual(len(w['inner_totality_offsets_ghatika']),0)
        self.assertAlmostEqual((w['outer_contact_offsets_ghatika'][1]-w['outer_contact_offsets_ghatika'][0])*24,4.972374,places=3)
        # Additive dispatch returns the same result, without altering baseline.
        via=api.run_accuracy_request({'mode':'source_accuracy','profile':addon.PROFILE,'operation':'lunar_off_syzygy_window','arguments':kwargs})['result']
        self.assertEqual(via['classification'],out['classification'])
        again=source_lunar_eclipses(sess)
        self.assertEqual(baseline,again)
    def test_two_additional_historical_edge_cases(self):
        for mid in ('2305979.202331076','2410487.319159653'):
            with self.subTest(mid=mid):
                out=addon.lunar_off_syzygy_window(mid,r.AXIS,latitude_witness='UNVE_R94_DECLARED',manda_witness='UNVE_R94_DECLARED')
                self.assertEqual(out['classification'],'OFF_SYZYGY_UMBRAL_OVERLAP')
                self.assertEqual(len(out['window']['outer_contact_offsets_ghatika']),2)
    def test_exact_opposition_tangency_is_not_overlap(self):
        synthetic={'window':{'opposition_separation_arcmin':50.0,'outer_threshold_arcmin':50.0,
                   'minimum':{'status':'SAMPLED_LOCAL_MINIMUM','separation_arcmin':50.0},
                   'outer_contact_offsets_ghatika':[0.0]}}
        with patch.object(addon.r,'lunar_window_audit',return_value=synthetic):
            out=addon.lunar_off_syzygy_window('2444802.661617655',r.AXIS,latitude_witness='UNVE_R94_DECLARED',manda_witness='UNVE_R94_DECLARED')
        self.assertEqual(out['classification'],'TANGENT_AT_OPPOSITION')
    def test_2025_totality_remains_unresolved(self):
        out=addon.lunar_off_syzygy_window('2460748.739624549',r.AXIS,latitude_witness='UNVE_R94_DECLARED',manda_witness='UNVE_R94_DECLARED')
        self.assertEqual(out['classification'],'OVERLAP_AT_OPPOSITION')
        self.assertEqual(out['window']['inner_totality_offsets_ghatika'],[])
    def test_requires_valid_witnesses_and_positive_step(self):
        base=dict(opposition_jd='2444802.661617655',axis=r.AXIS,latitude_witness='UNVE_R94_DECLARED',manda_witness='UNVE_R94_DECLARED')
        with self.assertRaises(ValueError):addon.lunar_off_syzygy_window(**{**base,'latitude_witness':'UNKNOWN'})
        with self.assertRaises(ValueError):addon.lunar_off_syzygy_window(**{**base,'sample_step_seconds':0})
        with self.assertRaises(ValueError):addon.lunar_off_syzygy_window(**{**base,'axis':'UNKNOWN'})
        with self.assertRaises(ValueError):addon.lunar_off_syzygy_window(**{**base,'opposition_jd':'2444802.7'})
if __name__=='__main__':unittest.main()
