"""Source geometry, sign, relative rates, and archived comparison checks. No Swiss dependency."""
import csv
import json
import unittest
from fractions import Fraction as Q
from pathlib import Path
from statistics import mean
from ss_accuracy import solar_clock as c, ss_only as ss, instruments as inst

ROOT = Path(__file__).resolve().parents[1]
REQ = json.loads((ROOT/"examples/ss_solar_clock.json").read_text())


class SolarClockTests(unittest.TestCase):
    def test_triangle_and_scale(self):
        self.assertEqual(c.geometric_shadow(45),12)
        self.assertAlmostEqual(float(c.geometric_shadow(30)**2),48,places=12)
        # D:N = 2:1 gives a 30° cara with half-radius sine.
        # On a 6-digit equinox shadow this yields equal declination legs.
        for d,n,s,deg in [(2,1,6,45),(1,2,6,-45),(20,10,-6,-45),(1,1,6,0)]:
            out = c.reduce_pair(d,n,s)
            self.assertAlmostEqual(out["declination_deg"],deg,places=12)
            self.assertEqual(out["bounds_deg"],[out["declination_deg"]]*2)

    def test_clock_bounds_and_hemisphere(self):
        for s in (-6,6):
            got = c.reduce_pair(34,26,s,Q(1,2),Q(1,10))
            vals = [c.reduce_pair(d,n,s+h)["declination_deg"]
                    for d in ("33.5","34.5") for n in ("25.5","26.5")
                    for h in (-Q(1,10),Q(1,10))]
            self.assertEqual(got["bounds_deg"],[min(vals),max(vals)])

    def test_no_hidden_equator_solution(self):
        self.assertEqual(c.reduce_pair(30,30,0)["status"],"NO_LATITUDE_LEVERAGE")
        self.assertEqual(c.reduce_pair(32,28,0)["status"],"EQUATOR_CONFLICT")
        self.assertIsNone(c.reduce_pair(32,28,1,0,1)["bounds_deg"])
        for args in [(1,2,3,1),(0,1,2),(1,2,3,0,-1)]:
            with self.assertRaises(ValueError):
                c.reduce_pair(*args)

    def test_known_native_period_reverses_literal_rule(self):
        for w in ss.WITNESSES:
            for dec in (-24,-15,0,15,24):
                s = inst.shadow_for_angle(Q(24),w)
                p = Q(21665)
                pair = ss.cara(dec,s,w,planet_day_prana=p)
                diff = pair["day_prana"]-pair["night_prana"]
                self.assertEqual(c.table_arc(diff/p,s,w,p),dec)

    def test_turn_ignores_orbital_epoch_but_period_does_not(self):
        a,b = [c.run(dict(REQ,kali_day=t)) for t in (90,270)]
        self.assertEqual(a["relative_turn"],b["relative_turn"])
        self.assertLess(a["solar_period_at_solstice_prana"],b["solar_period_at_solstice_prana"])
        for row in (a,b):
            bodies = row["bodies"]
            self.assertEqual(len(bodies),7)
            sun = bodies["SUN"]
            self.assertEqual(sun["latitude_arcmin"],0)
            self.assertAlmostEqual(row["solar_period_at_solstice_prana"],
                                   21600+sun["rate_arcmin_day"]*1935/1800)
            for body in bodies.values():
                self.assertAlmostEqual(body["relative_rate_arcmin_day"],
                                       body["rate_arcmin_day"]-sun["rate_arcmin_day"])
                self.assertAlmostEqual(body["elongation_from_sun_deg"],
                                       (body["longitude_deg"]-sun["longitude_deg"])%360)

    def test_input_provenance(self):
        with self.assertRaises(ValueError):
            c.run(dict(REQ,equinox_shadow_angula=6))
        req = dict(REQ,equinox_shadow_angula=6,day_cycles=40,night_cycles=20)
        del req["latitude_deg"]
        self.assertEqual(c.run(req)["shadow_source"],"supplied")
        self.assertAlmostEqual(c.run(req)["relative_turn"]["declination_deg"],45,places=12)
        with self.assertRaises(ValueError):
            c.run(dict(req,swiss_tilt=24))

    def test_moving_requires_explicit_timing(self):
        req = REQ.copy()
        del req["turn_after_rise_days"]
        with self.assertRaises(ValueError):
            c.run(req)
        del req["rise_span_days"]
        self.assertIsNone(c.run(req)["moving_central_declination_deg"])
        for extra in [dict(turn_after_rise_days=2),dict(rise_span_days=0)]:
            with self.assertRaises(ValueError):
                c.run(dict(REQ,**extra))
        self.assertAlmostEqual(float(c.moving_declination(2,1,6,0,1,Q(1,10**9))),45,places=11)
        for a,b in [(34,26),(26,34)]:
            x = c.moving_declination(a,b,6,Q(1,4),1,60)
            y = c.moving_declination(2*a,2*b,-6,Q(1,4),1,60)
            self.assertEqual(x,-y)
            self.assertGreater(abs(float(x)),abs(c.reduce_pair(a,b,6)["declination_deg"]))

    def test_archived_grid(self):
        folder = ROOT/"benchmarks/ss-solar-clock"
        summary = json.loads((folder/"summary.json").read_text())
        with (folder/"solstices.csv").open() as stream:
            rows = list(csv.DictReader(stream))
        self.assertEqual([(int(r["year"]),int(r["longitude_deg"])) for r in rows],
                         [(y,a) for y in range(1500,2031) for a in (90,270)])
        for col,m in summary["metrics"].items():
            self.assertAlmostEqual(mean(abs(float(r[col])) for r in rows),m["mae"],places=8)
        for r in rows[::101]:
            out = c.reduce_pair(r["day_minutes"],r["night_minutes"],c.geometric_shadow(24))
            self.assertAlmostEqual(abs(out["declination_deg"]),float(r["relative_turn_deg"]),places=8)
            t = c.epoch_rules.elapsed_day(r["jd_ut"],"R94_NOMINAL_JD")
            req = dict(REQ,kali_day=t,day_cycles=r["day_minutes"],night_cycles=r["night_minutes"],
                       turn_after_rise_days=r["turn_after_rise_days"],rise_span_days=r["rise_span_days"],
                       cycle_error=0,shadow_error_angula=0)
            solved = c.run(req)["moving_central_declination_deg"]
            self.assertAlmostEqual(abs(solved),float(r["ranga_moving_deg"]),places=8)
