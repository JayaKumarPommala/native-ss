"""Replay the primary diagnosis without the optional Swiss library."""
import csv
import json
import math
from fractions import Fraction as Q
from pathlib import Path
import unittest

from ss_accuracy import lunar_reverse as reverse

ROOT = Path(__file__).resolve().parents[1]
HERE = ROOT/"benchmarks/ss-lunar-reverse"
OLD = HERE.parent/"ss-lunar-amplitudes"
REPORT = json.loads((HERE/"summary.json").read_text())


class ReverseTests(unittest.TestCase):
    def test_literal_replay(self):
        observed = reverse.run(json.loads((ROOT/"examples/ss_lunar_reverse.json").read_text()))
        self.assertEqual(observed, REPORT["literal"])
        self.assertEqual(len(observed["literal_model"]),2)
        for row in observed["literal_model"]:
            self.assertEqual(row["latitude_limit_deg"],4.5)
            self.assertGreater(row["peak_manda_deg"],5)
            self.assertEqual(row["explicit_evection_deg"],0)
            self.assertEqual(row["explicit_inclination_modulation_deg"],0)
        self.assertIsNone(observed["independent_ss_observations"])

    def test_nonzero_injection(self):
        phases = [31,97,209]
        for a,b in [(1,0),(0,-0.25),(3,4)]:
            y = [5+a*math.cos(math.radians(x))+b*math.sin(math.radians(x)) for x in phases]
            self.assertAlmostEqual(reverse.recover(phases,y),math.hypot(a,b))
        with self.assertRaises(ValueError):
            reverse.recover([0,0,90],[1,2,3])

    def test_commentary_variants(self):
        v = reverse.commentary_disk(30)
        self.assertEqual(v["manda_karna_over_radius"], Q(16,15))
        self.assertEqual(v["shortcut_speed_deg_day"],Q(247,20))
        with self.assertRaises(ValueError):
            reverse.commentary_disk(0)

    def test_synthetic_evection_wrap_and_plane(self):
        angles = [13*j+0.75*math.cos(math.tau*j/reverse.P) for j in range(3000)]
        samples = [(j,lon%360,math.degrees(math.atan(math.tan(math.radians(5))*
                                                    math.sin(math.radians(lon)))))
                   for j,lon in enumerate(angles)]
        result = reverse.from_directions(samples)
        self.assertAlmostEqual(result["evection_deg"],0.75,places=5)
        self.assertLess(result["inclination_modulation_deg"],1e-12)

    def test_invalid_observations(self):
        data = [(j,(13*j)%360,0) for j in range(400)]
        for invalid in (data[:20],data[:11]+data[12:],[(0,0,float("nan"))]+data[1:]):
            with self.assertRaises(ValueError):
                reverse.from_directions(invalid)
        with self.assertRaises(ValueError):
            reverse.run({"mode":"ss_lunar_reverse","period":30})

    def test_swiss_archive(self):
        with (HERE/"geometry.csv").open() as f, (OLD/"daily.csv").open() as g:
            rows = list(zip(csv.DictReader(f),csv.DictReader(g),strict=True))
        self.assertEqual(len(rows),7305)
        directions, rad, area, lat, rate = [],[],[],[],[]
        for geo, old in rows:
            self.assertEqual(geo["jd_ut"],old["jd_ut"])
            b = float(geo["latitude_deg"])
            directions.append([float(geo["jd_ut"]),float(old["longitude_deg"])%360,b])
            rad.append(-2*math.log(float(geo["range_au"])))
            area.append(math.log(float(geo["hz_au2_per_day"])))
            lat.append(-2*math.log(math.cos(math.radians(b))))
            rate.append(math.log(math.radians(float(old["speed"]))))
        result = reverse.from_directions(directions)
        archived = REPORT["windows"]["2011"]["directions_only"]
        for key in ("evection_deg","inclination_modulation_deg"):
            self.assertAlmostEqual(result[key],archived[key],places=7)
        p = REPORT["prior_frequency_replay"]["period_days"]
        self.assertLess(abs(reverse.project(rate,p)-sum(reverse.project(x,p)
                            for x in (rad,area,lat))),1e-11)

    def test_explanation_and_holdouts(self):
        prior = REPORT["prior_frequency_replay"]
        self.assertAlmostEqual(prior["shortfall_pct"],49.019959,places=5)
        self.assertAlmostEqual(sum(prior["contributions_pct"].values()),100)
        self.assertEqual(set(REPORT["windows"]),{"1500","1800","2011"})
        for row in REPORT["windows"].values():
            self.assertLess(row["log_identity_residual"],1e-12)
            self.assertGreater(row["square_speed_mae_deg_day"],row["linear_speed_mae_deg_day"])
            est = row["directions_only"]
            self.assertLess(abs(est["evection_deg"]-row["speed_equivalent_deg"]),1e-5)
            self.assertLess(abs(est["inclination_modulation_deg"]-row["pole_amplitude_deg"]),1e-6)

    def test_evidence_separate(self):
        with (HERE/"evidence.csv").open() as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len({r["id"] for r in rows}),13)
        self.assertTrue(all(r["eligible"]=="no" and r["reason"] for r in rows))
