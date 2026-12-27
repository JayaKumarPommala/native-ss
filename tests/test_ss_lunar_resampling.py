"""Replay the new phase coverage without any ephemeris install."""
import csv
from fractions import Fraction as Q
import json
from pathlib import Path
import unittest

from ss_accuracy import lunar_resampling as rs, lunar_phases as ph, manda_karna as mk

HERE = Path(__file__).resolve().parents[1]/"benchmarks/ss-lunar-phases"


def read(name):
    with (HERE/name).open() as f:
        return list(csv.DictReader(f))


def identity(r):
    return tuple(str(r[k]) for k in ("year","source","phases","model","channel"))


class ResamplingTests(unittest.TestCase):
    def test_ss_grid_and_recovery(self):
        self.assertEqual(rs.TITHI,12)
        grid = list(rs.grid(2011))[:300]
        originals = [(jd,d) for jd,d in grid if d%90==0]
        for family in ("quarters","syzygies","four"):
            subset = [(jd,d) for jd,d in grid if rs.belongs(d,family)]
            self.assertEqual(len({d for jd,d in subset}),20 if family=="four" else 10)
            self.assertEqual([x for x in subset if x[1]%90==0],
                             [x for x in originals if rs.belongs(x[1],family)])
            rows = []
            for jd,d in subset:
                l,D,m,t = ph.angles(jd)
                self.assertEqual(d,D)
                lon = (l+4*ph.pair(m)[0]+0.21*ph.pair(2*d+m)[1]+0.87*ph.pair(2*d-m)[1])%360
                tilt = 4+0.03*ph.pair(2*d+t)[1]+0.08*ph.pair(2*d-t)[0]+0.16*ph.pair(t)[1]
                rows.append((jd,d,lon,tilt))
            fit,_ = rs.estimate_family(rows,family,"expanded")
            self.assertAlmostEqual(fit["evection"]["amplitude_deg"],0.87,places=11)
            self.assertAlmostEqual(fit["inclination"]["amplitude_deg"],0.16,places=11)
            base,_ = rs.estimate_family([r for r in rows if r[1]%90==0],family,"expanded")
            self.assertIsNone(base["evection"])
            if family!="four":
                self.assertIsNone(base["inclination"])
        with self.assertRaises(ValueError):
            rs.recheck(rows,[],2011,"ss")

    def test_archive_and_rank(self):
        original = read("diagnostics.csv")
        refits = read("refits.csv")
        summary = json.loads((HERE/"resampling.json").read_text())
        self.assertEqual(len(refits),54)
        self.assertCountEqual([identity(r) for r in refits],
                              [identity(r) for r in original if r["status"]=="TARGET_ALIASED"])
        self.assertIsNone(summary["historical_amplitudes_deg"])
        previous = {(int(r["year_start"]),Q(r["nominal_jd_fraction"])):r
                    for r in read("centers.csv") if int(r["D_deg"])%90==0}
        for witness in mk.ss.WITNESSES:
            values = rs.intrinsic(witness)
            self.assertEqual(values,summary["intrinsic"][witness])
            self.assertEqual(set(values.values()),{0.0})
        expected = {identity(r):r for r in refits}
        for y in rs.YEARS:
            raw = read(f"resampled-{y}.csv")
            yr = summary["windows"][str(y)]
            self.assertEqual(len(raw),yr["centers"])
            for source in ("ss","swiss"):
                rows = [(Q(r["jd_ut_fraction"]),int(r["D_deg"]),float(r[source+"_lon"]),
                         float(r[source+"_pole"])) for r in raw]
                for jd,d,lon,tilt in rows:
                    if d%90==0:
                        prior = previous[y,jd]
                        self.assertAlmostEqual(lon,float(prior[source+"_lon"]),places=9)
                        self.assertAlmostEqual(tilt,float(prior[source+"_pole"]),places=9)
                actual = rs.recheck(rows,original,y,source)
                self.assertEqual(len(actual),9)
                for r in actual:
                    a = expected[identity(r)]
                    self.assertEqual(r["refit_target_rank"],2)
                    self.assertEqual(r["rank"],r["columns"])
                    self.assertGreater(r["added_samples"],0)
                    for k in r:
                        if k in ("amplitude_deg","residual_rms_deg"):
                            self.assertAlmostEqual(r[k],float(a[k]),places=10)
                        else:
                            self.assertEqual(str(r[k]),a[k])
                fit,_ = rs.estimate_family(rows,"four","expanded")
                for key in ("evection","inclination"):
                    self.assertAlmostEqual(fit[key]["amplitude_deg"],yr[source][key],places=10)
            velocity = [(jd,d,lon,float(r["swiss_velocity_pole"]))
                        for (jd,d,lon,_),r in zip(rows,raw,strict=True)]
            for series,key in [(velocity,"velocity_pole_deg"),
                               ([r for r in velocity if r[1]%90==0],"original_velocity_pole_deg"),
                               ([r for r in rows if r[1]%90==0],"original_direction_pole_deg")]:
                fit,_ = rs.estimate_family(series,"four","expanded")
                self.assertAlmostEqual(fit["inclination"]["amplitude_deg"],yr[key],places=10)
