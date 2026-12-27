"""Independent SS identities and archived Swiss comparisons. No Swiss dependency."""
import csv
import json
import unittest
from fractions import Fraction as Q
from pathlib import Path
from statistics import mean

from ss_accuracy import lunar_orbit as l

ROOT = Path(__file__).resolve().parents[1]
EXAMPLE = json.loads((ROOT/"examples/ss_lunar_orbit.json").read_text())
WS = tuple(l.ss.WITNESSES)


class LunarOrbitTests(unittest.TestCase):
    def test_krta_kali_and_signed_rates(self):
        for w in WS:
            k = l.trace(0,w)
            self.assertEqual((k["mandocca_deg"],k["pata_deg"]),(90,180))
            r = l.trace(-Q(1577917828,2),w)
            self.assertEqual((r["mandocca_deg"],r["pata_deg"]),(270,180))
            t = Q(17,7)
            r = l.trace(t,w)
            self.assertEqual(r["mandocca_deg"],90+t*360*488203/1577917828)
            self.assertEqual(r["pata_deg"],180-t*360*232238/1577917828)
        for key,turns in zip(("anomalistic","draconic","synodic"),(57265133,57985574,53433336)):
            self.assertEqual(l.periods()[key],Q(1577917828,turns))

    def test_burgess_1860_ii_47_to_49(self):
        for w in WS:
            r = l.trace(Q("1811945.42453"),w)
            self.assertEqual(r["jya_difference"],174)
            self.assertEqual(round(60*r["anomalistic_rate_arcmin_day"]),783*60+54)
            self.assertEqual(round(60*r["motion_correction_arcmin_day"]),-(53*60+31))
            self.assertEqual(round(60*r["moon_rate_arcmin_day"]),737*60+4)
            self.assertEqual(round(60*r["moon_deg"]),347*60+39)

    def test_latitude_crossings_and_extrema(self):
        for w in WS:
            for node in (0,101,355):
                for i,expected in enumerate((0,270,0,-270)):
                    r = l.rules.latitude_from_stage("MOON",(node+i*90)%360,node,l.ss.wkey(w))
                    self.assertEqual(r["latitude_arcmin"],expected)
                    self.assertEqual(r["corrected_node_deg"],node)

    def test_slope_limits_and_replay(self):
        for w in WS:
            lo,hi = l.advance_limits(w)
            self.assertGreater(lo,0)
            for day in [0,-1,Q(1,4),Q("1811945.42453"),1900000]+list(range(31)):
                r = l.trace(day,w)
                self.assertEqual(l._positions(day,w),[r["sun_deg"],r["moon_deg"]])
                self.assertTrue(lo <= r["following_day_advance_arcmin"] <= hi)
                self.assertLessEqual(abs(r["viksepa_arcmin"]),270)
                self.assertEqual(r["relative_bhukti_arcmin_day"],
                                 r["moon_rate_arcmin_day"]-r["sun_rate_arcmin_day"])

    def test_tithi_across_wrap_and_event_node(self):
        for w in WS:
            for d in [0,14,29,30,Q("1811945.42453")]:
                r = l.trace(d,w)
                hit = l.next_tithi(d,w)
                linear = l.exact.panchanga_linear_end(r["sun_deg"],r["moon_deg"],
                                  r["sun_rate_arcmin_day"],r["moon_rate_arcmin_day"])
                self.assertEqual(hit["linear_days"],linear["next_boundary_nadi"]["tithi"]/60)
                self.assertLessEqual(abs(hit["closure_arcsec"]),l.ANGULAR_TOLERANCE*3600)
                self.assertEqual(hit["pata_deg"],(r["pata_deg"]+l.rate("MOON_NODE")*hit["refined_days"])%360)
                new = l.trace(d+hit["refined_days"],w)
                self.assertEqual(hit["viksepa_arcmin"],new["viksepa_arcmin"])
                self.assertTrue(0<hit["refined_days"]<2)
            self.assertEqual(l.next_tithi(29,w)["target_deg"],0)

    def test_no_frame_or_fit_override(self):
        for extra in (dict(kali_day=0.5),dict(witness="unlisted"),dict(node_offset=1),dict(moon_rate=9)):
            with self.assertRaises(ValueError):
                l.run(dict(EXAMPLE,**extra))
        out = l.run(EXAMPLE)
        self.assertEqual(out["limits"]["absolute_latitude_arcmin"],270)
        self.assertLess(abs(out["chord_control"]["elongation_deg"]-out["state"]["elongation_deg"]),0.01)

    def test_archived_results(self):
        folder = ROOT/"benchmarks/ss-lunar-orbit"
        report = json.loads((folder/"summary.json").read_text())
        for label in ("gretil","ranga"):
            self.assertEqual(report["daily_2011_2030"][label]["samples"],7305)
            with (folder/(label+".csv")).open() as stream:
                rows = list(csv.DictReader(stream))
            self.assertEqual(len(rows),1062)
            self.assertEqual(set(int(x["tithi"]) for x in rows),set(range(1,31)))
            check = report["solstices"][label]
            for k,m in check["errors"].items():
                self.assertAlmostEqual(mean(abs(float(r[k])) for r in rows),m["mae"],places=8)
            for k,n in check["outside"].items():
                self.assertEqual(n,sum(float(r[k])>0 for r in rows))
            self.assertLess(check["errors"]["refined_closure_arcsec"]["max_abs"],0.000001)
