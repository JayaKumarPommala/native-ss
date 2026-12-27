import json
import unittest
from fractions import Fraction as Q
from pathlib import Path

from ss_accuracy import instruments as i, ss_only as ss

ROOT = Path(__file__).resolve().parents[1]
REQUEST = json.loads((ROOT/"examples/ss_instruments.json").read_text())
W = REQUEST.get("witness","GRETIL_NUMBER_WORDS")


def fixture(w=W, lat=24, tilt=24, day=0):
    """Tests only. Generate independent readings on the declared native scale."""
    values = [i.shadow_for_angle(lat-d,w) for d in (0,tilt,-tilt)]
    total = sum(i.solar_day_band(w))/2
    asym = 4*ss.cara(tilt,values[0],w)["cara_prana"]/i.PER_CYCLE
    d, n = (total+asym)/2, (total-asym)/2
    return dict(citation="SYNTHETIC TEST ONLY",kali_day=day,
                equinox_shadow=str(values[0]),north_shadow=str(values[1]),
                south_shadow=str(values[2]),shadow_error="1/100000",
                north_day_cycles=str(d),north_night_cycles=str(n),
                south_day_cycles=str(n),south_night_cycles=str(d),cycle_error="1/100000")


class Instruments(unittest.TestCase):
    def test_clock_meridian_and_fill_units(self):
        scale = i.clock_scale()
        rows = scale["first_quadrant"]
        self.assertEqual(sum(Q(r["cycles"]) for r in rows),15)
        self.assertEqual([r["meridian_from_equinox_deg"] for r in rows],[30,60,90])
        self.assertEqual([r["remainder_prana"] for r in rows],[230,355,135])
        self.assertEqual(scale["ideal_full_fill_pala_per_prana"],"1/6")
        self.assertEqual(scale["ideal_full_fill_pala_per_sidereal_day"],3600)

    def test_conditional_interval_and_exclusions(self):
        for w in ss.WITNESSES:
            low,high = i.lanka_band(w)
            self.assertTrue(low < 24 < high)
            for k in range(33):
                j = ss.jy(low+(high-low)*k/32,w)
                self.assertTrue(all(abs(a-b)<=Q(5,2) for a,b in
                                    zip(i.inference.rising(j,w),ss.LANKA[:3])))
            for x in (low-Q(1,10000),high+Q(1,10000)):
                self.assertTrue(any(abs(a-b)>Q(5,2) for a,b in
                                    zip(i.inference.rising(ss.jy(x,w),w),ss.LANKA[:3])))

    def test_joint_recovery_in_both_hemispheres_and_at_equator(self):
        for w in ss.WITNESSES:
            band = i.lanka_band(w)
            for lat in (-24,0,12,24):
                result, bounds = i.reading(fixture(w,lat),w,band)
                self.assertEqual(result["status"],"BOUNDED")
                self.assertTrue(bounds[0]<=24<=bounds[1])
                self.assertEqual(result["clock"]["north"]["status"],
                                 "BOUNDED" if lat else "NO_STABLE_LATITUDE_LEVERAGE")
            day = sum(i.solar_day_band(w))/4
            self.assertEqual(i.clock_tilt(day+1,day-1,0,(0,0),w)[0],"EQUATOR_CONFLICT")
            self.assertEqual(i.clock_tilt(day,day,0,(0,0),w)[0],"NO_STABLE_LATITUDE_LEVERAGE")

    def test_common_clock_offset_and_wrong_day(self):
        total = sum(i.solar_day_band(W))/2
        a,b = (total+7)/2,(total-7)/2
        ratio = (Q(1,2),Q(1,2))
        for shift in (Q(1,1000),Q(-1,1000)):
            self.assertEqual(i.clock_tilt(a,b,0,ratio,W),i.clock_tilt(a+shift,b+shift,0,ratio,W))
        bad = dict(fixture(),north_day_cycles=34,north_night_cycles=26)
        result, bounds = i.reading(bad,W,i.lanka_band(W))
        self.assertEqual(result["clock"]["north"]["status"],"SOLAR_DAY_CONFLICT")
        self.assertIsNone(bounds)

    def test_changes_do_not_fit_or_clip_to_undated_table(self):
        result = i.evaluate([fixture(tilt=23),fixture(day=365,tilt=24)],W)
        self.assertIsNone(result["unverified_campaigns"][0]["overlap_with_undated_lanka_deg"])
        low,high = result["unverified_changes"][0]["tilt_change_deg"]
        self.assertTrue(low < 1 < high)
        bad = dict(fixture(day=365),south_shadow=0)
        failure = i.evaluate([fixture(),bad],W)
        self.assertEqual(failure["unverified_campaigns"][1]["status"],"INSTRUMENT_CONFLICT")
        self.assertIsNone(failure["unverified_changes"][0]["secant_deg_per_day"])

    def test_hoops_clock_precision_and_torque(self):
        for w in ss.WITNESSES:
            r = i.predicted(Q(24),w)
            self.assertAlmostEqual(r["hoops"][2]["axis_offset_per_radius"],1397/3438)
            for site in r["sites"]:
                recovery = site["synthetic_recovery"]
                self.assertEqual(recovery["shadow_tilt_deg"],[24,24])
            intervals = [v["tilt_deg"] for v in recovery["clock_tilt"]]
            self.assertEqual(intervals[-1],[24,24])
            for wide,narrow in zip(intervals,intervals[1:]):
                self.assertLess(wide[0],narrow[0])
                self.assertGreater(wide[1],narrow[1])
            ratios = [v["balance_moon_over_sun"] for v in i.torque_geometry(Q(24),w)]
            self.assertTrue(ratios[0] > 1 == ratios[1] > ratios[2])

    def test_synthetic_example_is_never_promoted(self):
        req = json.loads((ROOT/"examples/ss_instruments_synthetic.json").read_text())
        out = i.run(req)
        self.assertEqual(out["authenticated_campaigns"],0)
        self.assertIsNone(out["physical"]["time_dependent_obliquity"])
        for r in out["results"]:
            self.assertEqual(len(r["unverified_changes"]),1)
            lo,hi = r["unverified_changes"][0]["tilt_change_deg"]
            self.assertTrue(lo < 0 < hi)

    def test_unsupported_inputs(self):
        for patch in ({"bija":1},{"gravity":1},{"campaigns":[fixture(),fixture()]},
                      {"campaigns":[dict(fixture(),shadow_error=-1)]},
                      {"campaigns":[dict(fixture(),north_shadow=0.0)]},
                      {"campaigns":[dict(fixture(),citation="")]},
                      {"campaigns":[dict(fixture(),north_night_cycles=0)]}):
            with self.assertRaises(ValueError):
                i.run(dict(REQUEST,**patch))

    def test_reproduce_and_separate_evidence(self):
        r = i.run(REQUEST)
        self.assertEqual(r,json.loads((ROOT/"research/siddhantic-obliquity/INSTRUMENTS.json").read_text()))
        self.assertTrue(all(r["physical"][k] is None for k in
                        ("earth_gravity_magnitude","solar_lunar_torque","time_dependent_obliquity")))
        self.assertFalse(r["native_constants_changed"])
        self.assertEqual(i.run(dict(REQUEST,campaigns=[fixture()]))["authenticated_campaigns"],0)


if __name__ == "__main__":
    unittest.main()
