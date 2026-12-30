import importlib.util
import unittest
from pathlib import Path
from ss_accuracy import planet_rules, r94_workflows

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('manda_motion',ROOT/'benchmarks/ss-nasa-manda-motion-trace-2026.py')
trace=importlib.util.module_from_spec(spec);spec.loader.exec_module(trace)

class MandaMotionTraceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.result=trace.run()

    def test_interval_components_match_source_residual_change(self):
        rows=self.result['phase_intervals']
        self.assertEqual(len(rows),12)
        for row in rows:
            terms=(row['mean_relative_increment_minus_180_deg']+row['lunar_manda_change_deg']+row['negative_solar_manda_change_deg'])*60
            self.assertAlmostEqual(row['residual_change_arcmin'],terms,places=5)

    def test_luminary_tabular_motion_matches_existing_source_module(self):
        t=trace.phase.node.nasa.julian('2026-03-03T11:33:37')
        core=r94_workflows.Core('UNVE_R94_DECLARED',manda_witness='UNVE_R94_DECLARED')
        for body in ('Sun','Moon'):
            observed=trace.classical_motion(core,t,body)['traditional_arcmin_per_day']
            expected=planet_rules.planet_trace(str(t),'R94_NOMINAL_JD',body.upper(),'UNVE_R94_DECLARED',motion_radius='TRIJYA')['traditional_motion_arcmin_day']
            self.assertAlmostEqual(observed,float(expected),places=9)

    def test_alternative_does_not_explain_march_duration_gap(self):
        d=self.result['march_disk_sensitivity']
        base=d['source_derivative_speed_geometry']['fixed_chord_totality_minutes']
        traditional=d['ii47_49_speed_sensitivity_geometry']['fixed_chord_totality_minutes']
        self.assertLess(abs(base-traditional),0.1)
        self.assertGreater(abs(base-(58+19/60)),6)

    def test_no_totality_logs_without_format_error(self):
        core=trace.phase.contact.initial_core()
        with self.assertLogs('ss.audit.manda_motion_2026',level='INFO') as log:
            result=trace.disk_trace(core,'2026-08-28T04:12:49')
        self.assertIsNone(result['source_derivative_speed_geometry']['fixed_chord_totality_minutes'])
        self.assertTrue(any('source=None' in line for line in log.output))

if __name__=='__main__':unittest.main()
