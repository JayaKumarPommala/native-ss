import json
import math
from decimal import Decimal, getcontext
from pathlib import Path
import unittest
import physical_obliquity as p

ROOT=Path(__file__).resolve().parents[1]
try:
    import swisseph as swe
except ImportError:
    swe=None

class PhysicalObliquityTests(unittest.TestCase):
    def test_source_polynomial_and_rate(self):
        self.assertAlmostEqual(p.laskar1986(p.J2000)["mean_deg"]*3600,84381.448,9)
        self.assertAlmostEqual(p.laskar1986(p.J2000)["rate_arcsec_per_julian_century"],-46.8093,9)
        getcontext().prec=50
        coefficients="84381.448 -4680.93 -1.55 1999.25 -51.38 -249.67 -39.05 7.12 27.87 5.79 2.45".split()
        for year in range(-10000,10001,250):
            u=Decimal(year)/10000
            expected=sum(Decimal(c)*u**i for i,c in enumerate(coefficients) if i)+Decimal(coefficients[0])
            actual=p.laskar1986(p.J2000+year*365.25)["mean_deg"]*3600
            self.assertAlmostEqual(actual,float(expected),9)

    def test_analytic_rates(self):
        for func, years in ((p.laskar1986,(-9000,-5000,0,9000)),
                            (p.laskar2004,(-14000000,-100000,0,1900000))):
            for y in years:
                jd=p.J2000+y*365.25
                derivative=(func(jd+365.25/2)["mean_deg"]-func(jd-365.25/2)["mean_deg"])*360000
                self.assertAlmostEqual(func(jd)["rate_arcsec_per_julian_century"],derivative,places=4)

    def test_calendar(self):
        self.assertEqual(p.calendar_jd_tt(2000,1,1,hour_tt=12),p.J2000)
        self.assertEqual(p.calendar_jd_tt(-3101,2,18,"JULIAN"),588465.5)
        for d in ((1900,2,29),(2000,2,30),(0,0,1)):
            with self.assertRaises(ValueError):p.calendar_jd_tt(*d)
        self.assertEqual(p.calendar_jd_tt(0,3,1)-p.calendar_jd_tt(0,2,29),1)

    def test_domains_and_json(self):
        for limits,func in ((p.L86_LIMITS,p.laskar1986),(p.LA04_LIMITS,p.laskar2004)):
            for yr in limits:self.assertTrue(0<func(p.J2000+yr*365.25)["mean_deg"]<90)
            for yr in (limits[0]-1,limits[1]+1):
                with self.assertRaises(ValueError):func(p.J2000+yr*365.25)
        req=json.loads((ROOT/"examples"/"physical_obliquity_research.json").read_text())
        result=p.run_physical_obliquity(req)
        self.assertEqual(result["scope"],"EXTERNAL_RESEARCH_NOT_SS")
        self.assertFalse(result["native_constants_changed"])
        self.assertFalse(result["observational_certification"])
        self.assertIsNone(result["epochs"][-1]["external_models"]["LASKAR_1986"]["mean_deg"])
        for value in (float("nan"), float("inf"), True, "2451545"):
            with self.assertRaises(ValueError):p.evaluate(value)
        for mix in ({"id":"x","jd_tt":p.J2000,"year":2000},{"id":"x","year":2000,"month":1,"day":1}):
            with self.assertRaises(ValueError):p.run_physical_obliquity({**req,"epochs":[mix]})
        with self.assertRaises(ValueError):p.run_physical_obliquity({**req,"epochs":[req["epochs"][0]]*2})
        outside=p.evaluate(p.J2000-200001*365.25,True)
        self.assertEqual(outside["swiss"]["status"],"OUT_OF_DOMAIN")

    @unittest.skipUnless(swe is not None,"optional Swiss dependency")
    def test_direct_swiss_and_tt_calendar(self):
        for calendar,flag in (("GREGORIAN",swe.GREG_CAL),("JULIAN",swe.JUL_CAL)):
            for y in (-4999,-3101,-1,0,1,499,1500,2000,2026,2030):
                jd=p.calendar_jd_tt(y,2,18,calendar,12.5)
                self.assertAlmostEqual(jd,swe.julday(y,2,18,12.5,flag),8)
        x=p.swiss_obliquity(p.J2000)
        self.assertAlmostEqual(x["mean_deg"],23.439279444166665,10)
        self.assertAlmostEqual(x["true_deg"]-x["mean_deg"],x["nutation_obliquity_deg"],12)
        self.assertAlmostEqual(p.evaluate(p.J2000,True)["external_models"]["LASKAR_1986"]["minus_swiss_mean_arcsec"],.042001,6)

    def test_benchmark_archive(self):
        data=json.loads((ROOT/"research"/"physical-obliquity"/"COMPARISON_SUMMARY.json").read_text())
        self.assertEqual(data["native_epoch_coverage"],{
            "total":11945,"pre_creation_no_physical_mapping":42,"laskar1986_in_domain":1,
            "la2004_reduced_in_domain":45,"swiss_in_domain":3,"outside_all_physical_domains":11858})
        b=data["benchmarks"]
        self.assertEqual(b["modern_1500_2030"]["laskar1986"]["count"],531)
        self.assertLess(b["modern_1500_2030"]["laskar1986"]["max_abs_arcsec"],.1)
        self.assertEqual(b["historical_5000bce_2030"]["laskar1986"]["count"],7030)
        self.assertLess(b["historical_5000bce_2030"]["laskar1986"]["max_abs_arcsec"],1)
        self.assertEqual(b["polynomial_full_domain"]["laskar1986"]["count"],20001)
        self.assertEqual(b["long_period_swiss_domain"]["la2004_reduced"]["count"],4001)
        self.assertGreater(b["long_period_swiss_domain"]["la2004_reduced"]["rmse_arcsec"],100)
        for row in data["historical_key_epochs"]:
            jd=row["jd_tt"]
            self.assertAlmostEqual(row["laskar1986_mean_deg"],p.laskar1986(jd)["mean_deg"],12)
            if swe:self.assertAlmostEqual(row["swiss_mean_deg"],p.swiss_obliquity(jd)["mean_deg"],10)

if __name__=="__main__":unittest.main()
