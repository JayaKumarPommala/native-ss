"""Offline checks for the sparse lunar experiment."""
import csv
from fractions import Fraction as Q
import json
import math
from pathlib import Path
import unittest

from ss_accuracy import lunar_phases as ph

HERE = Path(__file__).resolve().parents[1]/"benchmarks/ss-lunar-phases"
REPORT = json.loads((HERE/"summary.json").read_text())


class PhaseTests(unittest.TestCase):
    def test_half_width_is_not_a_date(self):
        self.assertEqual(ph.half_disk(),{90:("BRIGHT",6),270:("DARK",6)})
        with (HERE/"evidence.csv").open() as f:
            records = list(csv.DictReader(f))
        self.assertEqual(len(records),REPORT["evidence_checks"])
        self.assertEqual(len({r["id"] for r in records}),len(records))
        self.assertTrue(all(r["eligible"]=="no" and r["why"] and r["url"] for r in records))
        self.assertIn("UNRESOLVED",{r["classification"] for r in records})
        self.assertIsNone(REPORT["historical_amplitudes_deg"])
        self.assertEqual(ph.estimate([]),dict(samples=0,evection=None,inclination=None))

    def test_separability_and_injection(self):
        rows = []
        for jd,d in ph.schedule(2400000,2401800):
            l,D,m,t = ph.angles(jd)
            self.assertEqual(D,d)
            c,s = ph.pair(2*d-m)
            lon = (l+5*ph.pair(m)[1]+0.3*c-0.4*s+0.07*ph.pair(2*d+m)[1])%360
            tilt = 5+0.12*ph.pair(t)[0]+0.06*ph.pair(2*d+t)[1]+0.02*ph.pair(2*d-t)[0]
            rows.append((jd,lon,tilt))
        for subset in (rows[::4],rows[2::4],rows[::2]):
            r = ph.estimate(subset)
            self.assertIsNone(r["evection"])
            self.assertIsNone(r["inclination"])
        r = ph.estimate(rows)
        self.assertAlmostEqual(r["evection"]["amplitude_deg"],0.5,places=11)
        self.assertAlmostEqual(r["inclination"]["amplitude_deg"],0.12,places=11)
        partial = ph.estimate([(jd,l,None) for jd,l,_ in rows])
        self.assertEqual(partial["evection"],r["evection"])
        self.assertIsNone(partial["inclination"])

    def test_pole_wrap(self):
        def pos(d):
            return (d%360,math.degrees(math.atan(math.tan(math.radians(6))*math.sin(math.radians(d)))))
        self.assertAlmostEqual(ph.pole(pos(-1),pos(0),pos(1)),6,places=10)
        with self.assertRaises(ValueError):
            ph.pole(pos(0),pos(0),pos(0))
        for bad in [[(3,0,3),(3,1,2)],[(1,360,0)],[(2,8,91)],[(1,2,float("nan"))]]:
            with self.assertRaises(ValueError):
                ph.estimate(bad)

    def test_replay(self):
        with (HERE/"centers.csv").open() as f:
            data = list(csv.DictReader(f))
        self.assertEqual(len(data),5937)
        for year,w in REPORT["windows"].items():
            group = [r for r in data if r["year_start"]==year]
            for key in ("ss","swiss"):
                samples = [(Q(r["nominal_jd_fraction"]),float(r[key+"_lon"]),float(r[key+"_pole"]))
                           for r in group]
                out = ph.estimate(samples)
                for channel in ("evection","inclination"):
                    self.assertAlmostEqual(out[channel]["amplitude_deg"],
                        w[key]["eight"]["expanded"][channel]["amplitude_deg"],places=10)
                    for family in ("syzygies","quarters","four"):
                        self.assertIsNone(w[key][family]["expanded"][channel])
                self.assertGreater(min(w[key]["quarters"]["solar_node_bins"]),0)
