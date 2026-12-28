"""Reproduce inner-planet branch and range failures without the Swiss package."""
import json
from pathlib import Path
import tempfile
import unittest

from native_model import RATE
from ss_accuracy import diagnostics
from ss_accuracy.api import run_accuracy_request
from ss_accuracy.pata_inverse import EPOCH, WitnessNative, recover_pata

ROOT = Path(__file__).resolve().parents[1]
REQUEST = json.loads((ROOT/"examples/ss_pata_mercury_series.json").read_text())
SERIES = REQUEST["arguments"]
SINGLE = {k: v for k, v in SERIES.items() if k != "neighbor_longitudes"}


class InnerPataTests(unittest.TestCase):
    def test_series_beats_motion_sign_ambiguity(self):
        single = recover_pata(**SINGLE)
        self.assertEqual(single["status"], "AMBIGUOUS")
        self.assertEqual(single["recovery"]["status"], "NEEDS_NEIGHBORS")
        self.assertIsNone(single["recovery"]["selected_index"])
        answer = run_accuracy_request(REQUEST)["result"]
        self.assertEqual(answer["candidates"], single["candidates"])
        result = answer["recovery"]
        self.assertEqual(result["status"], "SERIES_RANKED")
        a, b = result["candidates"]
        self.assertAlmostEqual(a["node_tropical_deg"], 6.827499, places=5)
        self.assertLess(a["neighbor_mae_deg"], b["neighbor_mae_deg"])
        self.assertGreater(abs(a["motion_error_deg"]), abs(b["motion_error_deg"]))
        self.assertAlmostEqual(a["longitude_error_deg"], 0)
        self.assertAlmostEqual(b["longitude_error_deg"], 0)

    def test_synthetic_neighbors_can_select_either_branch(self):
        model = WitnessNative(SINGLE["witness"], 1)
        for body in ("Mercury", "Venus"):
            t = 12345.
            solar = (model.graha(t, "Sun")+model.ayana(t)) % 360
            args = dict(SINGLE, body=body, time={"jd_ut": t+EPOCH}, longitude_deg=solar,
                        sun_longitude_deg=solar, reading={"latitude_deg":0}, elongation_change_deg=None)
            options = recover_pata(**args)["candidates"]
            self.assertEqual(len(options), 2)
            for option in options:
                series = []
                for dt in (-7, 1, 7):
                    x = option["longitude_phase_deg"]+dt*RATE[body+"S"]
                    lon = model.planet_from_phases(body, model.mean(t+dt,"Sun"), model.ap(t+dt,body), x)
                    series.append(dict(offset_days=dt, longitude_deg=(lon+model.ayana(t+dt))%360))
                recovered = recover_pata(**args, neighbor_longitudes=series)["recovery"]
                best = recovered["candidates"][recovered["selected_index"]]
                self.assertAlmostEqual(best["node_tropical_deg"], option["node_tropical_deg"])
                self.assertAlmostEqual(best["neighbor_mae_deg"], 0)

    def test_unreachable_remains_unreachable(self):
        for name, jd, lon, solar, change in [
            ("Mercury",1078250.737533592,271.92088144674943,299.52456566323747,-.05547113429219053),
            ("Venus",1079130.0335999723,128.49230082265757,82.71313267310826,-.03698829422972949),
        ]:
            args = dict(SINGLE, body=name, time={"jd_ut":jd}, longitude_deg=lon,
                        sun_longitude_deg=solar, elongation_change_deg=change, reading={"latitude_deg":0})
            out = recover_pata(**args)
            self.assertEqual(out["status"], "LONGITUDE_OUT_OF_RANGE")
            self.assertEqual(out["candidates"], [])
            limits = out["elongation_range"]
            self.assertTrue(limits["excluded_by_bounds"])
            self.assertGreater(limits["outside_by_deg"], 0)
            result = out["recovery"]
            self.assertEqual(result["status"], "MOTION_ESTIMATE")
            best = result["candidates"][result["selected_index"]]
            self.assertAlmostEqual(best["motion_error_deg"], 0, places=8)
            self.assertGreaterEqual(abs(best["longitude_error_deg"])+1e-8, limits["outside_by_deg"])
            self.assertNotIn("recovery", recover_pata(**dict(args, elongation_change_deg=None)))

    def test_no_motion_root_or_raw_input_in_log(self):
        with tempfile.TemporaryDirectory() as td:
            path = Path(td)/"trace.jsonl"
            with diagnostics.json_log(path):
                out = recover_pata(**dict(SINGLE, longitude_deg=170, elongation_change_deg=80))
            records = [json.loads(line) for line in path.read_text().splitlines()]
        self.assertEqual(out["recovery"]["status"], "NO_SOLUTION_FOUND")
        self.assertIsNone(out["recovery"]["selected_index"])
        self.assertTrue(any(r.get("bounds_exclude") for r in records))
        self.assertTrue(all(not set(r).intersection(SINGLE.keys()-{"body","ayana_sign"}) for r in records))

    def test_motion_conflict_is_disclosed(self):
        out = recover_pata(**dict(SINGLE, time={"jd_ut":1115461.66826163},
            longitude_deg=234.59611658845296, sun_longitude_deg=255.46490255557907,
            reading={"latitude_deg":0}, elongation_change_deg=.3842889324747034))
        self.assertEqual(out["status"], "MOTION_CONFLICT")
        self.assertTrue(all(c["elongation_change_deg"] < 0 for c in out["candidates"]))
        alt = out["recovery"]["candidates"][0]
        self.assertAlmostEqual(alt["longitude_error_deg"], 2.817746, places=5)
        self.assertAlmostEqual(alt["motion_error_deg"], 0)

    def test_reject_invalid_neighbors(self):
        first = SERIES["neighbor_longitudes"][0]
        for rows in ([], [first, first], [dict(first, offset_days=0)],
                     [dict(first, longitude_deg=361)], [dict(first, node=15)]):
            with self.assertRaises(ValueError):
                recover_pata(**SINGLE, neighbor_longitudes=rows)

    def test_saved_ledger_matches_both_original_runs(self):
        import csv
        from collections import Counter
        folder = ROOT/"benchmarks/ss-pata-inverse"
        prior = json.loads((folder/"comparison.json").read_text())
        report = json.loads((folder/"inner_comparison.json").read_text())
        with (folder/"inner_failures.csv").open() as stream:
            rows = list(csv.DictReader(stream))
        self.assertEqual(len({(x["body"],x["ayana_sign"],x["jd_ut"]) for x in rows}), len(rows))
        for body in ("Mercury", "Venus"):
            for sign, branch in (("1","add"),("-1","subtract")):
                section = report[body][sign]
                self.assertEqual(section["direct"], prior["bodies"][body][branch]["statuses"])
                failures = [x for x in rows if x["body"]==body and x["ayana_sign"]==sign]
                self.assertEqual(Counter(x["outcome"] for x in failures), section["recovery"])
                self.assertEqual(len(failures), section["scored"])
                for row in failures:
                    if row["direct"] == "LONGITUDE_OUT_OF_RANGE":
                        self.assertEqual(row["excluded"], "True")
                        self.assertGreater(float(row["outside_deg"]), 0.)
                        self.assertGreaterEqual(abs(float(row["longitude_error_deg"]))+1e-7,
                                                float(row["outside_deg"]))
                for field in ("longitude_error_deg", "node_error_deg"):
                    errors = [abs(float(x[field])) for x in failures]
                    self.assertAlmostEqual(sum(errors)/len(errors), section[field]["mae"], places=6)
