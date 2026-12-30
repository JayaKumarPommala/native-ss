import unittest
import importlib.util
import json
import tempfile
from fractions import Fraction
from pathlib import Path
from ss_recovered import ss_source_eclipse_rules as iv, lunar_window
from ss_accuracy import r94_workflows as r
from ss_accuracy.api import run_accuracy_request


class LunarWindowTest(unittest.TestCase):
    def test_overlap_can_begin_after_nonoverlap_at_opposition(self):
        # A source-geometry counterexample, not a historical observation.
        lat=iv.linear_motion_latitude(168.22,0,13,.053)
        self.assertEqual(iv.magnitude(32,78,lat(0))['classification'],'none')
        seed=iv.refine_durations(32,78,720,lat)
        self.assertEqual(seed['external_first']['status'],'NO_SEED')
        out=lunar_window.search(32,78,720,lat,half_window_ghatika=5)
        self.assertLess(out['minimum']['separation_arcmin'],out['outer_threshold_arcmin'])
        self.assertEqual(len(out['outer_contact_offsets_ghatika']),2)
        self.assertTrue(all(t>0 for t in out['outer_contact_offsets_ghatika']))

    def test_sampled_tangent_and_containment_direction(self):
        out=lunar_window.search(32,78,720,lambda h:55,half_window_ghatika=5)
        self.assertEqual(out['outer_contact_offsets_ghatika'],[0.0])
        self.assertEqual(lunar_window.search(78,32,720,lambda h:0,half_window_ghatika=5)['inner_totality_offsets_ghatika'],[])
        with self.assertRaises(ValueError):lunar_window.search(32,78,720,lambda h:None)

    def test_native_epoch_root_and_window(self):
        for center in (Fraction('2461103'),Fraction('2461281')):
            session=r.Session(str(center-2),str(center+2),'UNVE_R94_DECLARED',manda_witness='UNVE_R94_DECLARED')
            root=session.events('FULL_MOON')['events'][0]['jd']
            out=r.lunar_window_audit(str(root),r.AXIS,latitude_witness='UNVE_R94_DECLARED',
                                     manda_witness='UNVE_R94_DECLARED',motion_mode='SS_II_47_49')
            self.assertLess(abs(out['source_phase_residual_deg']),1e-7)
            self.assertEqual(len(out['window']['outer_contact_offsets_ghatika']),2)
            self.assertEqual(len(out['window']['inner_totality_offsets_ghatika']),2)
            api=run_accuracy_request({'mode':'source_accuracy','profile':'SS_SOURCE_RULES_V3',
                'operation':'lunar_window_audit','arguments':{'mid':str(root),'axis':r.AXIS,
                  'latitude_witness':'UNVE_R94_DECLARED','manda_witness':'UNVE_R94_DECLARED',
                  'motion_mode':'SS_II_47_49'}})
            self.assertEqual(len(api['result']['window']['outer_contact_offsets_ghatika']),2)
            json.dumps(api,allow_nan=False)
        with self.assertRaises(ValueError):r.lunar_window_audit('2461103',r.AXIS)

    def test_kali_trace_and_structured_logging(self):
        path=Path(__file__).resolve().parents[1]/'benchmarks/ss-kali-root-window-2026.py'
        spec=importlib.util.spec_from_file_location('kali_root_window',path)
        module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
        with tempfile.TemporaryDirectory() as tmp:
            logfile=Path(tmp)/'trace.jsonl'
            data=module.run(logfile)
            logs=[json.loads(line) for line in logfile.read_text().splitlines()]
        self.assertEqual(data['kali_epoch']['phase_components']['Moon']['kali_phase_deg'],0)
        self.assertEqual(data['kali_epoch']['phase_components']['Sun']['kali_phase_deg'],0)
        self.assertEqual(data['kali_epoch']['phase_components']['Rahu']['kali_phase_deg'],180)
        self.assertNotEqual(data['kali_epoch']['relative_true_deg'],0)
        self.assertEqual(sum(x['event']=='eclipse.iv_window' for x in logs),2)
        self.assertEqual(sum(x['event']=='audit.kali_phase_shadow' for x in logs),2)
        for event in data['events']:
            self.assertLess(abs(event['independent_root_minus_session_seconds']),.01)
            self.assertEqual(len(event['source_contact_labels_nominal_ut']['inner_totality']),2)
        self.assertEqual(data['synthetic_no_overlap_at_opposition']['legacy_fixed_point_first_status'],'NO_SEED')


if __name__=='__main__':unittest.main()
