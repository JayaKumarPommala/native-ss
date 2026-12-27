"""No Swiss dependency. Direct angular sums and offline orbit replay."""
import csv
from fractions import Fraction as Q
import json
import math
from pathlib import Path
import unittest

from ss_accuracy import lunar_coupling as c

HERE = Path(__file__).resolve().parents[1]/"benchmarks/ss-lunar-coupling"
OLD = HERE.parent/"ss-lunar-phases"


class CouplingTests(unittest.TestCase):
    def test_three_angle_sum(self):
        # Sum over anomaly M, true latitude argument u and elongation psi.
        # This evaluates the geometry without using the separated factor formula.
        n = 96
        m,eq,r2,height,_,tab_height,tab_horizontal = c.factors(n)
        expected = c.derive(n)["projected"]
        for mode,y,axis in (("full",height,[math.sin(a)**2 for a in m]),
                            ("tabular",tab_height,tab_horizontal)):
            e,upper,t = [],[],[]
            for a,delta,w in zip(m,eq,r2):
                for psi,h in zip(m,axis):
                    values = [w*(h+(1-h)*v) for v in y]
                    p = math.fsum(values)
                    e.append(p*math.cos(2*(psi-delta)-a))
                    upper.append(p*math.cos(2*(psi-delta)+a))
                    t.append(math.fsum(v*math.cos(2*(u-psi)) for v,u in zip(values,m)))
            for key,series in (("evection_phase",e),("opposite_phase",upper),("solar_node_phase",t)):
                self.assertAlmostEqual(2*math.fsum(series)/(n*n*math.fsum(r2)),
                                       expected[mode][key],places=12)

    def test_components_preserve_signed_positions(self):
        for lon,lat,sun,r in [(0,4.5,359,1),(181,-3,1,0.0025),(28,0,28,0.99)]:
            x,y,z = c.components(lon,lat,sun,r)
            a,b,k = c.inverse(x,y,z,sun)
            self.assertAlmostEqual((a-lon+180)%360-180,0)
            self.assertAlmostEqual(b,lat)
            self.assertAlmostEqual(k,r)
            self.assertAlmostEqual(x*x+y*y+z*z,r*r)
        # Diametrically different rays can have the same projected square.
        _,y,z = c.components(23,3,0,1)
        _,u,v = c.components(337,-3,0,1)
        self.assertAlmostEqual(y*y+z*z,u*u+v*v)
        self.assertLess(y*u,0)
        self.assertLess(z*v,0)
        with self.assertRaises(ValueError):
            c.inverse(0,0,1,0)
        with self.assertRaises(ValueError):
            c.components(1,0,0,-1)
        with self.assertRaises(ValueError):
            c.measure([(x,1,0,1,1,4) for x in (0,1,3)])

    def test_witnesses_and_controls(self):
        archived = json.loads((HERE/"summary.json").read_text())
        self.assertIsNone(archived["historical_amplitudes_deg"])
        for witness in c.ss.WITNESSES:
            result = c.derive(witness=witness)
            self.assertEqual(set(result["intrinsic_deg"].values()),{0.})
            p = result["projected"]
            self.assertEqual(p["no_latitude"]["solar_node_phase"],0.)
            self.assertLess(p["full"]["solar_node_phase"],0)
            self.assertEqual(p["constant_radius"]["solar_node_phase"],p["full"]["solar_node_phase"])
            self.assertLess(abs(p["full"]["opposite_phase"]),0.001)
            self.assertGreater(p["full"]["evection_phase"],0.08)
            for mode,values in p.items():
                for key,v in values.items():
                    self.assertAlmostEqual(v,archived["phase_averages"][witness]["projected"][mode][key],places=12)
        with self.assertRaises(ValueError):
            c.derive(0)

    def test_replay(self):
        archive = json.loads((HERE/"summary.json").read_text())
        prior = json.loads((OLD/"resampling.json").read_text())
        for year,w in archive["windows"].items():
            rows = dict(ss=[],swiss=[])
            with (HERE/f"geometry-{year}.csv").open() as f,(OLD/f"resampled-{year}.csv").open() as g:
                for j,(new,old) in enumerate(zip(csv.DictReader(f),csv.DictReader(g),strict=True)):
                    self.assertEqual(new["jd_ut_fraction"],old["jd_ut_fraction"])
                    jd = Q(new["jd_ut_fraction"])
                    for source,distance in (("ss","ss_karna_over_R"),("swiss","swiss_au")):
                        row = (jd,float(old[source+"_lon"]),float(new[source+"_lat_deg"]),
                               float(new[source+"_sun_deg"]),float(new[distance]),float(old[source+"_pole"]))
                        rows[source].append(row)
                        if source=="ss" and j%127==0:
                            self.assertEqual(row[1:5],c.native(jd))
            for source,series in rows.items():
                self.assertEqual(len(series),4947)
                actual = c.measure(series)
                self.assertLess(max(actual["roundtrip"].values()),1e-10)
                for section in ("projected","flat","latitude_contribution","angular_deg"):
                    for key,value in actual[section].items():
                        self.assertAlmostEqual(value,w[source][section][key],places=10)
                for key,value in actual["angular_deg"].items():
                    self.assertAlmostEqual(value,prior["windows"][year][source][key],places=10)
