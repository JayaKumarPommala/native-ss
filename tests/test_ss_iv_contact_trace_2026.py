import importlib.util
import json
import tempfile
import unittest
from datetime import datetime
from pathlib import Path

from ss_accuracy import diagnostics as diag, r94_workflows as r
from ss_recovered import ss_source_eclipse_rules as iv

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('iv_trace',ROOT/'benchmarks/ss-iv-contact-trace-2026.py')
trace=importlib.util.module_from_spec(spec);spec.loader.exec_module(trace)
W='UNVE_R94_DECLARED'

class SourceLatitudeWitnessTests(unittest.TestCase):
    def test_explicit_tabular_linear_latitude_and_legacy_default(self):
        spec={'model':'LINEAR_DAILY_MOTION','moon_deg':13.5,'node_deg':0,
              'moon_daily_deg':13,'node_daily_deg':-.05}
        continuous=r.latitude_callback(spec)(0)
        jya=r.latitude_callback({**spec,'latitude_witness':W})(0)
        self.assertAlmostEqual(continuous,iv.lunar_latitude_arcmin(13.5,0))
        self.assertAlmostEqual(jya,iv.lunar_latitude_arcmin(13.5,0,witness=W))
        self.assertNotAlmostEqual(continuous,jya,places=5)
        with self.assertRaises(ValueError):r.latitude_callback({**spec,'latitude_witness':'UNKNOWN'})

    def test_corrected_luminary_explicit_latitude_witness(self):
        spec={'model':'R94_CORRECTED_LUMINARIES','axis':r.AXIS,'mid':'2461103','manda_witness':W}
        core=r.Core(W,manda_witness=W);t=r.rational(spec['mid'])
        lon=core.corrected(t,'Moon')['longitude_deg'];node=core.corrected(t,'Rahu')['longitude_deg']
        self.assertAlmostEqual(r.latitude_callback({**spec,'latitude_witness':W})(0),iv.lunar_latitude_for_core(core,lon,node))
        self.assertAlmostEqual(r.latitude_callback(spec)(0),iv.lunar_latitude_arcmin(lon,node))
        with self.assertRaises(ValueError):r.latitude_callback({**spec,'latitude_witness':'UNKNOWN'})

    def test_duration_logs_selected_witness_and_iteration_status(self):
        provider={'model':'LINEAR_DAILY_MOTION','moon_deg':13.5,'node_deg':0,
                  'moon_daily_deg':13,'node_daily_deg':-.05,'latitude_witness':W}
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/'audit.jsonl'
            with diag.json_log(path,detail=True):
                with diag.trace('test'):
                    result=r.duration_rule('SS-E11',provider,eclipsed_arcmin=30,occulter_arcmin=90,relative_arcmin_per_day=720)
            records=[json.loads(x) for x in path.read_text().splitlines()]
        self.assertIn(result['status'],('COMPUTED','PARTIAL'))
        config=next(x for x in records if x['event']=='eclipse.latitude_provider')
        self.assertEqual(config['latitude_witness'],W)
        done=next(x for x in records if x['event']=='eclipse.duration.result')
        self.assertIn('external_first',done['branches'])

    def test_source_iteration_and_sampled_search_agree_on_2026_fixture(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/'trace.jsonl';result=trace.run(path)
            records=[json.loads(x) for x in path.read_text().splitlines()]
        self.assertEqual(sum(x['event']=='eclipse.iv_iteration' for x in records),8)
        self.assertEqual(len(result['scenarios']),2)
        for scenario in result['scenarios']:
            for event in scenario['events']:
                for key,branch in event['jya_iv']['branches'].items():
                    dynamic=event['dynamic_sampled_contacts'][key]
                    if branch['nominal_ut'] is None:
                        self.assertIsNone(dynamic)
                    else:
                        self.assertIsNotNone(dynamic)
                        a=datetime.fromisoformat(branch['nominal_ut'].removesuffix('Z'))
                        b=datetime.fromisoformat(dynamic.removesuffix('Z'))
                        self.assertLessEqual(abs((a-b).total_seconds()),2)
        native=result['scenarios'][0]['events'][1]
        self.assertEqual(native['jya_iv']['branches']['internal_first']['status'],'COMPUTED')
        self.assertIsNone(native['nasa_predicted_contacts']['internal_first'])
        reference=result['scenarios'][1]['events'][1]
        self.assertEqual(reference['jya_iv']['branches']['internal_first']['status'],'NO_SEED')
        self.assertIsNone(reference['dynamic_sampled_contacts']['internal_first'])

if __name__=='__main__':unittest.main()
