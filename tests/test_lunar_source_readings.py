import importlib.util
import unittest
from fractions import Fraction
from pathlib import Path

from ss_accuracy import planet_rules, r94_workflows as r

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('iv_readings_audit',ROOT/'benchmarks/ss-iv-linear-motion-2026.py')
audit=importlib.util.module_from_spec(spec)
spec.loader.exec_module(audit)


class LunarSourceReadingsTest(unittest.TestCase):
    def test_traditional_speed_matches_existing_source_replay(self):
        core=r.Core('UNVE_R94_DECLARED',manda_witness='UNVE_R94_DECLARED')
        for jd in (Fraction('2461103'), Fraction('2461281')):
            for body in ('Sun','Moon'):
                expected=audit.motion.classical_motion(core,jd,body)['traditional_arcmin_per_day']/60
                self.assertAlmostEqual(core.traditional_speed(jd,body), expected, places=11)
                q=planet_rules.planet_trace(jd,r.AXIS,body.upper(),'UNVE_R94_DECLARED',motion_radius='TRIJYA')
                self.assertAlmostEqual(core.traditional_speed(jd,body),float(q['traditional_motion_arcmin_day'])/60,places=11)
        with self.assertRaises(ValueError):r.Core().traditional_speed(Fraction('2461103'),'Moon')

    def test_pipeline_defaults_unchanged_and_selected_readings_match_audit(self):
        for name in ('march','august'):
            t=audit.node.nasa.julian(audit.node.EVENTS[name]['at'])
            kw=dict(kind='lunar',latitude_witness=audit.WITNESS,manda_witness=audit.WITNESS)
            baseline=r.eclipse_pipeline(str(t-2),str(t+2),r.AXIS,**kw)
            explicit=r.eclipse_pipeline(str(t-2),str(t+2),r.AXIS,**kw,
                lunar_motion_mode='DERIVATIVE',lunar_latitude_mode='RECOMPUTED')
            self.assertEqual(baseline,explicit)
            with self.assertLogs('ss.eclipse.lunar',level='DEBUG') as captured:
                chosen=r.eclipse_pipeline(str(t-2),str(t+2),r.AXIS,**kw,
                    lunar_motion_mode='SS_II_47_49',lunar_latitude_mode='SS_IV_FIXED_MOTION')
            self.assertTrue(any('motion=SS_II_47_49' in entry for entry in captured.output))
            source=chosen['source_result']['source_streams']['lunar']['events'][0]
            self.assertEqual(source['source_readings'],{'motion':'SS_II_47_49','latitude':'SS_IV_FIXED_MOTION'})
            ref=audit.run_event(r.Core(audit.WITNESS,manda_witness=audit.WITNESS),name,'native_kali')
            for key in audit.prior.KEYS:
                t0=source['contacts'].get(key)
                actual=audit.node.nasa.iso(t0) if t0 is not None else None
                self.assertEqual(actual,ref['ii47_49_daily_motion_reading']['linear_contacts'][key]['nominal_ut'])
        with self.assertRaises(ValueError):
            r.eclipse_pipeline('2461101','2461105',r.AXIS,kind='lunar',lunar_motion_mode='UNKNOWN')
        with self.assertRaises(ValueError):
            r.eclipse_pipeline('2461101','2461105',r.AXIS,kind='lunar',lunar_motion_mode='SS_II_47_49')
        with self.assertRaises(ValueError):
            r.eclipse_pipeline('2461101','2461105',r.AXIS,kind='solar',lunar_latitude_mode='SS_IV_FIXED_MOTION')


if __name__=='__main__':unittest.main()
