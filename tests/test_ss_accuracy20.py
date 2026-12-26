from pathlib import Path
from fractions import Fraction as F
import sys,unittest
import mpmath as mp
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'research'/'ss-accuracy'))
import independent_ss_reference as ref
from ss_accuracy import events20 as ev,kinematics20 as k,ss_only as s
from ss_accuracy.api import run_accuracy_request
from ss_accuracy.observation20 import observation_holdout

W='GRETIL_NUMBER_WORDS'
R='RANGANATHA_RECURRENCE'

class Accuracy20(unittest.TestCase):
    def test_knot_derivatives(self):
        for w,ww in [(W,'V4_DECLARED'),(R,'UNVE_R94_DECLARED')]:
            for body in ref.BODIES:
                for t in [F(0),F(1872268*24+1,24),F(1872000)]:
                    z=k.longitude_motion(t,body,w);L=ref.state(t,body,ww)[0];h=F(1,1000000)
                    for side,field in [(-1,'left_arcmin_day'),(1,'right_arcmin_day')]:
                        a=ref.diff(ref.state(t+side*h,body,ww)[0],L)
                        b=ref.diff(ref.state(t+side*2*h,body,ww)[0],L)
                        d=(4*a-b)*60/(side*2*ref.m(h))
                        self.assertLess(abs(ref.m(z[field])-d),mp.mpf('1e-8'))
        z=k.longitude_motion(0,'MOON',W)
        self.assertNotEqual(z['left_arcmin_day'],z['right_arcmin_day'])
        self.assertFalse(z['differentiable'])

    def test_station_artifact(self):
        for w,n in [(W,3),(R,3)]:
            z=ev.station_crossings(1872265,1872272,'MARS',w)
            self.assertEqual(len(z['events']),n)
            self.assertTrue(all(x['day_upper']-x['day_lower']<=F(1,10**9) for x in z['events']))
        z=ev.station_crossings(1872265,1872272,'MARS',W)['events'][1]
        self.assertEqual(z['classification'],'KNOT_SIGN_CHANGE')
        self.assertIn('fourth_sighra',z['changed_segments'])

    def test_phase_and_horizon(self):
        sy=ev.phase_crossings(1872000,1872030,W,kind='SYZYGY',step_days=1)
        self.assertEqual([x['syzygy'] for x in sy['events']],['NEW_MOON','FULL_MOON'])
        for event in sy['events']:
            self.assertLessEqual(event['residual_lower_deg']*event['residual_upper_deg'],0)
        for kind in ['KARANA','YOGA']:
            self.assertGreater(len(ev.phase_crossings(1872000,1872003,W,kind=kind)['events']),0)
        for lat in [-90,-23,0,23,90]:
            x=ev.horizon_day(1872000,lat,W,first_correction='ADD')
            self.assertEqual(x['solar_day_prana']+x['night_prana'],21600)
            if x['status']=='ORDINARY_HORIZON':
                self.assertEqual(x['sunrise_apparent_nadi']+x['sunset_apparent_nadi'],60)
        with self.assertRaises(ValueError):ev.phase_crossings(0,100000,W,kind='TITHI',step_days=1)
        with self.assertRaises(ValueError):ev.phase_crossings(0,1,W,kind='CONJUNCTION')

    def test_contact_validation(self):
        a=ev.anchored_contacts(0,100,280,280,60,790,-3,W,kind='LUNAR')
        self.assertEqual([x['level'] for x in a['contacts']],['EXTERNAL','INTERNAL','INTERNAL','EXTERNAL'])
        coarse=ev.anchored_contacts(0,100,280,280,60,790,-3,W,kind='LUNAR',step_days=1)
        self.assertEqual(len(coarse['contacts']),len(a['contacts']))
        for c,d in zip(a['contacts'],coarse['contacts']):self.assertLess(abs(c['day']-d['day']),F(1,10**9))
        b=ev.anchored_contacts(0,100,100,100,63,720,-3,W,kind='SOLAR',
            reference_deg=80,reference_motion_deg_day=1,signed_drkksepa_jya=70,mean_relative_arcmin_day=720,latitude_rule='DIVIDE_70')
        self.assertGreaterEqual(len(b['contacts']),2)
        for z in a['contacts']+b['contacts']:
            self.assertLessEqual(z['residual_lower_arcmin_squared']*z['residual_upper_arcmin_squared'],0)
        with self.assertRaises(ValueError):ev.anchored_contacts(0,100,101,100,60,790,-3,W,kind='SOLAR')

    def test_native_eclipse_candidates(self):
        z=ev.native_eclipse_candidates(1872000,1872030,W,kind='LUNAR')
        self.assertEqual(len(z['events']),1)
        self.assertLess(abs(z['events'][0]['longitude_alignment_adjustment_deg']),F(1,10**6))
        a=ev.native_eclipse_candidates(1872000,1872030,W,kind='SOLAR')
        self.assertIsNone(a['events'][0]['local_source_contact_diagnostic'])

    def test_holdout_evidence_gate(self):
        # Synthetic fixture for the input contract, NOT an observation or certification.
        x=dict(id='test',evidence_kind='COMPUTED_EPHEMERIS',source='synthetic test',native_axis_mapping='synthetic native day',
            quantity='LONGITUDE_DEG',body='SUN',day=0,value=0,uncertainty=1,site='synthetic',frame='SS_NATIVE_NIRAYANA_DECLARED')
        with self.assertRaises(ValueError):observation_holdout([x],W)
        x['evidence_kind']='MEASURED_OBSERVATION'
        z=observation_holdout([x],W)
        self.assertEqual(z['evidence_status'],'CALLER_DECLARED_MEASUREMENTS_NOT_INDEPENDENTLY_AUTHENTICATED')
        with self.assertRaises(ValueError):observation_holdout([x,x],W)

    def test_additive_dispatch(self):
        x=run_accuracy_request(dict(mode='source_accuracy',profile='SS_SOURCE_RULES_V20',operation='longitude_motion',
            arguments=dict(elapsed_days='1872268.125',body='MARS',witness=W)))
        self.assertEqual(x['status'],'SOURCE_ACCURACY_RESULT')
        self.assertIn('right_arcmin_day',x['result'])
        import json
        json.dumps(x)

if __name__=='__main__':unittest.main()
