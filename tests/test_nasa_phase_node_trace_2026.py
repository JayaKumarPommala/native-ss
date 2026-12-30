import importlib.util
import json
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('phase_node',ROOT/'benchmarks/ss-nasa-phase-node-trace-2026.py')
trace=importlib.util.module_from_spec(spec);spec.loader.exec_module(trace)

class NasaPhaseNodeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.fixture=json.loads(trace.FIXTURE.read_text(encoding='utf8'))
        cls.results=trace.run(cls.fixture)

    def test_nasa_fixture_events_and_rounding(self):
        self.assertEqual(len(self.results['phase_rows']),13)
        self.assertEqual(len(self.results['node_rows']),14)
        self.assertTrue(all(event[0].endswith(':00') for event in self.fixture['phase_events']+self.fixture['node_events']))
        self.assertEqual(self.results['node_rows'][0]['direction'],'DESCENDING')
        self.assertEqual(self.results['node_rows'][-1]['direction'],'ASCENDING')

    def test_node_initialization_does_not_change_phase_root(self):
        core=trace.contact.initial_core()
        changed=trace.node.obs._AnchoredCore('UNVE_R94_DECLARED',core.moon_offset,core.node_offset+1,manda_witness='UNVE_R94_DECLARED')
        when='2026-08-28T04:18:00'
        a=trace.phase_row(core,when,'FULL_MOON')
        b=trace.phase_row(changed,when,'FULL_MOON')
        self.assertEqual(a['source_nominal_ut'],b['source_nominal_ut'])
        self.assertNotAlmostEqual(a['at_nasa_time']['moon_latitude_arcmin'],b['at_nasa_time']['moon_latitude_arcmin'],places=3)

    def test_common_longitude_rotation_cancels(self):
        a=trace.rotate_reference(10.2,-13.5,23.9)
        b=trace.rotate_reference(22.2,13.5,23.9)
        self.assertAlmostEqual((b[0]-a[0])%360,180,places=9)
        self.assertAlmostEqual(a[1]+b[1],0,places=9)

    def test_selected_source_phase_pattern(self):
        rows=self.results['phase_rows']
        self.assertGreater(next(x for x in rows if x['nasa_utc_minute'].startswith('2026-06-15'))['source_minus_nasa_minutes'],60)
        self.assertLess(next(x for x in rows if x['nasa_utc_minute'].startswith('2026-05-31'))['source_minus_nasa_minutes'],-60)
        self.assertTrue(all(abs(x['source_minus_nasa_hours'])<48 for x in self.results['node_rows']))

    def test_ii46_control_and_reference_rotation(self):
        rows=self.results['phase_rows']
        march=rows[0]['conditional_ii46_root_shift_minutes']
        august=rows[-1]['conditional_ii46_root_shift_minutes']
        self.assertLess(march,0)
        self.assertGreater(august,0)
        changes=[x['change_march_to_august_arcmin'] for x in self.results['reference_frame_sensitivity']]
        self.assertLess(max(changes)-min(changes),0.2)

if __name__=='__main__':unittest.main()
