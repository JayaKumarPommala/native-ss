import importlib.util
import math
import unittest
from pathlib import Path

PATH=Path(__file__).resolve().parents[1]/'benchmarks/ss-nasa-node-branch-2026.py'
spec=importlib.util.spec_from_file_location('nasa_node_branch',PATH)
module=importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)

class NasaBranchTests(unittest.TestCase):
    def test_antipodal_source_plane(self):
        a=module.source_plane(3.1,12.3)
        b=module.source_plane(15.1,-12.3)
        self.assertAlmostEqual((b[0]-a[0])%360,180,places=10)
        self.assertAlmostEqual(a[1]+b[1],0,places=10)

    def test_catalogue_branch_and_relative_latitude(self):
        march=module.reference_state(module.EVENTS['march'])
        august=module.reference_state(module.EVENTS['august'])
        self.assertEqual(march['node_branch'],'DESCENDING')
        self.assertEqual(august['node_branch'],'ASCENDING')
        self.assertLess(march['relative_latitude_arcmin'],0)
        self.assertGreater(august['relative_latitude_arcmin'],0)
        self.assertTrue(math.isfinite(march['elongation_deg']))

    def test_march_initialized_august_holdout(self):
        result=module.run()
        self.assertEqual(result['status'],'REFERENCE_INITIALIZED_NOT_INDEPENDENT_CERTIFICATION')
        august=result['source_results']['august']['contacts']
        self.assertEqual(len(august['outer_umbral']),2)
        self.assertEqual(august['inner_totality'],[])
        self.assertLess(august['outer_umbral'][0],'2026-08-28T02:33:48Z')
        self.assertLess(august['outer_umbral'][1],'2026-08-28T05:51:55Z')

if __name__=='__main__': unittest.main()
