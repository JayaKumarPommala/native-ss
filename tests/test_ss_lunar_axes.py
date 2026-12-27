"""SS lunar deductions and archived checks, without an ephemeris dependency."""
import csv
import json
import math
from fractions import Fraction as Q
from pathlib import Path
import unittest
from statistics import mean

from ss_accuracy import lunar_axes as a

ROOT = Path(__file__).resolve().parents[1]
REQ = json.loads((ROOT/"examples/ss_lunar_axes.json").read_text())


class AxesTests(unittest.TestCase):
    def test_chapter_xii_rates(self):
        for body,c in a.CIRCUITS.items():
            self.assertEqual(abs(a.RATES[body])*c,360*Q("11858.71693"))
        self.assertLess(a.RATES["node"],0)
        self.assertAlmostEqual(float(360/a.EVECTION),31.81187263,places=8)
        self.assertAlmostEqual(float(360/a.NODE_AXIS),173.31230911,places=8)
        self.assertAlmostEqual(a.gain(a.EVECTION),-a.gain(a.MIRROR),places=12)

    def test_common_origin_and_advance(self):
        angles = REQ["mean_angles_deg"]
        p = a.phases(**angles)
        self.assertEqual(p,a.phases(**{k:v+91 for k,v in angles.items()}))
        for dt in ["-1/3",45,180]:
            q = a.run(dict(REQ,elapsed_days=dt))["phases"]
            for k,v in (("evection_deg",a.EVECTION),("solar_node_axis_deg",a.NODE_AXIS)):
                self.assertAlmostEqual(q[k],float((p[k]+v*Q(dt))%360),places=11)
        for d in (0,180):
            z = a.phases(d,0,87,67)
            self.assertEqual((z["evection_deg"]+z["anomaly_from_perigee_deg"])%360,0)

    def test_four_samples(self):
        def wave(rate,t):
            return math.sin(math.radians(float(rate*t)+17))
        for base in [0,14,810,-4]:
            def measurements(t):
                return 350+float(a.SYN*t)+7*wave(a.ANOM,t)+3*wave(2*a.SYN,t)
            values = [measurements(base+h)%360 for h in a.OFFSETS]
            self.assertAlmostEqual(a.mixed_difference(values),0,places=10)
            changed = [(measurements(base+h)+2*wave(a.EVECTION,base+h))%360 for h in a.OFFSETS]
            self.assertAlmostEqual(a.mixed_difference(changed),2*wave(a.EVECTION,base),places=10)

    def test_geometry_and_local_sign(self):
        out = a.run(REQ)
        self.assertAlmostEqual(out["observed_mutual_inclination_deg"],math.degrees(math.atan(1/12)))
        self.assertEqual(out["projection_arcmin"]["center"],[0,10.5])
        self.assertEqual(out["projection_arcmin"]["radius"],8.5)
        self.assertEqual(a.parallax(-1)["rounded_rule_arcmin"],-49)
        self.assertEqual(a.parallax(0)["mean_motion_arcmin"],0)
        self.assertEqual(a.inclination([[1,0,0],[0,2,0]],[[0,7,0],[5,0,0]]),0)
        self.assertEqual(a.projected_circle([(1,2),(2,4),(4,8)])["status"],"DEGENERATE")
        self.assertIsNone(out["source_inclination_law"])
        self.assertIsNone(out["source_evection_amplitude_deg"])

    def test_reject_degenerate_or_fitted_inputs(self):
        for change in (dict(correction=1),dict(signed_zenith_ratio=2),dict(elongations_deg=[1]*3),
                       dict(geocentric_rays={"sun":[[1,0,0],[2,0,0]],"moon":[[1,0,0],[0,1,0]]})):
            with self.assertRaises(ValueError):
                a.run(dict(REQ,**change))
        with self.assertRaises(ValueError):
            a.lunar_contact(2,1,3,"after")

    def test_archived_grids(self):
        folder = ROOT/"benchmarks/ss-lunar-axes"
        report = json.loads((folder/"summary.json").read_text())
        self.assertEqual(report["ss"],a.run({"mode":"ss_lunar_axes","profile":a.PROFILE}))
        for name,count,section in [("daily",7305,"daily_tilt"),("solstices",1062,"solstice_tilt")]:
            with (folder/(name+".csv")).open() as stream:
                rows = list(csv.DictReader(stream))
            self.assertEqual(len(rows),count)
            self.assertEqual(len(set(r["jd_ut"] for r in rows)),count)
            for key,col in [("mae_arcsec","velocity_tilt_deg"),("vs_ecliptic_mae_arcsec","ecliptic_tilt_deg")]:
                val = mean(abs(float(r["ray_tilt_deg"])-float(r[col]))*3600 for r in rows)
                self.assertAlmostEqual(val,report[section][key],places=7)
            if name=="daily":
                for key,rate,field in [("mixed_deg",a.EVECTION,"mixed_evection_deg"),
                                       ("ray_tilt_deg",a.NODE_AXIS,"tilt_axis_deg")]:
                    vals = [float(r[key]) for r in rows]
                    center = mean(vals)
                    z = sum((x-center)*complex(math.cos(phi),math.sin(phi))
                            for x,phi in zip(vals,(math.radians(i*float(rate)) for i in range(count))))
                    self.assertAlmostEqual(2*abs(z)/count,report["fixed_frequency"]["full"][field],places=8)
