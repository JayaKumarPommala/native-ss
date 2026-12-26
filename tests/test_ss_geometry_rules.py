"""SS geometry/obliquity, explicit frame and independent source fixture tests."""
from fractions import Fraction as Q
import copy
import math
import unittest
import numpy as np

from solver_v4 import run_request
from native_model import wrap
from ss_accuracy import exact, geometry_rules as g, ss_only, planet_rules
from ss_accuracy.birth_workflow import Config, Evaluator
from ss_accuracy.sky_geometry import polar_star, catalogue, unit, to_equatorial, coordinates

WITNESSES=('GRETIL_NUMBER_WORDS','RANGANATHA_RECURRENCE')

def request():
    return {'mode':'birth_workflow','search_window':{'start_native_day':-1,'end_native_day':1},
            'location':{'latitude_deg':0,'longitude_deg':75.78,'timezone':'UTC'},
            'obliquity_mode':'SS_TABULAR','coordinate_origin':'GEOCENTRIC',
            'constraints':[{'kind':'obliquity','obliquity_deg':24,'tolerance_deg':.01}],
            'solver':{'strategy':'SECTOR_CLOCK','resolution_seconds':1,'trace_diagnostics':True}}

class GeometryRulesTests(unittest.TestCase):
    def test_obliquity_exact_source_interpolation_both_witnesses(self):
        expected=Q(45,2)+Q(1397-1315,1520-1315)*Q(15,4)
        self.assertEqual(expected,24)
        for w in WITNESSES:
            r=g.obliquity(w)
            self.assertEqual(r['ss_tabular_exact'],str(expected))
            self.assertAlmostEqual(r['ss_continuous_deg'],23.975181903708638,places=12)
            self.assertFalse(r['epoch_dependent'])
            self.assertAlmostEqual(r['tabular_minus_continuous_arcsec'],89.3451466489,places=8)
        self.assertEqual(g.resolve_obliquity({},WITNESSES[0])[0],24)
        self.assertEqual(g.resolve_obliquity({'obliquity_deg':23.44},WITNESSES[0])[0],23.44)
        with self.assertRaises(ValueError):g.resolve_obliquity({'obliquity_mode':'SS_TABULAR','obliquity_deg':23.44},WITNESSES[0])

    def test_ayana_epoch_axes_and_turning_points(self):
        period=Q(exact.CIVIL,600)
        for sign in (-1,1):
            for n,value in [(-1,-27),(0,0),(1,27),(2,0),(3,-27),(4,0)]:
                r=g.frame_trace(period*n/4,sign)
                self.assertEqual(r['ayana_deg'],value*sign)
                self.assertTrue(r['epoch_axes_agree'])
                self.assertEqual(r['cycle_solar_years'],7200)

    def test_kaksa_quotients_and_roles(self):
        out=g.kaksa();rows={r['rotor']:r for r in out['rows']}
        sky=324000*57753336*1000
        self.assertEqual(out['akasha_kaksa_yojana_exact'],str(sky))
        self.assertEqual(Q(rows['MOON']['circumference_yojana_exact']),324000)
        for k in exact.REV:
            self.assertEqual(Q(rows[k]['circumference_yojana_exact']),Q(sky,1000*abs(exact.REV[k])))
        self.assertEqual(Q(rows['ASTERISMS']['circumference_yojana_exact']),259890012)
        self.assertEqual(rows['MERCURY_SIGHROCCA']['role'],'SIGHROCCA_CIRCLE')
        self.assertEqual(rows['MERCURY_MEAN']['role'],'MEAN_GRAHA_CIRCLE')
        self.assertEqual(exact.orbit_length('MERCURY')['rotor'],'MERCURY_SIGHROCCA')
        self.assertEqual(exact.orbit_length('MERCURY')['mean_graha_orbit_yojana'],exact.orbit_length('SUN')['source_orbit_yojana'])
        self.assertEqual([k for k,v in rows.items() if not v['printed_agrees_nearest_integer']],['MERCURY_SIGHROCCA'])
        self.assertAlmostEqual(rows['MERCURY_SIGHROCCA']['derived_minus_printed_yojana'],-1.2020665594,places=8)

    def test_source_viksepa_endpoints_and_burgess_arguments(self):
        # I.68–70: lunar 1/80 circle; ninth of lunar value × 2/3/4.
        moon=Q(21600,80);ninth=moon/9
        self.assertEqual(planet_rules.BETA,{'SUN':0,'MOON':moon,'MERCURY':4*ninth,
            'VENUS':4*ninth,'MARS':3*ninth,'JUPITER':2*ninth,'SATURN':4*ninth})
        for w in WITNESSES:
            key=ss_only.wkey(w)
            for u,expected in [(0,0),(90,270),(180,0),(270,-270)]:
                r=planet_rules.latitude_from_stage('MOON',u,0,key)
                self.assertEqual(r['latitude_arcmin'],expected)
            # Burgess II.56–57: Jupiter printed node 79°40', before fourth
            # correction 91°06', after 94°11'. The same 11°26' argument
            # survives a +3°05' correction to both planet and node.
            r=planet_rules.latitude_from_stage('JUPITER',Q(94)+Q(11,60),Q(79)+Q(40,60),key,
                    sighra_equation_deg=Q(3)+Q(5,60),final_hypotenuse=3438)
            self.assertEqual(r['latitude_argument_deg'],Q(11)+Q(26,60))
            # Mercury: opposite third manda applied to node; printed
            # conjunction 136°57', corrected node 22°43'.
            r=planet_rules.latitude_from_stage('MERCURY',0,Q(20)+Q(41,60),key,
                    sighrocca_deg=Q(136)+Q(57,60),manda_equation_deg=-Q(122,60),final_hypotenuse=3438)
            self.assertEqual(r['latitude_argument_deg'],Q(114)+Q(14,60))

    def test_projection_roundtrips_and_latitude_replay(self):
        for w in WITNESSES:
            for t in (Q(-123456,7),Q(0),Q('1811945.42453')):
                for sign in (-1,1):
                    req=request();req['witness']=w;req['ayana_sign']=sign
                    cfg=Config(req);ev=Evaluator(cfg,[float(t)])
                    for b in g.epoch_rules.BODIES:
                        r=g.projection(Q.from_float(float(t)),b,w,sign,24.)
                        self.assertLess(abs(r['longitude_frame_roundtrip_deg']),1e-10)
                        self.assertAlmostEqual(float(wrap(r['nirayana_deg']-ev.lon(b.title())[0])),0,places=7)
                        self.assertAlmostEqual(r['ecliptic_latitude_deg'],ev.latitude(b.title())[0],places=7)
                        self.assertAlmostEqual(np.linalg.norm(r['ecliptic_unit_xyz']),1.,places=12)
                        self.assertAlmostEqual(np.linalg.norm(r['equatorial_unit_xyz']),1.,places=12)
                        tri=r['sighra_triangle']
                        if tri is not None:
                            self.assertLess(abs(tri['triangle_norm_residual_jya']),1e-9)
                            self.assertLess(abs(tri['tabular_longitude_reconstruction_error_deg']),1e-9)
                            self.assertAlmostEqual(r['latitude_radius_jya'],tri['hypotenuse_jya'])
                        self.assertAlmostEqual(r['ss_additive_declination_deg'],
                            float(planet_rules.declination(Q(str(r['nirayana_deg'])),Q(str(r['ayana_deg'])),Q(str(r['viksepa_arcmin'])),ss_only.wkey(w))['source_true_declination_deg']),places=9)

    def test_obliquity_compatibility_does_not_identify_epoch(self):
        for strategy in ('INTERVAL_SCREEN','SECTOR_CLOCK'):
            req=request();req['solver']['strategy']=strategy
            result=run_request(req)
            self.assertEqual(result['status'],'FEASIBLE_UNIQUE_WINDOW')
            self.assertAlmostEqual(result['results'][0]['candidate_window']['duration_seconds'],172800)
            self.assertFalse(result['model']['obliquity_is_epoch_constraint'])
            # Exact inclusive boundary on a fixed angle is a whole-range
            # compatibility, not millions of unresolved seconds.
            req['constraints'][0].update(obliquity_deg=23.5,tolerance_deg=.5)
            self.assertEqual(run_request(req)['confirmed_window_count'],1)
            req['constraints'][0].update(obliquity_deg=23.44,tolerance_deg=.01)
            result=run_request(req)
            self.assertEqual(result['status'],'NO_MATCH_WITHIN_MODEL')
            self.assertTrue(result['search_complete'])

    def test_declinations_explicit_source_and_spherical_search(self):
        req=request();cfg=Config(req);ev=Evaluator(cfg,[0.12345])
        for basis in ('SS_ADDITIVE','SPHERICAL_GEOCENTRIC'):
            r=g.projection(Q.from_float(.12345),'MOON',cfg.witness,cfg.sign,cfg.eps)
            target=r['ss_additive_declination_deg' if basis=='SS_ADDITIVE' else 'spherical_declination_deg']
            c=cfg.parse_constraint({'kind':'declination','body':'Moon','basis':basis,'declination_deg':target,'tolerance_deg':.01},1)
            self.assertAlmostEqual(ev.value(c)[0],target,places=7)
            rng=np.random.default_rng(231);t=rng.uniform(-3e6,3e6,2000)
            d=Evaluator(cfg,t+0.001).value(c)-Evaluator(cfg,t).value(c)
            self.assertLessEqual(np.max(abs(d)/.001),c.speed)
            check=copy.deepcopy(req);check['constraints'].append({'kind':'declination','body':'Moon','basis':basis,'declination_deg':target,'tolerance_deg':.01})
            result=run_request(check)
            self.assertTrue(result['search_complete'])
            self.assertTrue(any(x['candidate_window']['start_native_day']<=.12345<=x['candidate_window']['end_native_day'] for x in result['results']))

    def test_origin_validation_and_site_invariance(self):
        req=request();cfg=Config(req);t=[1811945.25]
        cfg2=Config({**req,'location':{'latitude_deg':50,'longitude_deg':-120,'timezone':'UTC'}})
        a,b=Evaluator(cfg,t),Evaluator(cfg2,t)
        for body in ('Sun','Moon','Mercury','Venus','Mars','Jupiter','Saturn'):
            self.assertEqual(float(a.lon(body,'tropical')[0]),float(b.lon(body,'tropical')[0]))
        self.assertNotEqual(float(a.theta()[0]),float(b.theta()[0]))
        for bad in ('HELIOCENTRIC','TOPOCENTRIC','EQUATORIAL'):
            with self.assertRaises(ValueError):Config({**req,'coordinate_origin':bad})
        self.assertEqual(cfg.coordinate_system['input_origin_basis'],'EXPLICIT')

    def test_endpoint_and_birth_trace_integration(self):
        r=run_request({'mode':'ss_geometry_trace','native_day':'1811945.42453','witness':WITNESSES[0]})
        self.assertEqual(len(r['grahas']),7)
        self.assertEqual(r['obliquity']['geometry_mode'],'SS_TABULAR')
        req=request();req['geometry']={'source_trace':True,'nearest_count':1}
        cfg=Config(req);true=Evaluator(cfg,[0.]).lon('Sun')[0]
        req['constraints'].append({'kind':'longitude','body':'Sun','longitude_deg':float(true),'tolerance_deg':.01})
        result=run_request(req)
        self.assertIn('source_kaksa',result['observed_geometry'])
        self.assertEqual(len(result['results'][0]['sky_geometry']['source_planet_projections']),7)

    def test_polar_star_not_ecliptic_coordinates(self):
        for row in catalogue():
            u,decl=polar_star(row,0,24)
            if u is None:continue
            ra,dec=coordinates(to_equatorial(u,24));ra0,dec0=coordinates(to_equatorial(unit(float(row['polar_longitude_deg']),0),24))
            self.assertAlmostEqual(float(wrap(ra-ra0)),0,places=9)
            self.assertAlmostEqual(float(dec-dec0),float(row['polar_latitude_deg']),places=9)

if __name__=='__main__':unittest.main()
