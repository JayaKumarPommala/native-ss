import json
import math
from pathlib import Path
import unittest
from fractions import Fraction as Q
from ss_accuracy import exact, obliquity_history
import siddhantic_obliquity as h

ROOT=Path(__file__).resolve().parents[1]

class SiddhanticObliquity(unittest.TestCase):
    def test_evidence_no_duplicate_or_false_observations(self):
        data,records=h.load_records()
        self.assertEqual(len(records),10)
        self.assertEqual(data["authentication"]["raw_dated_solar_campaigns"],0)
        self.assertEqual(data["authentication"]["raw_dated_lunar_standstill_campaigns"],0)
        self.assertFalse(data["authentication"]["all_raw_manuscripts_authenticated"])
        a,b=h.anchor_pair(records)
        self.assertEqual(a["family"],records["BHUDHARA"]["family"])
        self.assertEqual(b["family"],records["JAI_TABLES"]["family"])
        self.assertEqual(h.arcsec(a["value_dms"])-h.arcsec(b["value_dms"]),137)

    def test_secant_exact_and_extrapolation_guard(self):
        r=h.historical_estimate(1438)
        self.assertEqual(Q(r["arcsec_exact"]),84617)
        self.assertEqual(Q(r["rate_arcsec_per_nominal_century_exact"]),Q(-13700,291))
        self.assertEqual(Q(h.historical_estimate(1729)["arcsec_exact"]),84480)
        self.assertIsNone(h.historical_estimate(2026)["mean_proxy_deg"])
        self.assertEqual(h.historical_estimate(2026,allow_extrapolation=True)["status"],"EXTRAPOLATION")
        self.assertIsNone(h.historical_estimate(-3101,allow_extrapolation=True)["mean_proxy_deg"])
        self.assertIsNone(h.historical_estimate(2031,allow_extrapolation=True)["mean_proxy_deg"])
        for y in (1438,1500,1729,2026):
            r=h.historical_estimate(y,allow_extrapolation=True)
            lo,hi=r["display_rounding_scenario_bounds_deg"]
            self.assertLessEqual(lo,r["mean_proxy_deg"])
            self.assertLessEqual(r["mean_proxy_deg"],hi)

    def test_solar_shadow_signed_and_independent(self):
        for lat in (-50,-20,0,20,50):
            for eps in (22.8,23.5,24.1):
                def shadow(z):
                    return {"height":12,"signed_shadow":12*math.tan(math.radians(z)),"shadow_error":.00001}
                campaign={"id":"fixture","epoch":{"axis":"KALI_SOLAR_YEARS","value":1},
                          "site":"synthetic","provenance":"numerical test","evidence_kind":"SYNTHETIC",
                          "season_confirmed":True,"local_apparent_noon":True,"solar_center_shadow":True,
                          "north_solstice":shadow(lat-eps),"south_solstice":shadow(lat+eps)}
                result=h.solar_shadow_campaign(campaign)
                self.assertAlmostEqual(result["modes"]["CONTINUOUS_GEOMETRY"]["representative_deg"],eps,10)
                self.assertFalse(result["authenticated"])

    def test_lunar_standstill(self):
        for eps in (22.8,23.5,24):
            for inc in (4.5,5.1):
                r=h.lunar_standstill(eps+inc,eps-inc,.01,.02)
                self.assertAlmostEqual(r["obliquity_deg"],eps)
                self.assertAlmostEqual(r["inclination_deg"],inc)
                self.assertFalse(r["authenticated"])
        for values in ((20,29), (30,20,-.1,0),(20,19,1,1)):
            with self.assertRaises(ValueError): h.lunar_standstill(*values)

    def test_coordinate_inverse_explicit_ambiguity(self):
        n=0
        for lon in range(0,360,15):
            for lat in (-5,-2,0,2,5):
                for eps in (22.8,23.5,24.1):
                    d=h.declination(lon,lat,eps)
                    r=h.infer_tilt_from_declination(lon,lat,d)
                    if r["status"]=="UNDERDETERMINED":
                        continue
                    self.assertTrue(any(abs(eps-x)<1e-7 for x in r["solutions_deg"]),r)
                    n+=1
        self.assertEqual(n,354)
        self.assertEqual(h.infer_tilt_from_declination(0,0,0)["status"],"UNDERDETERMINED")
        self.assertEqual(h.infer_tilt_from_declination(0,0,5)["status"],"INCONSISTENT")
        d=h.declination(3,5,23.5)
        self.assertEqual(h.infer_tilt_from_declination(3,5,d)["status"],"AMBIGUOUS")

    def test_rotational_nonidentifiability(self):
        for eps in (0,22,24,40,89):
            a=h.ecliptic_to_equator(123,4.5,eps);b=h.ecliptic_to_equator(267,-2,eps)
            c=h.ecliptic_to_equator(123,4.5,0);d=h.ecliptic_to_equator(267,-2,0)
            self.assertAlmostEqual(sum(x*y for x,y in zip(a,b)),sum(x*y for x,y in zip(c,d)),14)

    def test_native_cycles_and_epochs(self):
        r=h.research([1500,2030],False)
        self.assertFalse(r["native_constants_changed"])
        self.assertIsNone(r["authenticated_physical_law"])
        self.assertEqual(r["native_epoch_coverage"]["unique_epoch_boundaries"],11945)
        self.assertEqual(r["native_obliquity"]["ss_tabular_deg"],24)
        self.assertEqual(r["ideal_native_lunar_standstill"]["inclination_deg"],4.5)
        self.assertEqual(r["native_cycles"]["MOON_NODE"]["revolutions"],exact.REV["MOON_NODE"])
        self.assertAlmostEqual(r["native_cycles"]["MOON_NODE"]["period_ss_years"],18.60160697215787)
        self.assertAlmostEqual(r["native_cycles"]["MOON_APOGEE"]["period_ss_years"],8.84877806977835)

    def test_saved_swiss_benchmark(self):
        r=json.loads((ROOT/"research/siddhantic-obliquity/SUMMARY.json").read_text())
        self.assertEqual(r["swiss_version"],"2.10.03")
        self.assertEqual(r["benchmark"]["all_1500_2030"]["source_secant"]["n"],531)
        self.assertAlmostEqual(r["benchmark"]["all_1500_2030"]["source_secant"]["rmse_arcsec"],28.3620153243,8)
        self.assertEqual(r["lunar_coordinate_check"]["counts"]["AMBIGUOUS"],10)
        self.assertEqual(r["lunar_coordinate_check"]["samples"],372)
        self.assertFalse(r["historical_observation_certified"])
        for row in r["key_epochs"]:
            self.assertAlmostEqual(row["mean_proxy_deg"],h.historical_estimate(row["year"],allow_extrapolation=True)["mean_proxy_deg"],12)

if __name__=="__main__":unittest.main()
