"""Regression for the complete, synthetic 23-constraint birth request."""
import json
from pathlib import Path
import unittest

from solver_v4 import run_request
from ss_accuracy.birth_time import clock_zone, parse_instant


ROOT = Path(__file__).resolve().parents[1]
FIXTURE = ROOT / "examples/birth_workflow_complete_23_constraints.json"
KINDS = {
    "longitude", "rasi", "nakshatra", "tithi", "karana", "yoga",
    "relative_longitude", "star_conjunction", "star_separation",
    "ecliptic_latitude", "altitude", "star_altitude", "local_time",
    "commutation_motion",
}
GRAHAS = {
    "Sun", "Moon", "Mercury", "Venus", "Mars", "Jupiter", "Saturn",
    "Rahu", "Ketu",
}
ZONES = {
    "UTC", "IST", "EST", "EDT", "CST", "CDT", "MST", "MDT",
    "PST", "PDT", "Asia/Kolkata", "America/New_York", "America/Chicago",
    "America/Denver", "America/Los_Angeles", "LOCAL_MEAN_TIME",
}


class CompleteBirthWorkflowTests(unittest.TestCase):
    def test_fixture_covers_all_23_constraints(self):
        req = json.loads(FIXTURE.read_text(encoding="utf-8"))
        constraints = req["constraints"]
        self.assertEqual(len(constraints), 23)
        self.assertEqual(len({c["id"] for c in constraints}), 23)
        self.assertEqual({c["kind"] for c in constraints}, KINDS)
        self.assertEqual(
            {c["body"] for c in constraints if c["kind"] == "longitude"},
            GRAHAS | {"Ascendant"},
        )
        self.assertEqual(set(req["output"]["calendars"]),
                         {"GREGORIAN", "JULIAN", "SS_AHARGANA"})
        self.assertEqual(set(req["output"]["timezones"]), ZONES)
        self.assertEqual(req["output"]["precision"], 6)

    def test_complete_blind_search_and_time_conversions(self):
        req = json.loads(FIXTURE.read_text(encoding="utf-8"))
        result = run_request(req)
        self.assertEqual(result["status"], "FEASIBLE_UNIQUE_WINDOW")
        self.assertTrue(result["search_complete"])
        self.assertEqual(result["candidate_window_count"], 1)
        self.assertEqual(result["confirmed_window_count"], 1)
        self.assertEqual(result["budget_unscreened_intervals_count"], 0)
        self.assertEqual(len(result["results"]), 1)

        c = result["results"][0]
        self.assertTrue(c["all_constraints_match_at_representative"])
        self.assertEqual(len(c["constraints"]), 23)
        self.assertEqual({row["id"] for row in c["constraints"]},
                         {row["id"] for row in req["constraints"]})
        self.assertTrue(all(row["matches"] for row in c["constraints"]))
        self.assertEqual(set(c["grahas"]), GRAHAS)
        self.assertIsNotNone(c["ascendant_nirayana_deg"])

        # The target was used to construct synthetic observations, never
        # passed as an instant/seed to the inverse solver.
        target = float(parse_instant(
            {"datetime": "-1199-08-19T04:37:00",
             "timezone": "LOCAL_MEAN_TIME"}, clock_zone("UTC"), 82.5))
        self.assertTrue(any(
            i["start_native_day"] <= target <= i["end_native_day"]
            for i in c["confirmed_intervals"]
        ))
        self.assertAlmostEqual(c["representative_native_day"], target,
                               delta=2 / 86400)
        self.assertEqual(c["birth_local"]["iso_astronomical"],
                         "-1199-08-19T04:37:00")
        self.assertGreater(c["candidate_window"]["duration_seconds"], 0)
        self.assertLess(c["candidate_window"]["duration_seconds"], 32)
        self.assertLess(c["source_replay_max_difference_arcsec"], .00036)

        # Every requested format must be present for the representative
        # and both candidate/search-window bounds.
        for converted in (
            c["time_conversions"],
            c["candidate_window"]["start_time_conversions"],
            c["candidate_window"]["end_time_conversions"],
            result["search_window"]["start_time_conversions"],
            result["search_window"]["end_time_conversions"],
        ):
            self.assertIn("ss_ahargana", converted)
            self.assertEqual(set(converted["timezones"]), ZONES)
            for data in converted["timezones"].values():
                self.assertEqual(set(data["calendars"]), {"GREGORIAN", "JULIAN"})
                for cal in data["calendars"].values():
                    self.assertRegex(cal["time"], r"^\d{2}:\d{2}:\d{2}\.\d{6}$")
        utc = c["time_conversions"]["timezones"]["UTC"]["calendars"]["GREGORIAN"]
        self.assertTrue(utc["iso_with_offset"].startswith("-1199-08-18T23:07:"))
        self.assertTrue(utc["iso_with_offset"].endswith("+00:00"))
        self.assertEqual(
            c["time_conversions"]["timezones"]["America/New_York"]["clock_status"],
            "EXTRAPOLATED_PRE_TRANSITION",
        )
        json.dumps(result, allow_nan=False)


if __name__ == "__main__":
    unittest.main()
