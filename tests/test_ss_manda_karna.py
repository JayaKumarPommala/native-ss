"""Check the printed-witness experiment and replay the archived Swiss comparison offline."""
import csv
import json
import math
from fractions import Fraction as Q
from pathlib import Path
import unittest

from ss_accuracy import manda_karna as mk
from ss_accuracy.lunar_reverse import project
from solver_v4 import run_request

ROOT = Path(__file__).resolve().parents[1]
HERE = ROOT/"benchmarks/ss-manda-karna"
REPORT = json.loads((HERE/"summary.json").read_text())


class KarnaTests(unittest.TestCase):
    def test_axes_and_suci(self):
        for arg, ratio in [(0, Q(49,45)), (180, Q(41,45)), (-180, Q(41,45))]:
            g = mk.geometry(arg)
            self.assertEqual(g["karna"], mk.R*ratio)
            self.assertEqual(g["fixed_sine_karna"], g["karna"])
            self.assertEqual(g["disk_arcmin"]*ratio, 32)
            self.assertEqual(g["suci_yojana"]*ratio, 1600)
        a,b = mk.geometry(90),mk.geometry(-90)
        self.assertEqual(a["disk_arcmin"], b["disk_arcmin"])
        self.assertEqual(a["manda_deg"], -b["manda_deg"])
        self.assertLess(a["projected_manda_deg"],a["manda_deg"])
        c = mk.geometry(135)
        self.assertGreater(c["projected_manda_deg"],c["manda_deg"])
        self.assertLess(a["disk_arcmin"],32)
        self.assertGreater(a["alternative_disk_arcmin"],32)
        self.assertEqual(a["suci_yojana"],50*a["disk_arcmin"])

    def test_unchanged_native_state(self):
        for w in (mk.TABLE,"GRETIL_NUMBER_WORDS"):
            for day in (Q(-2,3), Q(0), Q(36001,2), Q(1850000)):
                x = mk.state(day,"REPOSITORY",w)
                y = mk.ss.planet_state(day,"MOON",w,motion_radius="TRIJYA")
                self.assertEqual(x["longitude_deg"],y["true_longitude_deg"])
                self.assertEqual(x["latitude_arcmin"],y["latitude_arcmin"])

    def test_phases_and_injection(self):
        for p in mk.COUNTS:
            month = mk.periods(p)["anomaly"]
            rows = [mk.state(month*k,p) for k in range(3)]
            for key in ("evection_phase","tilt_phase"):
                phase = [r[key] for r in rows]
                values = [3+Q(1,4)*math.sin(math.radians(x)) for x in phase]
                self.assertAlmostEqual(mk.recover(phase,values),0.25)
            self.assertTrue(all(v==0 for v in mk.matched(p,"GRETIL_NUMBER_WORDS").values()))

    def test_mean_syzygy_degeneracy(self):
        # Two distinct coefficient pairs produce the same ideal syzygy samples.
        for d in (0,90,180,270):
            for m in (17,90,151):
                def signal(a,e):
                    return a*math.sin(math.radians(m))+e*math.sin(math.radians(2*d-m))
                if d%180 == 0:
                    self.assertAlmostEqual(signal(5,1),signal(6,2))
                else:
                    self.assertNotAlmostEqual(signal(5,1),signal(6,2))

    def test_replay_source_and_dispatch(self):
        req = json.loads((ROOT/"examples/ss_manda_karna.json").read_text())
        data = run_request(req)
        self.assertEqual(data,REPORT["source"])
        self.assertIsNone(data["historical_amplitudes_deg"])
        self.assertEqual(data["checks"]["SHUKLA_1957"]["counts"],[488211,-232234])
        self.assertEqual(data["checks"]["REPOSITORY"]["counts"],[488203,-232238])
        for check in data["checks"].values():
            self.assertTrue(all(v==0 for v in check["across_anomalies"].values()))
        for extra in ({"counts":[1,2]},{"anomalies_deg":[]},{"anomalies_deg":[True]}):
            with self.assertRaises(ValueError):
                mk.run({**req,**extra})

    def test_print_register(self):
        with (HERE/"readings.csv").open() as f:
            ledger = {r["id"]:r for r in csv.DictReader(f)}
        self.assertEqual(len(ledger),17)
        self.assertEqual([ledger["P"+str(i)]["printed_page"] for i in range(1,6)],
                         ["20","36","58","60","74"])
        self.assertIn("नास्ति",ledger["P3_NOTE"]["verified_reading"])
        self.assertIn("प्रक्षिप्तौ",ledger["P4_NOTE"]["verified_reading"])
        with (HERE.parent/"ss-lunar-reverse/evidence.csv").open() as f:
            for r in csv.DictReader(f):
                if r["id"].startswith("P"):
                    self.assertIn(r["id"],ledger)
                    self.assertTrue(r["classification"].startswith("PRINT_"))
                    self.assertEqual(r["eligible"],"no")

    def test_replay_benchmark(self):
        self.assertEqual(sum(w["SHUKLA_1957"]["days"] for w in REPORT["windows"].values()),21913)
        with (HERE/"daily.csv").open() as f, (HERE.parent/"ss-lunar-amplitudes/daily.csv").open() as g:
            data,reference = list(csv.DictReader(f)),list(csv.DictReader(g))
        self.assertEqual(len(data),7305)
        self.assertEqual([x["jd_ut"] for x in data],[x["jd_ut"] for x in reference])
        for p,column in [("SHUKLA_1957","shukla_disk_arcmin"),("REPOSITORY","repository_disk_arcmin")]:
            window = REPORT["windows"]["2011"][p]
            periods = mk.periods(p)
            error = math.fsum(abs(float(x[column])-float(y["moon_arcmin"]))
                              for x,y in zip(data,reference))/len(data)
            self.assertAlmostEqual(error,window["disk_mae_arcmin"],places=9)
            e,i = float(periods["evection"]),float(periods["inclination"])
            speed = abs(project([float(y["speed"]) for y in reference],e))
            pole = abs(project([float(y["pole_deg"]) for y in reference],i))
            self.assertAlmostEqual(speed*e/math.tau,window["swiss_evection_deg"],places=9)
            self.assertAlmostEqual(pole,window["swiss_tilt_deg"],places=9)
