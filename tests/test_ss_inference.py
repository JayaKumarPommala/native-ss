import json
import unittest
from fractions import Fraction as Q
from pathlib import Path
from unittest.mock import patch

from ss_accuracy import ss_inference as audit, ss_only as ss

ROOT = Path(__file__).resolve().parents[1]
EXAMPLE = json.loads((ROOT/"examples/ss_inference.json").read_text())
W = EXAMPLE["witness"]


class TestSSInference(unittest.TestCase):
    def test_inverse_withholds_amplitude_and_recovers_both_times(self):
        for w in ss.WITNESSES:
            with patch.object(audit, "PARAMAKRANTI_JYA", None):
                result = audit.lanka_inverse(w)
            for i,point in enumerate(result["boundary_inverses"]):
                self.assertEqual(len(point["roots"]),1)
                j = Q(point["roots"][0]["jya_exact"])
                self.assertEqual(sum(audit.rising(j,w)[:i+1]),point["cumulative_prana"])
                self.assertNotEqual(j,1397)
            test = result["half_prana_test"]
            if w == W:
                self.assertEqual(test["status"],"MIDDLE_TOO_LONG")
                self.assertGreater(test["middle_lower_bound_prana"],1795.5)
            else:
                self.assertEqual(test["status"],"OUTER_INTERVALS_DISJOINT")
            check = audit.lanka_check(w)
            self.assertTrue(check["within_half_of_five_prana"])
            self.assertAlmostEqual(sum(check["ii_28_forward_prana"]),5400)
            self.assertGreater(max(map(abs,check["residual_prana"])),0.5)

    def test_exact_inverse_across_table_knots(self):
        for w in ss.WITNESSES:
            for j in (1,225,1315,1397,Q(4219,3),3200):
                times = audit.rising(Q(j),w)
                for i,lon in enumerate((30,60)):
                    self.assertIn(j,audit.roots(lon,sum(times[:i+1]),w))

    def test_rate_latitude_and_disc_for_all_classes(self):
        # Algebra fixtures, not observations. Positive H permits the whole grid.
        for rates, expected in [((-3,-2,-1),"VAKRĀ"),((-1,-2,-3),"ATIVAKRĀ"),
                                ((-1,0,1),"VIKALĀ"),((1,2,3),"MANDĀ"),
                                ((3,2,1),"MANDATARĀ"),((3,4,5),"SAMĀ"),
                                ((7,6,5),"ŚĪGHRĀ"),((5,6,7),"ŚĪGHRATARĀ")]:
            a,b,c = map(Q,rates)
            recovered = []
            for v in [a,(a+b)/2,b,(b+c)/2,c]:
                h, f = audit.recover(v,4,10,ss.R,90,W)
                beta = 90*f
                recovered.append(10-6*beta/90)
                self.assertEqual(ss.R/h,f)
                ratio = 2*ss.R/(ss.R+h)
                self.assertEqual(h,ss.R*(2/ratio-1))
            self.assertEqual(audit.label(recovered,4),expected)
        self.assertIsNone(audit.label([1,2,None,4,5],4))
        self.assertEqual(audit.recover(0,4,10,ss.R,0,W)[1],0)
        for v,m in [(10,4),(12,4),(2,10)]:
            with self.assertRaises(ValueError):
                audit.recover(v,m,10,ss.R,90,W)

    def test_native_epicycle_endpoints_only(self):
        for b,cs in (("MERCURY",[132,133]),("VENUS",[260,262])):
            row = audit.projection_test(b)
            self.assertEqual(row["sighra_endpoints_deg"],cs)
            self.assertIsNone(row["physical_inclination"])
            for c,i in zip(reversed(cs),row["equivalent_arcmin_exact"]):
                self.assertEqual(Q(i)*c/360,120)
        with self.assertRaises(ValueError):
            audit.projection_test("MARS")

    def test_conditional_pole_directions(self):
        for w in ss.WITNESSES:
            for sign in ("ADD","SUBTRACT"):
                r = audit.pole_test(90,w,sign)
                self.assertTrue(r["moment_directions_independent"])
                self.assertIsNone(r["moment_magnitudes"])
        z = (0,0,1)
        x = (1,0,0)
        self.assertEqual(audit.cross(z,x),(0,1,0))
        self.assertEqual(audit.cross(audit.cross(z,x),audit.cross(z,x)),(0,0,0))

    def test_no_comparison_inputs_or_physical_outputs(self):
        with patch("ss_accuracy.gati.inclinations",side_effect=AssertionError):
            r = audit.run(dict(EXAMPLE,start_kali_day=46,days=2))
        self.assertEqual(r["planet_days"],10)
        self.assertFalse(r["native_constants_changed"])
        self.assertEqual(r["physical"],dict(earth_force=None,solar_lunar_torque=None,
                                            tilt_law=None,status="UNDERDETERMINED"))
        for scans in (r["scans"],r["alternate_scans"]):
            self.assertEqual(len(scans),5)
            for item in scans:
                self.assertEqual(sum(item["classes"].values()),2)
                self.assertEqual(sum(item["longitude_secant_comparison"].values()),2)
        event = r["scans"][0]["reversal_brackets"][0]
        self.assertEqual(event["kali_days"],[46,47])
        self.assertFalse(event["exact_station_certified"])
        self.assertAlmostEqual(event["latitude_change_arcmin"],-10.98637,places=4)

    def test_invalid_scope(self):
        for patch_req in ({"bija":1},{"mass":1},{"tilt":24},{"first_correction":"AUTO"},
                          {"motion_radius":"AUTO"},{"days":0},{"days":367},{"days":True},
                          {"start_kali_day":-int(audit.KALI_DAYS)},{"pole_days":[1,1]},
                          {"pole_days":[1.2]},{"witness":"EXTERNAL"}):
            with self.assertRaises(ValueError):
                audit.run(dict(EXAMPLE,**patch_req))


if __name__ == "__main__":
    unittest.main()
