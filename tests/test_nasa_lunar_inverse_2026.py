import copy
import importlib.util
import unittest
from pathlib import Path
from ss_accuracy import exact, r94_workflows as r

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('ss_nasa_inverse',ROOT/'benchmarks/ss-nasa-lunar-inversion-2026.py')
audit=importlib.util.module_from_spec(spec);spec.loader.exec_module(audit)

class NasaLunarInverseTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.inputs=audit.FIXTURES['events']
        cls.base=audit.run(cls.inputs,None)
        cls.tabular=audit.run(cls.inputs,'UNVE_R94_DECLARED')

    def test_reference_input_recovers_shadow_offsets_without_changing_constants(self):
        self.assertAlmostEqual(self.base['march_u1_u4_inversion']['derived_absolute_latitude_arcmin'],22.54,places=2)
        self.assertAlmostEqual(self.base['august_u1_u4_posthoc_diagnostic']['derived_absolute_latitude_arcmin'],26.34,places=2)
        self.assertEqual(self.base['march_u1_u4_inversion']['constant_speed_approx_stage'],'TOTAL')
        self.assertEqual(self.base['august_u1_u4_posthoc_diagnostic']['constant_speed_approx_stage'],'PARTIAL')
        self.assertEqual(exact.REV['MOON_NODE'],-232238)
        self.assertEqual(exact.CIVIL,1577917828)
        self.assertEqual(float(r.Core().reduced(r.EPOCH)['Rahu']),180)

    def test_all_nodal_branches_preserved_and_sampled_totality_checked(self):
        for result in (self.base,self.tabular):
            cases=result['all_branch_solutions']
            self.assertEqual({(x['hemisphere'],x['latitude_direction']) for x in cases},
                {('NORTH','ASCENDING'),('NORTH','DESCENDING'),('SOUTH','ASCENDING'),('SOUTH','DESCENDING')})
            clear=[x['august_reference_holdout']['totality_clearance']['clearance_arcmin'] for x in cases]
            self.assertEqual(sum(x>0 for x in clear),2)
            self.assertEqual(sum(x<0 for x in clear),2)
            self.assertTrue(all(x['august_reference_holdout']['totality_clearance']['status']=='SAMPLED_LOCAL_MINIMUM' for x in cases))

    def test_august_contact_values_do_not_set_march_initialization(self):
        altered=copy.deepcopy(self.inputs)
        aug=next(x for x in altered if x['id']=='2026-08-28-lunar')
        aug['nasa_umbral_contacts_ut']['U1']='2026-08-28T02:39:00'
        aug['nasa_umbral_contacts_ut']['U4']='2026-08-28T05:57:00'
        again=audit.run(altered,None)
        for before,after in zip(self.base['all_branch_solutions'],again['all_branch_solutions']):
            self.assertEqual(before['initialization_state_offsets_deg'],after['initialization_state_offsets_deg'])
            self.assertEqual(before['august_reference_holdout']['contacts'],after['august_reference_holdout']['contacts'])

if __name__=='__main__':unittest.main()
