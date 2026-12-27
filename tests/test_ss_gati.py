import json
import unittest
from fractions import Fraction as Q
from itertools import product
from pathlib import Path

from ss_accuracy import dynamics, gati as g, ss_only as ss

ROOT = Path(__file__).resolve().parents[1]
REQUEST = json.loads((ROOT/"examples/ss_gati.json").read_text())
W = REQUEST["witness"]


class GatiTests(unittest.TestCase):
    def test_all_eight_and_reversals(self):
        cases = [((-3,-2,-1),"VAKRĀ"), ((-1,-2,-3),"ATIVAKRĀ"),
                 ((1,0,-1),"VIKALĀ"), ((-1,0,1),"VIKALĀ"),
                 ((1,2,3),"MANDĀ"), ((3,2,1),"MANDATARĀ"), ((3,4,5),"SAMĀ"),
                 ((5,6,7),"ŚĪGHRATARĀ"), ((7,6,5),"ŚĪGHRĀ")]
        for triple, expected in cases:
            self.assertEqual(g.classify(*triple,4)[0],expected)
        for triple in [(0,0,0),(1,0,1),(-1,1,2),(1,2,1),(2,2,2)]:
            self.assertIsNone(g.classify(*triple,4)[0])
        self.assertEqual(g.classify(3,"3.9999999999999999999999",5,4)[0],"MANDĀ")

    def test_node_return_and_projections(self):
        counts = [232238,214,488,174,903,662]
        for k,row in enumerate(g.inclinations()):
            period = Q(4320000 if k == 0 else 4320000000, counts[k])
            self.assertEqual(Q(row["ss_node_period_years"]),period)
            self.assertAlmostEqual(row["ss_node_motion_deg_year"],float(-360/period))
            self.assertEqual(row["ss_arcmin"],row["arya_arcmin"])
            if k:
                self.assertEqual(row["ss_arcmin"],row["tantra_scale_arcmin"])
            if row["body"] in g.INNER:
                test = row["projection_test"]
                lo, hi = map(Q,test["projected_darpana_arcmin"])
                self.assertLess(lo,120)
                self.assertGreater(hi,120)
                self.assertEqual(Q(test["required_parts_for_exact_match"])*row["darpana_epicycle_arcmin"]/80,120)
                self.assertTrue(test["within_endpoints"])
            else:
                self.assertEqual(row["darpana_epicycle_arcmin"],row["ss_arcmin"])

    def test_entire_envelope_against_direct_latitude_and_declination(self):
        for w,node in product(ss.WITNESSES,[0,45,90,135,180,Q(401,7)]):
            env = g.lunar_envelope(node,w)
            self.assertEqual(env["paired_half_sum_deg"],24)
            peak = Q(env["peak_exact_deg"])
            # Independent grid, including every quarter degree and an off-grid node.
            for i in range(1440):
                x = Q(i,4)
                beta = ss.p.latitude_from_stage("MOON",x,node,ss.wkey(w))["latitude_arcmin"]
                delta = ss.declination(x,0,beta,w)["source_true_declination_deg"]
                self.assertLessEqual(abs(delta),peak)
                self.assertEqual(delta,g.lunar_delta(x,node,w))
            if node in (0,180):
                self.assertEqual(peak,Q(57 if node==0 else 39,2))
        self.assertEqual(g.lunar_envelope(90,W)["peak_exact_deg"],"190980/7831")
        self.assertEqual(g.lunar_envelope(-270,W)["peak_at_deg"],101.25)

    def test_both_witnesses_signs_radii_and_phase_frames(self):
        for w, first, radius in product(ss.WITNESSES,("ADD","SUBTRACT"),("TRIJYA","COSINE_FINAL_SIGHRA")):
            epoch = g.epoch(Q(180),Q(1,2),w,first,radius)
            self.assertEqual(len(epoch["planets"]),5)
            for row in epoch["planets"]:
                self.assertEqual(row["latitude_residual"],0)
                self.assertEqual(row["rate_residual"],0)
                self.assertAlmostEqual(row["delta_rate_arcmin_day"],row["projection_term"]+row["manda_term"])
            for body,r in epoch["polar_samples"].items():
                arms = dynamics.levers(body,str(r["declination_deg"]),w)
                self.assertAlmostEqual(r["balance_pull_ratio_squared"],
                                       (arms["south_arm_yojana"]/arms["north_arm_yojana"])**2)
                self.assertIsNone(r["torque"])
                self.assertIsNone(r["actual_pull_ratio"])

    def test_sample_reproduction_and_no_physical_assumptions(self):
        r = g.run(REQUEST)
        self.assertEqual(r,json.loads((ROOT/"research/siddhantic-obliquity/GATI.json").read_text()))
        self.assertFalse(r["native_constants_changed"])
        self.assertIsNone(r["epochs"][0]["planets"][0]["class"])
        self.assertEqual(r["epochs"][2]["planets"][0]["class"],"VAKRĀ")
        self.assertEqual(r["physical"],dict(earth_gravity_magnitude=None,solar_lunar_torque=None,
                                            time_dependent_obliquity=None,status="UNDERDETERMINED"))

    def test_reject_overrides_and_invalid_steps(self):
        for patch in ({"bija":1},{"gravity":1},{"first_correction":"AUTO"},{"motion_radius":"AUTO"},
                      {"step_days":0},{"step_days":0.5},{"witness":"default"},{"kali_days":[1,"1.0"]},
                      {"kali_days":[str(-g.KALI_DAYS)]},{"kali_days":[str(g.LAST_DAY)]}):
            with self.assertRaises(ValueError):
                g.run(dict(REQUEST,**patch))


if __name__ == "__main__":
    unittest.main()
