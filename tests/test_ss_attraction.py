"""Source-only identities, counterexamples and diagnostics."""
import json
from fractions import Fraction as Q
from pathlib import Path
import unittest

from ss_accuracy import attraction as a, ss_only as ss, exact as e

ROOT = Path(__file__).resolve().parents[1]


def sample():
    return json.loads((ROOT/"examples/ss_attraction.json").read_text())


def pair(bias=0):
    return dict(site="test", meridian_solar_centre=True, turning_points_confirmed=True,
                north=dict(kali_day=10, signed_z_deg=-4+bias, error_deg="1/60"),
                south=dict(kali_day=190, signed_z_deg=44+bias, error_deg="1/60"))


class AttractionTests(unittest.TestCase):
    def test_radial(self):
        for point in ([1, 0, 0], [0, -1, 0], [0, 0, 3], [5, -12, 7], [-8, 1, 1]):
            result = a.radial(point)
            v = list(map(Q, result["toward_centre_ratios"]))
            self.assertLess(sum(x*y for x, y in zip(point, v)), 0)
            self.assertEqual(result["moment_per_scale_about_centre"], ["0"]*3)
            self.assertEqual(a.radial([3*x for x in point]), result)
            self.assertEqual(list(map(Q, a.radial([-x for x in point])["toward_centre_ratios"])), [-x for x in v])
            self.assertIsNone(result["magnitude"])
        for bad in ([0, 0, 0], [1, 2], [1, 2, True], None):
            with self.assertRaises(ValueError):
                a.radial(bad)

    def test_orbits_and_motions(self):
        for w in ss.WITNESSES:
            for first in ("ADD", "SUBTRACT"):
                for branch in ("TRIJYA", "COSINE_FINAL_SIGHRA"):
                    r = a.run(dict(mode="ss_attraction", profile=a.PROFILE, witness=w,
                                   motion_radius=branch, first_correction=first,
                                   position_xyz=[1, 2, 3], epochs=[dict(id="only", kali_day=12345)]))
                    self.assertEqual(r["obliquity_tests"]["status"], "NO_OBSERVATIONS")
                    bodies = r["epochs"][0]["bodies"]
                    self.assertEqual(len(bodies), 7)
                    self.assertEqual(len({v["common_speed_yojana_day_exact"] for v in bodies.values()}), 1)
                    for b, info in bodies.items():
                        key = b+"_SIGHROCCA" if b in a.INNER else b
                        self.assertEqual(info["circle"], key)
                        self.assertEqual(Q(info["circle_arcmin_day_exact"]), Q(21600*e.REV[key], e.CIVIL))
                        self.assertEqual(info["karna_jya"] is None, b in ("SUN", "MOON"))
                    self.assertEqual(bodies["SUN"]["viksepa_arcmin"], 0)

    def test_campaign_trend(self):
        req = sample()
        req["epochs"].reverse()
        out = a.run(req)
        self.assertFalse(out["authenticated"] or out["native_constants_changed"])
        for key in ("force_distance_law", "solar_lunar_torque", "physical_time_law"):
            self.assertIsNone(out[key])
        trials = out["obliquity_tests"]["tests"]
        lo, hi = map(Q, trials["ss_centuries"]["slope"]["exact"])
        self.assertTrue(lo < -60 < hi < 0)
        self.assertEqual([t["overlaps"] for t in trials["ss_centuries"]["interior_checks"]], [True, True])
        self.assertFalse(out["obliquity_tests"]["native_constant_compatible"])
        self.assertTrue(all(test["status"] == "INCONSISTENT" for name, test in trials.items()
                            if name != "ss_centuries"))
        for p in out["epochs"]:
            tilt = 24-(Q(p["kali_day"])-80)/(6000*a.YEAR)
            l, h = map(Q, p["measurement"]["tilt_deg"]["exact"])
            self.assertTrue(l <= tilt <= h)

    def test_phase_alias_with_nearly_repeated_season(self):
        req = sample()
        w = req["witness"]
        for i, row in enumerate(req["epochs"]):
            t = 80 + 100*i*a.YEAR
            row["kali_day"] = str(t)
            u = ss.ayanamsa(t, first_correction="SUBTRACT")["ayanamsa_deg"]
            lon = ss.planet_state(t, "SUN", w, motion_radius="TRIJYA")["true_longitude_deg"]
            dec = ss.arc(ss.jy(24-Q(i, 60), w)*ss.jy(lon+u, w)/e.RADIUS, w)
            row["observations"] = [dict(row["observations"][0], longitude_deg=str(lon), declination_deg=str(dec))]
        trials = a.run(req)["obliquity_tests"]["tests"]
        for k in ("ss_centuries", "solar_anomaly_jya_ratio"):
            self.assertEqual(trials[k]["status"], "COMPATIBLE")

    def test_vertical_and_common_index_error(self):
        req = sample()
        req["epochs"] = [dict(id="p", kali_day=100, plumb_pair=pair())]
        r = a.run(req)
        p = r["epochs"][0]["measurement"]
        self.assertEqual(p["tilt_deg"]["exact"], ["1439/60", "1441/60"])
        self.assertEqual(p["tilt_deg"], a.plumb_pair(pair(3), 100, req["witness"])["tilt_deg"])
        self.assertTrue(r["obliquity_tests"]["native_constant_compatible"])
        self.assertEqual(r["obliquity_tests"]["tests"]["ss_centuries"]["status"], "INSUFFICIENT_VARIATION")
        for bad in (dict(pair(), site=""), dict(pair(), turning_points_confirmed=False),
                    dict(pair(), north=pair()["south"]), pair(80)):
            with self.assertRaises(ValueError):
                a.plumb_pair(bad, 100, req["witness"])

    def test_conflicts_preserved(self):
        req = sample()
        req["epochs"][1]["observations"][0]["declination_deg"] = -45
        result = a.run(req)["obliquity_tests"]
        self.assertEqual(result, {"status":"INVALID_CAMPAIGNS", "ids":["trial-1"]})
        for values in ([(0,1,1),(0,2,2)], [(0,0,0),(1,1,1),(2,5,5)]):
            self.assertEqual(a.slope_bounds([(Q(x),Q(l),Q(h),str(i)) for i,(x,l,h) in enumerate(values)])["status"],
                             "INCONSISTENT")

    def test_input_boundaries(self):
        req = sample()
        for extra in (dict(epochs=[]), dict(epochs=[req["epochs"][0]]*2),
                      dict(epochs=[dict(id="early", kali_day=str(-a.KALI_DAYS-1))]),
                      dict(epochs=[dict(id="late", kali_day=str(a.LAST_DAY+1))]),
                      dict(evidence_kind="AUTHENTICATED"), dict(first_correction="MAYBE"),
                      dict(motion_radius="BAD"), dict(independent_inputs=False),
                      dict(provenance=""), dict(gravity_constant=1)):
            with self.assertRaises(ValueError):
                a.run(dict(req, **extra))


if __name__ == "__main__":
    unittest.main()
