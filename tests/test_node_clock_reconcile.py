"""Validate node branch, epoch offset and diagnostic clock accounting."""
import os,sys,unittest
from fractions import Fraction
from unittest.mock import patch
sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/benchmarks')
import reconcile_node_clock as r

class Core:
    def reduced(self,t):return {'Rahu':40.0}
    def corrected(self,t,body):return {'longitude_deg':50.0}
class NodeClockTests(unittest.TestCase):
    def test_common_zodiac_rotation_cancels_for_both_nodes(self):
        def fake(sw,t,body,flags):
            base={1:50.0,10:40.0,11:41.0}[body]
            return [base-(24 if flags&65536 else 0), 1.2,0,0,0,0],flags
        row={'year':'2025','month':'3','day':'14','swiss_opposition_jd':'2460748.8'}
        with patch.object(r,'pos',side_effect=fake),patch.object(r,'delta_t',return_value=69),patch.object(r,'tt_consistency',return_value=0):
            x=r.instant(None,Core(),row)
        self.assertAlmostEqual(x['sidereal_tropical_mean_arc_difference_deg'],0)
        self.assertAlmostEqual(x['sidereal_tropical_true_arc_difference_deg'],0)
        self.assertAlmostEqual(x['swiss_true_minus_mean_node_deg'],1)
        self.assertAlmostEqual(x['ss_minus_swiss_mean_node_deg'],24)
        self.assertAlmostEqual(x['ss_minus_swiss_true_node_deg'],23)
    def test_crossing_ascending_and_descending_use_latitude_sign(self):
        for slope,expected in [(1,'ascending'),(-1,'descending')]:
            def fake(sw,t,body,flags):
                return ([100.,slope*(t-1000.037),0,0,0,0] if body==1 else [100.,0,0,0,0,0]),flags
            with patch.object(r,'pos',side_effect=fake):
                x=r.crossing(None,None,1000)
            self.assertEqual(x['branch'],expected)
            self.assertAlmostEqual(x['jd_ut'],1000.037,places=7)
    def test_declared_epoch_already_contains_one_ujjain_offset(self):
        self.assertEqual((Fraction('588465.5')-r.ss.EPOCH)*86400,18184)
    def test_recent_event_selection_requires_dates(self):
        rows=[{'year':'2025','month':'3','day':'14'},{'year':'2024','month':'3','day':'14'}]
        self.assertEqual(r.recent(rows),[rows[0]])
if __name__=='__main__':unittest.main()
