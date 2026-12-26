"""Native-only fixtures; no trigonometric or external reference data."""
import copy
import json
from fractions import Fraction as Q
from pathlib import Path
import unittest
from ss_accuracy import exact, ss_only, obliquity_inverse as inv

WITNESSES=tuple(ss_only.WITNESSES)
ANGLES=[(0,12),(31,47),(79,95),(152,162),(219,218),(300,304)]

def row(i,t,lon,phase,p,sign,w,uncertainty=0,shift_lon=0):
    shift=(360*Q(t)/inv.PERIOD)%360
    a=inv.ayana(Q(phase),{"shift":shift},sign)
    d=inv.arc(Q(p)*inv.jy(Q(lon)+a,w)/inv.R,w)
    return dict(id=str(i),kind="DECLINATION",body="SUN",elapsed_days=str(t),
                longitude_deg=str(Q(lon)+Q(shift_lon)),longitude_error_deg=str(uncertainty),
                declination_deg=str(d))

def request(rows,sign=-1,w=WITNESSES[0],**extra):
    return dict(mode="ss_obliquity_inverse",profile=inv.PROFILE,witness=w,
                evidence_kind="SYNTHETIC",provenance="native table construction",
                independent_inputs=True,constant_obliquity_campaign=True,ayana_sign=sign,
                observations=rows,**extra)

def contains(out,phase,p):
    # Membership in the exact polygon, checked from the original sample point
    # via bounds (the exact witness point is separately checked by forward replay).
    for cell in out["feasible_cells"]:
        a,b=map(Q,cell["phase_argument_deg"]["exact"])
        c,d=map(Q,cell["maximum_jya"]["exact"])
        if (a<=phase<=b or phase==0 and a<=360<=b) and c<=p<=d:return True
    return False

