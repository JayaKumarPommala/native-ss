"""Validate the order-averaged contact-geometry decomposition."""
import math,os,sys,unittest
sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/benchmarks')
from eclipse_contact_component_audit import split_separation
class ContactComponentsTest(unittest.TestCase):
    def test_single_phase_change(self):
        q=split_separation(3,4,0,4)
        self.assertEqual(q['source_separation_arcmin'],5)
        self.assertEqual(q['reference_separation_arcmin'],4)
        self.assertEqual(q['phase_component_arcmin'],1)
        self.assertEqual(q['latitude_component_arcmin'],0)
    def test_interaction_is_shared_and_totals_reconstruct(self):
        q=split_separation(3,4,0,0)
        self.assertEqual(q['phase_component_arcmin'],2)
        self.assertEqual(q['latitude_component_arcmin'],3)
        self.assertEqual(q['source_minus_reference_arcmin'],5)
        self.assertEqual(q['phase_component_arcmin']+q['latitude_component_arcmin'],5)
    def test_identical_geometry_gives_zero_components(self):
        q=split_separation(-12,7,-12,7)
        self.assertEqual(q['phase_component_arcmin'],0)
        self.assertEqual(q['latitude_component_arcmin'],0)
    def test_nonfinite_rejected(self):
        with self.assertRaises(ValueError):split_separation(math.nan,1,2,3)
if __name__=='__main__':unittest.main()
