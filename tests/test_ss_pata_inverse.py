"""Forward checks use independent SS rational stage calculations, never Swiss."""
import json
from pathlib import Path
import tempfile
import unittest

from native_model import wrap
from ss_accuracy import diagnostics, ss_only
from ss_accuracy.api import run_accuracy_request
from ss_accuracy.pata_inverse import BODIES, EPOCH, recover_pata

ROOT = Path(__file__).resolve().parents[1]
EXAMPLE = json.loads((ROOT/"examples/ss_pata_inverse.json").read_text())


class PataTests(unittest.TestCase):
    def test_example_and_diagnostics(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/"events.jsonl"
            with diagnostics.json_log(path):
                out = run_accuracy_request(EXAMPLE)
            rows = [json.loads(line) for line in path.read_text().splitlines()]
        self.assertTrue(any(r["event"] == "pata_inverse" and r["status"] == "UNIQUE" for r in rows))
        json.dumps(out, allow_nan=False)
        r = out["result"]
        self.assertAlmostEqual(r["declination_deg"], -19.0719893673)
        self.assertAlmostEqual(r["latitude_deg"], .0425530130)
        self.assertAlmostEqual(r["candidates"][0]["node_tropical_deg"], 44.7909693314)

    def test_phase_roundtrip(self):
        # Non-zero latitude, both halves of the orbit, two witnesses and signs.
        covered = set()
        for witness in ss_only.WITNESSES:
            for t in (-12000, 0, 1000, 5000, 526643, 910000, 1720099):
                for k in BODIES:
                    st = ss_only.planet_state(t, k.upper(), witness, motion_radius="TRIJYA")
                    sun = ss_only.planet_state(t, "SUN", witness, motion_radius="TRIJYA")
                    direction = ("ASCENDING" if abs(wrap(float(st["latitude_argument_deg"]))) < 90
                                 else "DESCENDING")
                    covered.add((k, direction))
                    for sign in (-1, 1):
                        ay = ss_only.ayanamsa(t, first_correction="ADD" if sign == 1 else "SUBTRACT")
                        a = ay["ayanamsa_deg"]
                        dec = ss_only.declination(st["true_longitude_deg"], a, st["latitude_arcmin"], witness)
                        result = recover_pata(
                            body=k, witness=witness, ayana_sign=sign, direction=direction,
                            site=EXAMPLE["arguments"]["site"], time={"jd_ut": EPOCH+t},
                            longitude_deg=float((st["true_longitude_deg"]+a) % 360),
                            sun_longitude_deg=float((sun["true_longitude_deg"]+a) % 360),
                            reading={"declination_deg": float(dec["source_true_declination_deg"])})
                        original = float(st["mean_state"]["node_deg"])
                        errors = [abs(wrap(c["node_sidereal_deg"]-original)) for c in result["candidates"]]
                        self.assertTrue(errors and min(errors) < 1e-6, (k, t, witness, sign, result))
        self.assertEqual(len(covered), 12)

    def test_preserve_both_branches(self):
        args = dict(EXAMPLE["arguments"])
        del args["elongation_change_deg"]
        out = recover_pata(**args)
        self.assertEqual(out["status"], "AMBIGUOUS")
        self.assertEqual(len(out["candidates"]), 2)
        for change in (-1, 1):
            picked = recover_pata(**args, elongation_change_deg=change)
            self.assertEqual(picked["status"], "UNIQUE")
            self.assertGreater(change*picked["candidates"][0]["elongation_change_deg"], 0)

    def test_near_turn_and_zero_motion(self):
        # Venus near its elongation limit. A coarse sign-change scan can
        # return no solution when both phases occupy a single interval.
        from scipy.optimize import minimize_scalar
        from ss_accuracy.pata_inverse import WitnessNative
        m = WitnessNative("RANGANATHA_RECURRENCE", 1)
        day = 0.
        elong = lambda c: wrap(m.planet_from_phases("Venus", 0., m.ap(day, "Venus"), c))
        peak = -minimize_scalar(lambda c: -elong(c), bounds=(0, 180), method="bounded").fun
        args = dict(EXAMPLE["arguments"], time={"jd_ut": EPOCH}, reading={"latitude_deg": 0},
                    sun_longitude_deg=m.graha(day, "Sun"), elongation_change_deg=0)
        self.assertEqual(recover_pata(**dict(args, longitude_deg=peak-1e-6))["status"], "AMBIGUOUS")
        self.assertEqual(recover_pata(**dict(args, longitude_deg=peak+1e-6))["status"], "LONGITUDE_OUT_OF_RANGE")

    def test_frame_and_time(self):
        args = dict(EXAMPLE["arguments"])
        jd = args["time"]["jd_ut"]
        local = jd + args["site"]["longitude_deg"]/360
        self.assertEqual(recover_pata(**args), recover_pata(**dict(args, time={"local_mean_jd":local})))
        for d, expected in (("ASCENDING", 359), ("DESCENDING", 179)):
            r = recover_pata(body="Moon", time=args["time"], site=args["site"], direction=d,
                             witness=args["witness"], ayana_sign=-1, longitude_deg=359,
                             reading={"latitude_deg":0})
            self.assertAlmostEqual(r["candidates"][0]["node_tropical_deg"], expected)

    def test_refuse_inconsistent_geometry(self):
        for patch, status in [
                (dict(reading={"altitude_deg":0, "azimuth_south_west_deg":45}), "BELOW_HORIZON"),
                (dict(longitude_deg=50), "LONGITUDE_OUT_OF_RANGE"),
                (dict(reading={"latitude_deg":20}), "LATITUDE_OUT_OF_RANGE")]:
            r = recover_pata(**dict(EXAMPLE["arguments"], **patch))
            self.assertEqual(r["status"], status)
            self.assertEqual(r["candidates"], [])

    def test_validation(self):
        for patch in [dict(ayana_sign=True), dict(direction="AUTO"), dict(witness="AUTO"),
                      dict(sun_longitude_deg=None), dict(time={"jd_ut":5,"local_mean_jd":5}),
                      dict(reading={"latitude_deg":0,"declination_deg":0}),
                      dict(longitude_deg=float("nan")), dict(site={"longitude_deg":181,"latitude_deg":20})]:
            with self.subTest(patch=patch), self.assertRaises(ValueError):
                recover_pata(**dict(EXAMPLE["arguments"], **patch))


if __name__ == "__main__":
    unittest.main()
