import importlib.util
import json
import tempfile
import unittest
from pathlib import Path
from ss_accuracy import burgess_1860
from ss_accuracy.api import run_accuracy_request

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('burgess_replay',ROOT/'benchmarks/ss-burgess-1860-nasa-2026.py')
audit=importlib.util.module_from_spec(spec);spec.loader.exec_module(audit)


class BurgessReplayTest(unittest.TestCase):
    def test_visually_collated_inner_square_and_one_pass(self):
        evidence=burgess_1860.visual_collation()
        self.assertEqual(evidence['printed_square_arcmin2'],724)
        self.assertAlmostEqual(evidence['correct_square_arcmin2'],779.3402777777778)
        for side in evidence['one_pass_contacts']:
            self.assertLess(abs(side['reconstructed_from_printed_724_ghati']-side['printed_half_ghati']),.003)
            self.assertGreater(side['corrected_square_same_latitude_ghati']-side['reconstructed_from_printed_724_ghati'],.09)

    def test_conflicting_boundary_is_not_silently_corrected(self):
        strict=burgess_1860.replay()
        self.assertEqual(strict['status'],'BLOCKED_CALENDAR_CONFLICT')
        self.assertEqual(strict['stages'],[])
        self.assertEqual(strict['calendar']['printed_kali_day'],1811981)
        self.assertEqual(strict['calendar']['literal_calculated_kali_day'],1811982)
        self.assertEqual(strict['calendar']['source_tithis_elapsed_at_printed_washington_midnight'],13)
        result=run_accuracy_request({'mode':'source_accuracy','profile':'SS_SOURCE_RULES_V3',
            'operation':'burgess_1860_replay','arguments':{}})
        self.assertEqual(result['result']['status'],'BLOCKED_CALENDAR_CONFLICT')
        json.dumps(result,allow_nan=False)
        with self.assertRaises(ValueError):burgess_1860.replay(boundary='INVALID')

    def test_mean_true_and_meridian_boundaries_are_distinct(self):
        trace=burgess_1860.replay()['calendar']['source_tithi_boundary_trace']
        self.assertLess(trace['ujjain_midnight_mean'],14)
        self.assertGreater(trace['washington_midnight_mean'],14)
        self.assertLess(trace['washington_midnight_true'],14)
        washington_offset=float(burgess_1860.MERIDIAN_SIDEREAL_DAYS*burgess_1860.SIDEREAL_TO_CIVIL)
        self.assertLess(trace['mean_14_completion_days_after_ujjain_midnight'],washington_offset)
        self.assertGreater(trace['true_14_completion_days_after_ujjain_midnight'],washington_offset)

    def test_conditional_example_and_documented_source_disagreements(self):
        x=burgess_1860.replay(boundary='PRINTED_DAY')
        self.assertEqual(x['source_classification'],'total')
        self.assertEqual(x['burgess_reported_actual_classification'],'partial')
        bad={(a['stage'],a['quantity']) for a in x['stages'] if a['status']=='DISAGREES'}
        self.assertEqual(bad,{('VIII','internal_first_half_duration'),('VIII','internal_last_half_duration')})
        self.assertGreater(x['contact_arithmetic']['computed_square_arcmin2']-724,50)
        for row in x['stages']:
            if row['stage'] in ('II','III','IV','IV/VII','VI','VII'):
                self.assertEqual(row['status'],'PASS')

    def test_2026_rerun_and_logs(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'trace.jsonl';out=audit.run(path)
            logs=[json.loads(line) for line in path.read_text().splitlines()]
        self.assertEqual(len([x for x in logs if x['event']=='burgess.stage']),len(out['burgess_conditional_printed_day']['stages']))
        self.assertEqual(len(out['nasa_2026_events']),4)
        self.assertEqual(len([x for x in logs if x['event']=='nasa.source_node_latitude']),4)
        august=next(x for x in out['nasa_2026_events'] if x['id']=='2026-08-28-lunar')
        self.assertEqual(august['nasa_type'],'PARTIAL')
        self.assertEqual(len(august['source_lunar_contacts']['inner_totality']),2)
        self.assertIn('source_moon_minus_node_deg',august['source_at_syzygy'])
        solar=[x for x in out['nasa_2026_events'] if x['kind']=='SOLAR']
        self.assertTrue(all('source_necessary_bound_status' in x['source_at_syzygy'] for x in solar))


if __name__=='__main__':unittest.main()
