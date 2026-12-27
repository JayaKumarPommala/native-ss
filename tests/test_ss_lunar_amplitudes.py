"""No Swiss dependency. Test source identities and reproduce archived comparisons."""
import csv
import json
import math
import unittest
from fractions import Fraction as Q
from pathlib import Path
from statistics import mean

from ss_accuracy import lunar_amplitudes as a

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = ROOT/"benchmarks/ss-lunar-amplitudes"
REQ = json.loads((ROOT/"examples/ss_lunar_amplitudes.json").read_text())


class Amplitudes(unittest.TestCase):
    def test_exact_closure_is_not_an_extra_measurement(self):
        self.assertEqual(a.M0, 32)
        for m in [Q(9,10), 1, Q(11,10)]:
            for s in [Q(19,20), 1, Q(21,20)]:
                M, S, U = a.forward(m,s)
                self.assertEqual(a.diameters((U+M)/2, (U-M)/2), (M,U))
                result = a.inverse(M,S,U)
                self.assertEqual(result["moon_ratio_from_shadow"],m)
                self.assertEqual(result["sun_ratio"],s)
                self.assertEqual(result["closure_arcmin"],0)
                self.assertEqual(a.inverse(M,S,U+1)["closure_arcmin"],1)

    def test_burgess_worked_example(self):
        M,S,U = a.forward(Q(854*60+36,788*60+25), Q(60*60+48,58*60+58))
        self.assertEqual([round(60*x) for x in (M,S,U)], [2081,2005,5430])
        out = a.run(REQ)
        row = out["observations"][0]
        self.assertAlmostEqual(row["local_tilt_deg"],4.54623013)
        self.assertGreater(row["moon_step_deg"],row["relative_step_deg"])
        self.assertAlmostEqual(row["closure_arcmin"],0.00211776)
        self.assertIsNone(out["sampled_tilt_half_range_deg"])
        self.assertIsNone(out["independent_evection_deg"])
        self.assertIsNone(out["independent_inclination_amplitude_deg"])

    def test_distinct_signals_satisfy_same_source_rules(self):
        for A in (0, 0.5, 1.5):
            P = 30
            speed = A*math.tau/P
            M,S,U = a.forward(1+speed/float(a.MEAN_SPEED),1)
            self.assertEqual(a.inverse(M,S,U)["closure_arcmin"],0)
            signal = dict(period_days=P, disk_semiaxis_arcmin=M-a.M0)
            out = a.run(dict(REQ, isolated_disk_signal=signal))
            self.assertAlmostEqual(out["conditional_longitude_deg"],A)
            self.assertIsNone(out["independent_evection_deg"])

    def test_plane_wrap_and_sign(self):
        def y(lon):
            return -60*math.degrees(math.atan(math.tan(math.radians(5))*math.sin(math.radians(lon))))
        for left,right in [(359,1),(2,4),(179,181)]:
            self.assertAlmostEqual(a.tilt(right-left,y(left),y(right)),5)
            self.assertAlmostEqual(a.tilt(right-left,-y(left),-y(right)),5)

    def test_time_eliminates_lunar_disk_dependence(self):
        args = (32,11,21,55,-60)
        first = a.signed_plane(30,*args,elapsed_days=0.15)
        self.assertEqual(first,a.signed_plane(34,*args,elapsed_days=0.15))
        self.assertNotEqual(a.signed_plane(30,*args),a.signed_plane(34,*args))

    def test_reject_invalid_or_degenerate(self):
        for fn,args in [(a.diameters,(1,1)),(a.tilt,(180,1,2)),(a.tilt,(0,0,0)),
                        (a.longitude_amplitude,(30,-1)),(a.inverse,(32,32,float("nan"))),
                        (a.chord_plane,(32,32,90,62,2)),(a.forward,(1,10)),
                        (a.run,(dict(REQ,moon_ratio=1),))]:
            with self.assertRaises(ValueError):
                fn(*args)

    def test_partial_and_total_json_paths(self):
        with (ARCHIVE/"eclipses.csv").open() as f:
            events = list(csv.DictReader(f))
        observations = []
        for e in events:
            obs = {k:float(e[k]) for k in ("outer_arcmin","sun_arcmin",
                                            "inner_arcmin" if e["u2"] else "moon_arcmin")}
            obs["plane"] = dict(ingress_x_arcmin=float(e["x1"]), egress_x_arcmin=float(e["x4"]),
                                ingress_y_arcmin=float(e["y1"]), egress_y_arcmin=float(e["y4"]),
                                elapsed_days=float(e["u4"])-float(e["u1"]))
            observations.append(obs)
        result = a.run(dict(REQ, observations=observations))
        for actual, event in zip(result["observations"],events):
            self.assertAlmostEqual(actual["local_tilt_deg"],float(event["timed_deg"]))
        self.assertIsNone(result["independent_inclination_amplitude_deg"])
        self.assertGreater(result["sampled_tilt_half_range_deg"],0)

    def test_archive_events(self):
        report = json.loads((ARCHIVE/"summary.json").read_text())
        with (ARCHIVE/"eclipses.csv").open() as f:
            events = list(csv.DictReader(f))
        self.assertEqual(len(events),819)
        self.assertEqual(len({e["jd_ut"] for e in events}),819)
        self.assertEqual(sum(bool(e["u2"]) for e in events),367)
        self.assertEqual(sum(bool(e["chord_deg"]) for e in events),814)
        for key in ("chord", "timed", "signed", "arc"):
            errors = [abs(float(e[key+"_deg"])-float(e["pole_deg"]))*3600
                      for e in events if e[key+"_deg"]]
            prefix = key if key != "arc" else "tilt"
            self.assertAlmostEqual(mean(errors),report["eclipses"][prefix+"_mae_arcsec"])
        for e in events:
            timed = a.signed_plane(*[float(e[k]) for k in ("moon_arcmin","sun_arcmin","y1","y4","x1","x4")],
                                   elapsed_days=float(e["u4"])-float(e["u1"]))
            self.assertAlmostEqual(timed["local_tilt_deg"],float(e["timed_deg"]))

    def test_archive_daily_spectrum(self):
        report = json.loads((ARCHIVE/"summary.json").read_text())
        with (ARCHIVE/"daily.csv").open() as f:
            days = list(csv.DictReader(f))
        self.assertEqual(len(days),7305)
        weights = [math.sin(math.pi*j/(len(days)-1))**2 for j in range(len(days))]
        spec = report["spectra"]["full"]
        def harmonic(key, period):
            x = [float(r[key]) for r in days]
            center = sum(w*v for w,v in zip(weights,x))/sum(weights)
            z = sum(w*(v-center)*complex(math.cos(j*math.tau/period), math.sin(j*math.tau/period))
                    for j,(w,v) in enumerate(zip(weights,x)))
            return 2*abs(z)/sum(weights)
        P = spec["evection_days"]
        self.assertAlmostEqual(a.longitude_amplitude(P,harmonic("moon_arcmin",P)),spec["iv_proxy_deg"])
        self.assertAlmostEqual(harmonic("pole_deg",spec["inclination_days"]), spec["pole_inclination_deg"])
        self.assertAlmostEqual(harmonic("speed",P)*P/math.tau,spec["swiss_speed_equivalent_deg"])
        self.assertLess(abs(spec["swiss_longitude_deg"]-spec["swiss_speed_equivalent_deg"]),1e-5)
        self.assertTrue(all(v is None for v in report["source_only"].values()))
        self.assertLess(report["recent_eclipses"]["pole"]["half_range_deg"],
                        report["daily"]["pole"]["half_range_deg"]/10)
