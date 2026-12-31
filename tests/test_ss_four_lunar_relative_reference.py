import importlib.util
import json
import tempfile
import unittest
from pathlib import Path
from ss_accuracy import exact

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('relative_reference',ROOT/'benchmarks/ss-four-lunar-relative-reference.py')
audit=importlib.util.module_from_spec(spec);spec.loader.exec_module(audit)

class FourLunarReferenceTest(unittest.TestCase):
    def test_axis_transcription_and_inverse_branches(self):
        with tempfile.TemporaryDirectory() as d:
            log=Path(d)/'events.jsonl';result=audit.run(log)
            events=[json.loads(line) for line in log.read_text().splitlines()]
        self.assertEqual(result['status'],'NODE_AND_LONGITUDE_NOT_SEPARATELY_IDENTIFIED')
        self.assertEqual(len(result['events']),4)
        self.assertEqual(len([x for x in events if x['event']=='lunar.relative_reference']),4)
        for row in result['events']:
            self.assertLess(abs(row['axis_recomputed_minus_printed_arcmin']),.03)
            for branch in row['reference_proxy_inverse_jya_branches_deg']:
                recovered=float(exact.sine_sample(str(branch),audit.W)['jya'])*270/exact.RADIUS
                self.assertAlmostEqual(recovered,row['reference_shadow_latitude_proxy_arcmin'],places=8)
            i=row['nearest_source_branch_index_zero_based']
            self.assertEqual(row['nearest_conditional_argument_residual_deg'],row['inverse_branch_residuals_from_source_deg'][i])
        september=next(x for x in result['events'] if x['id']=='2025-09-07')
        self.assertLess(abs(september['source_minus_reference_phase_arcmin']),2)
        self.assertGreater(abs(september['source_minus_reference_latitude_proxy_arcmin']),18)

    def test_relative_angles_cannot_identify_common_zero(self):
        sun,moon,node=130.,310.,309.
        before=(audit.wrap(moon-sun-180),audit.wrap(moon-node))
        after=(audit.wrap((moon+50)-(sun+50)-180),audit.wrap((moon+50)-(node+50)))
        self.assertEqual(before,after)

if __name__=='__main__':unittest.main()
