"""Regression gates for the matched-anomaly lunar loop."""
import hashlib
import io
import json
import math
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

BENCH = Path(__file__).resolve().parents[1]/'benchmarks'
HERE = BENCH/'ss-lunar-loop'
paths = [str(BENCH/f) for f in ('ss-lunar-loop','ss-mandocca','ss-instant-speed','ss-lunar-velocity')]
with patch.dict(sys.modules):
    sys.path[:0] = paths
    try:
        import check as loop
        import diagnostics
        import run as runner
    finally:
        del sys.path[:len(paths)]


class LunarLoop(unittest.TestCase):
    def test_solar_path_uses_dated_sun_and_separate_time_correction(self):
        with self.assertLogs('ss.mandocca',level='INFO') as log:
            result = loop.trace_window(2011,bins=4,cycles=8,trace=True)
        events = [json.loads(entry.getMessage()) for entry in log.records]
        self.assertEqual([row['event'] for row in events],['SOLAR_PAIR','SOLAR_PATH'])
        self.assertEqual(events[0]['points'],result['example'])
        self.assertEqual(result['comparisons'],28)
        for field in ('mean_elongation_deg','elongation_deg','clock_arcmin','relative_bhukti_arcmin_day'):
            self.assertEqual(result['changed'][field],28)
        for field in ('manda_anomaly_deg','manda_equation_deg','longitude_correction_deg','moon_rate_arcmin_day'):
            self.assertEqual(result['changed'][field],0)
        for point in next(loop.groups(2011))[:2]:
            row = loop.solar_path(point)
            sun = loop.ss.planet_state(point[0]-loop.ph.AXIS,'SUN',loop.mk.TABLE,motion_radius='TRIJYA')
            self.assertEqual(row['solar_equation_arcmin'],sun['stages']['single_manda']['bhujaphala_jya'])
            self.assertEqual(row['longitude_correction_deg'],row['manda_equation_deg'])
            self.assertEqual(row['clock_arcmin']>0,row['solar_equation_arcmin']>0)

    def test_inactive_clock_rejected(self):
        with patch.object(loop.ss.sr,'bhujantara',return_value={'signed_correction_arcmin':0}):
            with self.assertLogs('ss.mandocca',level='ERROR'):
                with self.assertRaisesRegex(ValueError,'SOLAR_CONTROL_INACTIVE'):
                    loop.trace_window(2011,bins=4,cycles=8)

    def test_solar_path_detects_different_epoch_or_output(self):
        point = next(loop.groups(1500))[0]
        with self.assertLogs('ss.mandocca',level='ERROR'):
            with self.assertRaisesRegex(ValueError,'SOLAR_PHASE_MISMATCH'):
                loop.solar_path((*point[:3],point[3]+1))
            with patch.object(loop.mk,'state',return_value={'longitude_deg':-1}):
                with self.assertRaisesRegex(ValueError,'ORBIT_REPLAY_MISMATCH'):
                    loop.solar_path(point)

    def test_repeated_turns_and_neighbors(self):
        for table in loop.mk.exact.TABLES.values():
            for i in range(96):
                for delta in (0.,-1e-8,1e-8):
                    degrees = 3.75*i+delta
                    m = math.radians(degrees)
                    rate = loop.speed.local(m,table)[1]
                    velocity = loop.velocity.curve(m,table)[1]
                    for turns in (-1000,-100,-10,-3,3,10,100,1000):
                        t = math.radians(degrees+360*turns)
                        self.assertLess(abs(loop.speed.local(t,table)[1]-rate),1e-13)
                        self.assertLess(abs(loop.velocity.curve(t,table)[1]-velocity),1e-12)

    def test_inverse_jya_equality_uses_lower_interval(self):
        v = loop.velocity
        for table in loop.mk.exact.TABLES.values():
            joins = [m for m in v.segments(table) if abs(m/v.STEP-round(m/v.STEP))>1e-6]
            self.assertEqual(len(joins),4)
            for m in joins:
                # Select the neighbor with smaller absolute arc in each quadrant.
                lo,hi = sorted((v.curve(m+h,table) for h in (-1e-9,1e-9)),
                               key=lambda pair:abs(pair[0].imag))
                self.assertGreater(abs(lo[1].imag-hi[1].imag),1e-4)
                for turns in (-1000,-10,-1,0,1,10,1000):
                    z,dz = v.curve(m+turns*math.tau,table)
                    self.assertAlmostEqual(abs(z.imag),v.STEP,places=11)
                    self.assertAlmostEqual(dz.imag,lo[1].imag,places=10)

    def test_logger_preserves_original_error(self):
        with self.assertLogs('ss.mandocca',level='ERROR') as captured:
            with self.assertRaisesRegex(ValueError,'WRONG_CELL'):
                diagnostics.require(False,'WRONG_CELL',error=[math.nan,{'rate':-math.inf}])
        msg = json.loads(captured.records[0].getMessage(),parse_constant=self.fail)
        self.assertEqual(msg['event'],'WRONG_CELL')
        self.assertEqual(msg['error'],['nan',{'rate':'-inf'}])

    def test_bad_samples_cannot_pass_screen(self):
        for row,code in [((0j,)*4,'CHANNEL_COUNT'),((complex(math.inf,0),)*5,'NONFINITE_SAMPLE'),
                         ((complex(0,math.nan),)*5,'NONFINITE_SAMPLE')]:
            with self.assertLogs('ss.mandocca',level='ERROR') as captured:
                with self.assertRaisesRegex(ValueError,code):
                    loop.screen(loop.mk.TABLE,'REPOSITORY',lambda *args:row)
            msg = json.loads(captured.records[-1].getMessage())
            self.assertEqual(msg['event'],'SAMPLE_FAILED')
            self.assertEqual(msg['detail'],code)
            self.assertEqual(msg['profile'],'REPOSITORY')
            self.assertEqual(msg['witness'],loop.mk.TABLE)
            self.assertTrue({'jd_ut','mean_deg','m_deg','evection_deg'}<=msg.keys())

    def test_matched_error_propagates_with_context(self):
        def fail(point):
            raise ArithmeticError('reader failed')
        group = next(loop.groups(1500,bins=4,cycles=8))
        with self.assertLogs('ss.mandocca',level='ERROR') as captured:
            with self.assertRaisesRegex(ArithmeticError,'reader failed'):
                loop.measure([group],fail,channel='swiss')
        msg = json.loads(captured.records[-1].getMessage())
        self.assertEqual(msg['jd_ut'],str(group[0][0]))
        self.assertEqual(msg['channel'],'swiss')
        with self.assertLogs('ss.mandocca',level='ERROR'):
            with self.assertRaisesRegex(ValueError,'SHORT_GROUP'):
                loop.measure([group[:1]],fail)

    def test_trace_does_not_change_results(self):
        group = next(loop.groups(1500,bins=4,cycles=8))
        with patch.object(loop,'groups',return_value=[group]):
            expected = loop.screen(loop.mk.TABLE,'REPOSITORY')
            with self.assertLogs('ss.mandocca',level='INFO') as captured:
                self.assertEqual(loop.screen(loop.mk.TABLE,'REPOSITORY',trace=True),expected)
        self.assertEqual(len(captured.records),1)
        msg = json.loads(captured.records[0].getMessage())
        self.assertEqual(msg['event'],'FORMULA_TRACE')
        self.assertEqual(msg['jd_ut'],str(group[0][0]))
        self.assertGreater(msg['karna'],0)

    def test_failure_stream_is_jsonl(self):
        with tempfile.TemporaryDirectory() as folder, patch('sys.stderr',new_callable=io.StringIO) as log:
            with self.assertRaises(SystemExit) as failure:
                runner.stream(['-c','raise ArithmeticError("bad input")'],os.environ,Path(folder)/'native.json')
            self.assertNotEqual(failure.exception.code,0)
            records = [json.loads(line) for line in log.getvalue().splitlines()]
            self.assertEqual(records[-1]['event'],'CHILD_FAILED')
            self.assertIn('bad input',records[-2]['detail'])

    def test_boundary_regression(self):
        for witness in loop.ss.WITNESSES:
            row = loop.check_cells(witness)
            self.assertEqual(row['rate_checks'],1728)
            self.assertEqual(row['velocity_checks'],96)

    def test_failure_on_old_interval_selection(self):
        with patch.object(loop.speed,'cell',lambda angle:(angle/loop.speed.STEP)%96):
            with self.assertLogs('ss.mandocca',level='ERROR'):
                with self.assertRaisesRegex(ValueError,'WRONG_CELL'):
                    loop.check_cells(loop.mk.TABLE)

    def test_no_blind_rejection(self):
        def synthetic(point,witness,profile):
            signal = math.sin(math.radians(point[3]))
            return (1j*signal,signal,0j,0j,0j)
        result = loop.screen(loop.mk.TABLE,'REPOSITORY',synthetic)
        self.assertEqual(result['received']['status'],'REVIEW_REQUIRED')
        self.assertEqual(result['projected']['status'],'NO_ANGULAR_RESPONSE')
        self.assertLess(loop.controls(),1e-12)

    def test_schedule(self):
        for group in loop.groups(1500,bins=8,cycles=16):
            self.assertEqual(len({p[2] for p in group}),1)
            self.assertEqual(len({p[3] for p in group}),16)
        with self.assertLogs('ss.mandocca',level='ERROR'):
            with self.assertRaisesRegex(ValueError,'SINGULAR_PHASE'):
                loop.measure([[(0,0,0,0)]*8],lambda point:1j)

    def test_native_screen(self):
        saved = json.loads((HERE/'native.json').read_text())['screened']
        for witness in loop.ss.WITNESSES:
            for profile in loop.mk.COUNTS:
                with self.subTest(witness=witness,profile=profile):
                    data = loop.screen(witness,profile)
                    self.assertEqual(data,saved[witness+'_'+profile])
                    self.assertEqual(len(data),5)
                    for row in data.values():
                        self.assertEqual(row['status'],'NO_ANGULAR_RESPONSE')
                        self.assertEqual(row['comparisons'],720)

    def test_replay(self):
        raw = (HERE/'native.json').read_bytes()
        native = json.loads(raw)
        replay = json.loads((HERE/'comparison.json').read_text())
        self.assertEqual(native['base'],diagnostics.verify())
        self.assertEqual(replay['base'],native['base'])
        self.assertEqual(replay['native_sha256'],hashlib.sha256(raw).hexdigest())
        self.assertEqual(native['checked'],20)
        self.assertEqual(native['rejected'],native['checked'])
        self.assertEqual(set(native['windows']),{'1500','1800','2011'})
        for key,r in native['windows'].items():
            external = replay['windows'][key]
            solar = native['solar_path'][key]
            self.assertEqual(solar['comparisons'],r['samples']-r['groups'])
            self.assertEqual(solar['changed']['elongation_deg'],solar['comparisons'])
            self.assertEqual(solar['changed']['longitude_correction_deg'],0)
            self.assertTrue(0<solar['clock_projection_deg']<0.001)
            self.assertTrue(0<solar['peak_clock_arcmin']<6)
            self.assertEqual(r['samples'],48*265)
            self.assertEqual(external['samples'],r['samples'])
            self.assertLess(r['longitude_deg'],1e-10)
            self.assertTrue(1.24<external['longitude_deg']<1.31)
            self.assertGreater(external['positive_size'],.005)
            self.assertGreater(external['negative_size'],.014)
