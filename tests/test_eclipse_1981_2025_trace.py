"""Numerical and input controls for the two-event IV.12 sensitivity."""
import csv,math,os,sys,tempfile,unittest
from unittest.mock import patch
sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/benchmarks')
import eclipse_1981_2025_trace as t
class EclipseTwoEventTests(unittest.TestCase):
    def test_chord_duration_is_diameter_over_speed(self):
        result=t.fixed_geometry_duration(5,2,3,1440)
        self.assertAlmostEqual(result['outer_minutes'],8)
        self.assertIsNone(result['inner_minutes'])
    def test_sign_and_tangent(self):
        a=t.fixed_geometry_duration(5,2,-3,1440)
        b=t.fixed_geometry_duration(5,2,3,1440)
        self.assertEqual(a,b)
        self.assertEqual(t.fixed_geometry_duration(5,2,5,1440)['outer_minutes'],0)
        self.assertIsNone(t.fixed_geometry_duration(5,2,6,1440)['outer_minutes'])
    def test_invalid_geometry_rejected(self):
        for args in [(0,1,1,10),(5,6,1,10),(5,1,math.nan,10),(5,1,1,0)]:
            with self.subTest(args=args):
                with self.assertRaises(ValueError):t.fixed_geometry_duration(*args)
    def test_duplicate_date_is_rejected(self):
        with tempfile.NamedTemporaryFile(mode='w',newline='',suffix='.csv') as f:
            w=csv.DictWriter(f,fieldnames=['year','month','day']);w.writeheader()
            w.writerows([{'year':'1981','month':'7','day':'17'},{'year':'1981','month':'7','day':'17'},{'year':'2025','month':'3','day':'14'}]);f.flush()
            with patch.object(t,'Swiss'),patch.object(t.ss,'Core'):
                with self.assertRaisesRegex(ValueError,'duplicate'):t.run('unused','unused',f.name)
if __name__=='__main__':unittest.main()
