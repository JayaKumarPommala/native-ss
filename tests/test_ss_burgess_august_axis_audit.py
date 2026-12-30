import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('axis_audit',ROOT/'benchmarks/ss-burgess-august-axis-audit.py')
audit=importlib.util.module_from_spec(spec);spec.loader.exec_module(audit)

class BurgessAugustAxisAuditTest(unittest.TestCase):
    def test_printed_anchor_and_unresolved_literal_input(self):
        with tempfile.TemporaryDirectory() as d:
            log=Path(d)/'trace.jsonl';out=audit.run(log)
            events=[json.loads(line)['event'] for line in log.read_text().splitlines()]
        cal=out['calendar_anchor']
        self.assertEqual(cal['calculated_jan1_ahargana'],cal['printed_jan1_ahargana'])
        self.assertEqual(cal['jan1_plus_calendar_days'],cal['printed_feb6_ahargana'])
        self.assertEqual(cal['calculated_feb_day_14']-cal['printed_feb6_ahargana'],1)
        self.assertIn('burgess.january_anchor',events)
        self.assertIn('nasa.august.extrema_comparison',events)
        x=out['august_extrema_comparison']
        self.assertLess(x['source_margin_arcmin'],0)
        self.assertGreater(x['nasa_margin_rounded_input_range_arcmin'][0],0)
        self.assertLess(abs(x['identity_residual_arcmin']),1e-10)
        self.assertGreater(x['extrema_axis_difference_arcmin'],20)
        self.assertLess(x['extrema_threshold_difference_arcmin'],2)
        self.assertEqual(out['status'],'CALENDAR_REASON_AND_2026_TOTALITY_UNRESOLVED')

if __name__=='__main__':unittest.main()