class NativeInverse(unittest.TestCase):
    def test_phase_and_amplitude(self):
        cases=0
        for w in WITNESSES:
            for sign in (-1,1):
                for phase in (0,23,90,Q(341,3),180,270,Q(719,2)):
                    for p in (1280,1397,1471):
                        obs=[row(i,t,L,phase,p,sign,w) for i,(t,L) in enumerate(ANGLES)]
                        ans=inv.run(request(obs,sign,w))
                        self.assertTrue(contains(ans,phase,p),(w,sign,phase,p,ans["status"]))
                        self.assertEqual(ans["status"],"UNIQUE_NATIVE_GEOMETRY",(w,sign,phase,p))
                        self.assertFalse(ans["authenticated"])
                        self.assertIsNone(ans["physical_time_law"])
                        cases+=1
        self.assertEqual(cases,84)
    def test_known_phase_and_epoch(self):
        for w in WITNESSES:
            obs=[row(0,0,90,0,1397,-1,w)]
            for key in ({"phase_argument_deg":0},{"reference_native_day":0}):
                ans=inv.run(request(obs,w=w,**key))
                self.assertEqual(ans["status"],"UNIQUE_NATIVE_GEOMETRY")
                self.assertEqual(ans["feasible_cells"][0]["obliquity_deg"]["exact"],["24","24"])
    def test_longitude_uncertainty_including_turns(self):
        for phase in (0,90,180,270,359):
            for w in WITNESSES:
                obs=[row(i,t,L,phase,1397,1,w,Q(1,3),Q(1,4)) for i,(t,L) in enumerate(ANGLES)]
                ans=inv.run(request(obs,1,w))
                self.assertTrue(contains(ans,phase,1397))
                self.assertGreater(len(ans["feasible_cells"]),0)
                self.assertNotEqual(ans["status"],"UNIQUE_NATIVE_GEOMETRY")
    def test_envelope_is_piecewise_affine(self):
        # Verify all generated cells independently at two interior fractions.
        for w in WITNESSES:
            obs=[row(i,t,L,90,1397,-1,w,Q(7,3),Q(1,7)) for i,(t,L) in enumerate(ANGLES)]
            rows=[inv.normalize(r,w) for r in obs]
            knots=inv.cell_knots(rows,-1,w)
            for a,b in zip(knots,knots[1:]):
                for r in rows:
                    left,right=inv.envelope(a,r,-1,w),inv.envelope(b,r,-1,w)
                    for f in (Q(1,3),Q(2,3)):
                        self.assertEqual(inv.envelope(a+(b-a)*f,r,-1,w),
                                         tuple(x+(y-x)*f for x,y in zip(left,right)))
    def test_daylength_reversal(self):
        for w in WITNESSES:
            for ratio in (Q(-2,3),Q(-1,4),Q(1,4),Q(5,6)):
                for d in (Q(-25),Q(-7,3),Q(0),Q(13,2),Q(24)):
                    a=ss_only.cara(d,12*ratio,w)
                    v=a["day_prana"]
                    self.assertEqual(inv.daylight_delta(v,ratio,w),(d,d))
        for day,q in [(0,Q(1,2)),(21600,Q(1,2)),(10800,Q(0))]:
            with self.assertRaises(ValueError):inv.daylight_delta(day,q,WITNESSES[0])
    def test_shadow_inversion_and_mixed_campaign(self):
        for w in WITNESSES:
            p,phase,sign=Q(1397),Q(123),-1
            obs=[row(i,t,L,phase,p,sign,w) for i,(t,L) in enumerate(ANGLES)]
            d=Q(obs[1].pop("declination_deg"))
            lat=Q(20)
            j=inv.jy(lat-d,w)
            a,b=inv.sqrt_interval(inv.R*inv.R-j*j)
            shadow=12*j/((a+b)/2)
            obs[1].update(kind="NOON_SHADOW",latitude_deg=str(lat),height="12",
                          signed_shadow=str(shadow),shadow_error="1/1000000000000")
            d=Q(obs[2].pop("declination_deg"))
            ratio=Q(1,3)
            day=ss_only.cara(d,12*ratio,w)["day_prana"]
            obs[2].update(kind="DAY_LENGTH",day_prana=str(day),equinox_shadow_ratio=str(ratio))
            d=Q(obs[3]["declination_deg"]);beta=Q(-3,2)
            obs[3].update(kind="GRAHA_DECLINATION",body="MOON",viksepa_deg=str(beta),declination_deg=str(d+beta))
            ans=inv.run(request(obs,sign,w))
            self.assertEqual(ans["status"],"UNIQUE_NATIVE_GEOMETRY")
            self.assertTrue(contains(ans,phase,p))
    def test_ambiguity_contradiction_and_zero(self):
        w=WITNESSES[0]
        obs=[row(0,0,90,0,1397,-1,w)]
        ans=inv.run(request(obs))
        self.assertEqual(ans["status"],"FEASIBLE_INTERVALS")
        self.assertGreater(len(ans["feasible_cells"]),1)
        opposite=copy.deepcopy(obs[0]);opposite.update(id="opposite",declination_deg="-24")
        ans=inv.run(request(obs+[opposite]))
        self.assertEqual(ans["status"],"INCONSISTENT")
        self.assertTrue(ans["first_rejecting_observation_counts"])
        zero={"id":"zero","kind":"DECLINATION","body":"SUN","longitude_deg":0,"elapsed_days":0,"declination_deg":0}
        self.assertEqual(inv.run(request([zero]))["status"],"UNDERDETERMINED_INCLUDES_ZERO")
        zero["longitude_deg"]=90
        self.assertEqual(inv.run(request([zero],phase_argument_deg=0))["status"],"ZERO_ONLY")
    def test_no_uncertified_or_circular_input_mode(self):
        w=WITNESSES[0]
        req=request([row(0,0,90,0,1397,-1,w)])
        for key,value in [("independent_inputs",False),("evidence_kind","AUTHENTICATED"),
                          ("constant_obliquity_campaign",False),("ayana_sign",True)]:
            bad={**req,key:value}
            with self.assertRaises(ValueError):inv.run(bad)
        with self.assertRaises(ValueError):inv.run({**req,"compare_swiss":True})
    def test_example(self):
        root=Path(__file__).resolve().parents[1]
        x=inv.run(json.loads((root/"examples/ss_obliquity_inverse.json").read_text()))
        self.assertEqual(x["status"],"UNIQUE_NATIVE_GEOMETRY")
        self.assertTrue(contains(x,Q(123),Q(1397)))

if __name__=="__main__":unittest.main()
