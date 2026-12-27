import json
from fractions import Fraction as Q
from pathlib import Path
import unittest

from ss_accuracy import dynamics as d, ss_only as ss


def example():
    path = Path(__file__).resolve().parents[1]/"examples/ss_dynamics.json"
    return dict(json.loads(path.read_text()), all_boundaries=False)


class Dynamics(unittest.TestCase):
    def test_circle_units_and_short_step(self):
        for w in ss.WITNESSES:
            out = d.run(dict(example(), witness=w))
            for b, n in (("SUN", 4320000), ("MOON", 57753336)):
                c = out["mean_circles"][b]
                self.assertEqual(20*Q(c["radius_sqrt10_factor"]), Q(324000*57753336,n))
                limit = c["short_step_geometry"]["yojana_day2"]
                angle = Q(360*n, 1577917828)
                self.assertAlmostEqual(limit, c["radius_yojana"]*float(angle*60/3438)**2)
                rows = c["centred_differences"]
                self.assertEqual(rows[-1]["half_chord_sqrt10_factor"], c["short_step_geometry"]["sqrt10_factor"])
                self.assertEqual(Q(rows[-1]["complement_sqrt10_factor"]),2*Q(rows[-2]["complement_sqrt10_factor"]))
                self.assertGreater(rows[-1]["triangle_yojana_day2"],limit)
                tiny = d.bending(b, "1/10000000000000000000000000000000000", w)
                self.assertAlmostEqual(tiny["triangle_yojana_day2"],limit)
            self.assertEqual(Q(out["short_step_moon_to_sun_geometry_ratio"]), Q(57753336,4320000))

    def test_arms_and_reflection(self):
        for w in ss.WITNESSES:
            for b in d.BODIES:
                for theta in (0, 13, 24, 45, 90):
                    n, s = [d.levers(b, t, w) for t in (theta,-theta)]
                    self.assertEqual(n["north_arm_yojana"],s["south_arm_yojana"])
                    self.assertTrue(0 <= n["south_arm_yojana"] <= n["north_arm_yojana"] <= 800)
                    if theta == 90:
                        self.assertEqual(n["north_arm_yojana"],0)
                    self.assertIsNone(n["physical_torque"])
                for x,y in ((480,640),(-480,640),(0,800),(12,17),(0,0)):
                    terms = d.reflected_pair(b,x,y)
                    self.assertEqual(sum(terms),0)
                    if y:
                        self.assertNotEqual(terms[0]+2*terms[1],0)
        with self.assertRaises(ValueError):
            d.reflected_pair("MOON",800,1)

    def test_native_envelope(self):
        for w in ss.WITNESSES:
            for first in ("ADD","SUBTRACT"):
                out = d.run(dict(example(),witness=w,first_correction=first))
                self.assertEqual({row["maximum_declination_deg_exact"] for row in out["epochs"]},{"24"})
                self.assertEqual({row["ayana_deg_exact"] for row in out["epochs"][-4:]},{"0","27","-27"})
                self.assertEqual(out["native_envelope"]["polar_boundary_deg"],"66")
                self.assertEqual(out["native_envelope"]["inverse_jya_deg"],"24")
                self.assertEqual(out["native_envelope"]["change_arcsec_per_ss_century"],0)
                self.assertEqual(out["native_envelope"]["solstice_fraction_deg"],"24")
                self.assertGreater(len({r["SUN"]["declination_deg"] for r in out["epochs"]}),1)
                for k in ("earth_gravity_magnitude","sun_torque","moon_torque","combined_torque","time_dependent_obliquity"):
                    self.assertIsNone(out["physical"][k])
                self.assertFalse(out["native_constants_changed"])
                json.dumps(out, allow_nan=False)

    def test_invalid(self):
        for change in (dict(kali_days=[]),dict(kali_days=[0,"0"]),dict(steps_days=["0"]),
                       dict(kali_days=[str(-d.KALI_DAYS-1)]),dict(kali_days=[str(d.LAST_DAY+1)]),
                       dict(witness="FITTED"),dict(steps_days=[0.125]),dict(steps_days=[2]),
                       dict(first_correction="guess"),dict(all_boundaries=1),dict(force_scale=0)):
            with self.assertRaises(ValueError):
                d.run(dict(example(), **change))

    def test_full_register(self):
        for w in ss.WITNESSES:
            self.assertEqual(d.audit_boundaries(w),dict(pre_creation_excluded=42,eligible=11903,
                                                        sign_checks=23806,mismatches=0))
