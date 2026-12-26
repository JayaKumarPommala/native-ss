import copy
import json
import math
import unittest
from fractions import Fraction as Q
from pathlib import Path
from ss_accuracy import obliquity_history as h, ss_only, exact
from solver_v4 import run_request

WITNESSES=tuple(ss_only.WITNESSES)

def shadow(z,g=12,error="0.01"):
    return {"height":str(g),"signed_shadow":str(g*math.tan(math.radians(z))),"shadow_error":error}
def campaign(lat,tilt,kind="SYNTHETIC",year=0):
    return {"id":"fixture","epoch":{"axis":"KALI_SOLAR_YEARS","value":year},"site":"synthetic",
        "provenance":"geometry fixture","evidence_kind":kind,"season_confirmed":True,
        "local_apparent_noon":True,"solar_center_shadow":True,
        "north_solstice":shadow(lat-tilt),"south_solstice":shadow(lat+tilt)}

class HistoricalObliquity(unittest.TestCase):
    def test_paired_solstices_independent_of_latitude_and_maximum(self):
        for w in WITNESSES:
            for lat in (-60,-24,-12,0,12,24,60):
                for eps in (22,24,28):
                    r=h.infer_set(campaign(lat,eps),w)
                    m=r["modes"]["CONTINUOUS_GEOMETRY"]["methods"]["OPPOSITE_SOLSTICES"]
                    self.assertAlmostEqual(m["obliquity"]["value_deg"],eps,places=10)
                    self.assertAlmostEqual(m["latitude"]["value_deg"],lat,places=10)
                    self.assertLess(abs(r["modes"]["SS_TABULAR"]["representative_deg"]-eps),1 if abs(lat)==60 else .1)
                    self.assertFalse(r["authenticated"])
    def test_one_solstice_and_equinoctial_shadow(self):
        for lat in (-45,-10,0,10,45):
            for season in ("north_solstice","south_solstice"):
                r=campaign(lat,24);del r["south_solstice" if season=="north_solstice" else "north_solstice"]
                r["equinox"]=shadow(lat)
                m=h.infer_set(r,WITNESSES[0])["modes"]["CONTINUOUS_GEOMETRY"]
                self.assertAlmostEqual(m["representative_deg"],24,places=10)
                r.pop("equinox");r["latitude_deg"]=lat
                self.assertAlmostEqual(h.infer_set(r,WITNESSES[0])["modes"]["CONTINUOUS_GEOMETRY"]["representative_deg"],24,places=10)
    def test_invalid_or_incomplete_evidence(self):
        r=campaign(18,24)
        for key in ("season_confirmed","local_apparent_noon","solar_center_shadow"):
            q=copy.deepcopy(r);q[key]=False
            with self.assertRaises(ValueError):h.infer_set(q,WITNESSES[0])
        q=copy.deepcopy(r);q["evidence_kind"]="AUTHENTICATED"
        with self.assertRaises(ValueError):h.infer_set(q,WITNESSES[0])
        q=copy.deepcopy(r);del q["south_solstice"]
        with self.assertRaises(ValueError):h.infer_set(q,WITNESSES[0])
        q=copy.deepcopy(r);q["north_solstice"]["height_error"]="12"
        with self.assertRaises(ValueError):h.infer_set(q,WITNESSES[0])
        q=copy.deepcopy(r);q["equinox"]=shadow(20)
        self.assertIsNone(h.infer_set(q,WITNESSES[0])["modes"]["CONTINUOUS_GEOMETRY"]["intersection_deg"])
    def test_epoch_boundary_coverage(self):
        for w in WITNESSES:
            x=h.epoch_coverage(w)
            self.assertEqual(x["unique_epoch_boundaries"],11945)
            self.assertEqual(x["pre_creation_boundaries"],42)
            self.assertEqual(x["mahayugas_in_manvantaras"],994)
            self.assertEqual(x["inclusive_yugas"],3976)
            self.assertEqual(x["ayana_cycles_per_kalpa"],600000)
            self.assertEqual(x["ayana_quarter_intervals_per_kalpa"],2400000)
            self.assertEqual(x["post_creation_ayana_cycles"],597630)
            self.assertEqual(x["ss_obliquity"]["ss_tabular_deg"],24)
        points=list(h.epoch_boundaries())
        self.assertEqual(points[0][0],0)
        self.assertEqual(points[-1][0],4320000000)
        self.assertTrue(all(a[0]<b[0] for a,b in zip(points,points[1:])))
        self.assertIn((Q(17064000),"CREATION_COMPLETION"),points)
        self.assertTrue(any(y==h.KALI and "CURRENT_KALI_START" in lab for y,lab in points))
        self.assertIsNone(h._epoch_summary(Q(0),WITNESSES[0])["ss_tabular_obliquity_deg"])
        for y in (h.CREATION,h.KALI,h.KALI+1800,h.KALPA):
            s=h._epoch_summary(Q(y),WITNESSES[0])
            self.assertEqual(s["ss_tabular_obliquity_deg"],24)
            self.assertIsNone(s["authenticated_observed_obliquity_deg"])
    def test_native_and_calendar_axes(self):
        self.assertEqual(h.epoch_year({"axis":"KALI_CIVIL_AHARGANA","value":0}),h.KALI)
        self.assertEqual(h.epoch_year({"axis":"CREATION_SOLAR_YEARS","value":0}),h.CREATION)
        self.assertEqual(h.epoch_year({"axis":"KALI_SOLAR_YEARS","value":-2160000}),1970784000)
        with self.assertRaises(ValueError):h.epoch_year({"axis":"PROLEPTIC_GREGORIAN_DATE","year":2001,"month":2,"day":29})
        self.assertGreater(h.epoch_year({"axis":"PROLEPTIC_GREGORIAN_DATE","year":2026,"month":1,"day":1}),h.KALI)
        from ss_accuracy import birth_calendar
        for y in (-3101,499,1500,1700,1900,2030):
            spec={"axis":"PROLEPTIC_GREGORIAN_DATE","year":y,"month":1,"day":1}
            native_day=(h.epoch_year(spec)-h.KALI)*h.YEAR
            self.assertAlmostEqual(float(native_day),birth_calendar.year_range(y,y)[0],places=8)
        self.assertAlmostEqual(h._epoch_summary(h.epoch_year({"axis":"PROLEPTIC_GREGORIAN_DATE","year":1500,"month":1,"day":1}),WITNESSES[0])["ayana_subtract_deg"],15.011003,places=6)
    def test_independent_difference_not_a_model(self):
        a,b=campaign(18,24.1,year=100),campaign(-10,23.8,year=200)
        b["id"]="second"
        x=h.run_obliquity_history({"mode":"ss_obliquity_history","observations":[a,b]})
        self.assertIsNone(x["authenticated_epoch_dependent_obliquity"])
        c=x["campaign_differences"][0]["modes"]["CONTINUOUS_GEOMETRY"]
        self.assertAlmostEqual(c["change_deg"],-.3,places=10)
        self.assertAlmostEqual(c["arcsec_per_ss_century"],-1080,places=7)
        self.assertFalse(x["campaign_differences"][0]["authenticated"])
    def test_public_dispatch_example(self):
        req=json.loads((Path(__file__).resolve().parents[1]/"examples"/"ss_obliquity_history.json").read_text())
        r=run_request(req)
        self.assertEqual(len(r["requested_epochs"]),17)
        self.assertEqual(r["epoch_coverage"]["tropic_check_degrees"],24)
        self.assertIsNone(r["authenticated_epoch_dependent_obliquity"])
        self.assertTrue(all(x["modes"]["CONTINUOUS_GEOMETRY"]["status"]=="CONSISTENT" for x in r["observation_inferences"]))

if __name__=="__main__":unittest.main()
