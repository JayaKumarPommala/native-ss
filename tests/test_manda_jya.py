import unittest
from fractions import Fraction
from ss_accuracy import api, exact, eclipse_intersections as ei, observational_intersections as obs, r94_workflows as r
from ss_recovered import ss_source_eclipse_rules as iv


class MandaJyaTest(unittest.TestCase):
    def test_quadrants_and_source_table_extremum(self):
        for table in exact.TABLES:
            core = r.Core(manda_witness=table)
            for body, circumference in [('Sun', Fraction(41, 3)), ('Moon', Fraction(95, 3))]:
                expected = -float(exact.inverse_sine_jya(exact.RADIUS*circumference/360, table)['principal_arc_degrees'])
                self.assertEqual(core.manda_correction(0, 0, body), 0)
                self.assertAlmostEqual(core.manda_correction(90, 0, body), expected, places=12)
                self.assertAlmostEqual(core.manda_correction(270, 0, body), -expected, places=12)
                self.assertAlmostEqual(core.manda_correction(450, 0, body), expected, places=12)
        with self.assertRaises(ValueError):
            r.Core(manda_witness='INVALID')

    def test_baseline_unchanged_and_tabular_roots_are_consistent(self):
        axis=r.AXIS
        baseline=r.syzygies('2461101','2461105',axis,'FULL_MOON')['events'][0]['jd']
        implicit=r.Session('2461101','2461105').events('FULL_MOON')['events'][0]['jd']
        self.assertEqual(baseline,implicit)
        self.assertAlmostEqual(float(baseline),2461102.970869,places=4)
        for table in exact.TABLES:
            session=r.Session('2461101','2461105',manda_witness=table)
            root=session.events('FULL_MOON')['events'][0]['jd']
            sun=session.core.corrected(root,'Sun')['longitude_deg']
            moon=session.core.corrected(root,'Moon')['longitude_deg']
            self.assertLess(abs((moon-sun)%360-180),1e-6)
            self.assertGreater(abs(float(root-baseline))*86400,1)
            self.assertLess(abs(float(root-baseline))*86400,100)

    def test_initialized_state_uses_same_manda_forward_and_inverse(self):
        t=Fraction('2461045.5')
        for table in exact.TABLES:
            core=obs._AnchoredCore('UNVE_R94_DECLARED',1.2,-2.3,manda_witness=table)
            sun=core.corrected(t,'Sun')['longitude_deg'];moon=core.corrected(t,'Moon')['longitude_deg'];node=core.corrected(t,'Rahu')['longitude_deg']
            anchor=dict(jd_nominal_ut=str(t),moon_minus_sun_deg=obs._wrap(moon-sun),
                        moon_latitude_arcmin=iv.lunar_latitude_for_core(core,moon,node),
                        latitude_direction='ASCENDING' if abs(obs._wrap(moon-node))<90 else 'DESCENDING',
                        source='synthetic control',input_kind='SYNTHETIC')
            init=obs._initialize(anchor,'RANGANATHA_RECURRENCE',table)
            self.assertAlmostEqual(init['moon_mean_phase_offset_deg'],1.2,places=8)
            self.assertAlmostEqual(init['lunar_node_phase_offset_deg'],-2.3,places=8)
            result=obs.lunar_shadow_series([str(t)],r.AXIS,anchor=anchor,manda_witness=table)
            self.assertEqual(result['manda_witness'],table)

    def test_public_intersection_profile_propagates_choice(self):
        args=dict(start='2461101',end='2461105',axis=r.AXIS,kind='LUNAR',manda_witness='UNVE_R94_DECLARED')
        result=api.run_accuracy_request(dict(mode='source_accuracy',profile=ei.PROFILE,operation='eclipse_intersections',arguments=args))['result']
        self.assertEqual(result['manda_witness'],'UNVE_R94_DECLARED')
        self.assertEqual(len(result['events']),1)
        self.assertLess(abs(result['events'][0]['phase_residual_deg']),1e-6)

    def test_eclipse_pipeline_uses_tabular_manda_root(self):
        table='UNVE_R94_DECLARED'
        result=r.eclipse_pipeline('2461101','2461105',r.AXIS,kind='lunar',manda_witness=table)
        self.assertEqual(result['manda_witness'],table)
        root=result['source_result']['events'][0]['source_event']['syzygy']
        core=r.Core(manda_witness=table)
        sun=core.corrected(root,'Sun')['longitude_deg']
        moon=core.corrected(root,'Moon')['longitude_deg']
        self.assertLess(abs((moon-sun)%360-180),1e-6)

class FractionalRevolutionIdentityTest(unittest.TestCase):
    def test_short_yuga_fractions_are_already_in_full_counts(self):
        period=Fraction(exact.CIVIL,24)
        node=Fraction(exact.REV['MOON_NODE'],24)
        self.assertEqual(period % 1,Fraction(1,6))
        self.assertEqual((node*360)%360,150)
        self.assertEqual((node*360/period),exact.mean_motion('MOON_NODE')['daily_motion_degrees'])
        self.assertEqual(Fraction(exact.REV['SUN'],24),180000)
        self.assertEqual(Fraction(exact.REV['MOON'],24),2406389)
        for days in (Fraction(1),Fraction(1234567,3),Fraction(exact.CIVIL,24)):
            via_short=(days*node*360/period)%360
            via_full=(days*exact.mean_motion('MOON_NODE')['daily_motion_degrees'])%360
            self.assertEqual(via_short,via_full)
        # The rounded-down short denominator speeds the Moon up. The full
        # source count already includes the one-sixth day and its correction.
        days=Fraction(1000*exact.CIVIL,exact.MY)
        moon=Fraction(exact.REV['MOON'],24)
        excess=(days*moon*360/(period//1)-days*moon*360/period)*3600
        self.assertAlmostEqual(float(excess),43.921173933,places=6)

if __name__=='__main__': unittest.main()
