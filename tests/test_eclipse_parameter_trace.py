"""Physical and accounting checks for eclipse parameter diagnostics."""
import os,sys,unittest
from unittest.mock import patch
sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/benchmarks')
import eclipse_parameter_trace as trace
from ss_accuracy import r94_workflows as r94
from ss_recovered import ss_geometry_disks,ss_source_eclipse_rules as iv

class FakeCore:
    latitude_witness='UNVE_R94_DECLARED'
    def reduced(self,t):return {'Moon':180.,'Sun':0.,'Rahu':0.,'Moon.apsis':0.}
    def corrected(self,t,body):return {'longitude_deg':180. if body=='Moon' else 0.,'manda_deg':0.}
class FakeSwiss:
    def calc(self,t,body):return 90. if body==10 else 0.

class ParameterTraceTests(unittest.TestCase):
    def test_source_latitude_has_expected_node_and_quadrant_signs(self):
        core=r94.Core('UNVE_R94_DECLARED',manda_witness='UNVE_R94_DECLARED')
        for angle,expected in [(0,0),(90,270),(180,0),(270,-270),(360,0)]:
            self.assertAlmostEqual(iv.lunar_latitude_for_core(core,angle,0),expected,places=8)
    def test_manda_is_zero_at_apsides_and_changes_sign_across_orbit(self):
        core=r94.Core('UNVE_R94_DECLARED',manda_witness='UNVE_R94_DECLARED')
        self.assertAlmostEqual(core.manda_correction(0,0,'Moon'),0)
        self.assertAlmostEqual(core.manda_correction(180,0,'Moon'),0)
        self.assertLess(core.manda_correction(90,0,'Moon'),0)
        self.assertGreater(core.manda_correction(270,0,'Moon'),0)
    def test_source_disk_calculations_agree_with_independent_iv_rules(self):
        for vs,vm in [(1,1),(.97,1.12),(1.03,.91)]:
            a=ss_geometry_disks.disks(vs,vm)
            sun=iv.corrected_diameter(iv.SUN_D,vs,1)
            moon=iv.corrected_diameter(iv.MOON_D,vm,1)
            self.assertAlmostEqual(a['moon_deg']*60,iv.lunar_angular_diameter(moon))
            self.assertAlmostEqual(a['sun_deg']*60,iv.solar_on_lunar_orbit(sun)['diameter_arcmin'])
            self.assertAlmostEqual(a['umbra_deg']*60,iv.shadow_diameter(sun,vm,1)['diameter_arcmin'])
    def test_latitude_substitution_has_correct_sign_and_units(self):
        row={'swiss_opposition_jd':'2460000.5','year':'2025','month':'3','day':'14','ss_latitude_at_reference_opposition_arcmin':'0'}
        with patch.object(trace,'swiss_position',return_value=(180.,.5)):
            result=trace.calc(FakeSwiss(),FakeCore(),row,'lunar')
        self.assertAlmostEqual(result['lat_residual_arcmin'],-30)
        self.assertAlmostEqual(result['node_first_term_arcmin'],-270)
        self.assertAlmostEqual(result['longitude_second_term_arcmin'],0)
        self.assertAlmostEqual(result['remainder_arcmin'],240)
        self.assertAlmostEqual(result['ss_phase_residual_deg'],0)
    def test_mismatched_archived_source_latitude_is_rejected(self):
        row={'swiss_opposition_jd':'2460000.5','year':'2025','month':'3','day':'14','ss_latitude_at_reference_opposition_arcmin':'1'}
        with patch.object(trace,'swiss_position',return_value=(180.,.5)):
            with self.assertRaisesRegex(ValueError,'source state mismatch'):trace.calc(FakeSwiss(),FakeCore(),row,'lunar')
if __name__=='__main__':unittest.main()
