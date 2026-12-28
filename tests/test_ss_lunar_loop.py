"""Regression gates for the matched-anomaly lunar loop."""
import hashlib
import json
import math
from pathlib import Path
import sys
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
    finally:
        del sys.path[:len(paths)]


class LunarLoop(unittest.TestCase):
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
            self.assertEqual(r['samples'],48*265)
            self.assertEqual(external['samples'],r['samples'])
            self.assertLess(r['longitude_deg'],1e-10)
            self.assertTrue(1.24<external['longitude_deg']<1.31)
            self.assertGreater(external['positive_size'],.005)
            self.assertGreater(external['negative_size'],.014)
