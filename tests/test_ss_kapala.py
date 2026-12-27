"""Gold pin and kapāla tests. Every generated observation is synthetic."""
import json
import unittest
from fractions import Fraction as Q
from pathlib import Path

from ss_accuracy import kapala as k, ss_only as ss

ROOT = Path(__file__).resolve().parents[1]
REQ = json.loads((ROOT/"examples/ss_kapala.json").read_text())
SAMPLES = json.loads((ROOT/"examples/ss_instruments_synthetic.json").read_text())["campaigns"]


class KapalaTests(unittest.TestCase):
    def test_geometry_and_two_independent_eliminations(self):
        summary = k.gauge()
        geo = summary["conditional_hemisphere"]
        self.assertEqual(Q(summary["pin_linear_weight_masha_per_angula"]),Q(5,6))
        self.assertEqual(Q(summary["nominal_water_pala_per_prana"]),Q(1,6))
        self.assertEqual(k.cap_volume_factor(6,0),0)
        self.assertEqual(k.cap_volume_factor(6,3),45)
        self.assertEqual(k.cap_volume_factor(6,6),144)
        self.assertEqual(Q(geo["water_at_half_depth_pala"]),Q(75,4))
        for multiplier in (Q(1),Q(2),Q(17,5)):
            # Arbitrary dimensionless scaling checks, no physical densities.
            d2 = Q(geo["diameter_squared_times_U_S"])/multiplier
            v = Q(geo["mean_speed_over_U_S"])*multiplier
            self.assertEqual(d2*v,Q(8,5))
            self.assertEqual(d2*v/4,Q(144,360))
        for depth in (-1,7):
            with self.assertRaises(ValueError):
                k.cap_volume_factor(6,depth)

    def test_same_clock_scale_cancels_but_flow_changes(self):
        for w in ss.WITNESSES:
            for d,n,s in ((34,26,5),(26,34,-5)):
                p, tilt = k.relative_time(d,n,"1/50",s,"1/500",w)
                scaled, same = k.relative_time(3*d,3*n,"3/50",s,"1/500",w)
                self.assertEqual(tilt,same)
                self.assertGreater(tilt[0],0)
                self.assertEqual(p["asymmetry"],scaled["asymmetry"])
                for name,values in p["conditional_full_fill"].items():
                    for v,v3 in zip(values,scaled["conditional_full_fill"][name]):
                        self.assertAlmostEqual(v3,3*v)
                _, drift = k.relative_time(3*d,n,0,s,0,w)
                self.assertNotEqual(tilt,drift)

    def test_paired_readings_and_reversal(self):
        for w in ss.WITNESSES:
            row = SAMPLES[1].copy()
            for name in ("north_day_cycles","north_night_cycles","south_day_cycles",
                         "south_night_cycles","cycle_error"):
                row[name] = str(2*Q(row[name]))
            out, band = k.campaign(row,w,k.inst.lanka_band(w))
            self.assertEqual(out["nominal_clock_control"],"INSTRUMENT_CONFLICT")
            self.assertEqual(out["status"],"BOUNDED")
            self.assertFalse(out["north"]["nominal_period_possible"])
            self.assertTrue(band[0] < 24 < band[1])
            bad = dict(row,north_day_cycles=row["north_night_cycles"])
            self.assertIsNone(k.campaign(bad,w,k.inst.lanka_band(w))[1])

    def test_equator_and_conflicts(self):
        for w in ss.WITNESSES:
            self.assertEqual(k.relative_time(30,30,0,0,0,w)[0]["status"],"NO_LATITUDE_LEVERAGE")
            self.assertEqual(k.relative_time(30,29,0,0,0,w)[0]["status"],"EQUATOR_CONFLICT")
            self.assertEqual(k.campaign(SAMPLES[0],w,k.inst.lanka_band(w))[0]["status"],"SHADOW_ONLY")

    def test_moment_envelope_covers_intermediate_alignments(self):
        for w in ss.WITNESSES:
            for a,z in ((Q(0),Q(6)),(Q(23),Q(25)),(Q(24),Q(24))):
                lo,hi = k.balance_range((a,z),w)
                for j in range(13):
                    tilt = a+(z-a)*j/12
                    for n in range(-9,10):
                        ratio = float(ss.jy(90-tilt,w)/ss.jy(90-tilt+Q(n,2),w))
                        self.assertTrue(lo <= ratio <= hi)
            self.assertIsNone(k.balance_range((Q(85),Q(86)),w))

    def test_dated_results_suppress_invalid_changes(self):
        for w in ss.WITNESSES:
            r = k.evaluate(SAMPLES,w)
            low,high = r["unverified_changes"][0]["tilt_change_deg"]
            self.assertTrue(low < 0 < high)
            rows = [SAMPLES[0],dict(SAMPLES[1],south_shadow=0)]
            self.assertIsNone(k.evaluate(rows,w)["unverified_changes"][0]["deg_per_native_day"])

    def test_no_free_physical_constants(self):
        for patch in ({"gold_density":1},{"bija":1},{"diameter":1},{"gravity":1},
                      {"campaigns":SAMPLES[::-1]},{"campaigns":[dict(SAMPLES[0],cycle_error=-1)]}):
            with self.assertRaises(ValueError):
                k.run(dict(REQ,**patch))

    def test_recorded_json_and_no_authentication_by_simulation(self):
        r = k.run(REQ)
        self.assertEqual(r,json.loads((ROOT/"research/siddhantic-obliquity/KAPALA.json").read_text()))
        for result in (r,k.run(dict(REQ,campaigns=SAMPLES))):
            self.assertEqual(result["authenticated_campaigns"],0)
            self.assertFalse(result["native_constants_changed"])
            self.assertEqual(result["physical"],dict(earth_gravity_magnitude=None,
                             solar_lunar_torque=None,time_dependent_obliquity=None,
                             status="UNDERDETERMINED"))


if __name__ == "__main__":
    unittest.main()
