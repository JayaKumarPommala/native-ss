"""Checks numerical closure and selected Swiss frame-control behavior."""
import importlib.util
import json
import os
import tempfile
import unittest
from fractions import Fraction
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('ss_phase_plane', ROOT/'benchmarks/ss-eclipse-phase-plane-epoch-audit.py')
audit=importlib.util.module_from_spec(spec); spec.loader.exec_module(audit)

class PhasePlaneEpochTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d=json.loads((ROOT/'research/ss-accuracy/SS_ECLIPSE_PHASE_PLANE_EPOCH_AUDIT.json').read_text())

    def test_each_phase_decomposes_and_epoch_reconstructs(self):
        self.assertEqual(len(self.d['cases']),5)
        self.assertFalse(self.d['source_constants_changed'])
        for r in self.d['cases']:
            self.assertAlmostEqual(audit.wrap(r['mean_vs_reference_true_phase_proxy_deg']+r['source_manda_phase_deg']-r['source_true_minus_reference_true_phase_deg']),0,places=8)
            self.assertLess(abs(r['source_epoch_mean_phase_closure_deg']),1e-7)
            self.assertAlmostEqual(audit.wrap(r['swiss_j2000']['phase_deg']-r['swiss_date']['phase_deg']),r['swiss_j2000_minus_date_phase_deg'],places=8)

    def test_real_source_and_reference_sample(self):
        ephe=os.environ.get('SS_SWISS_EPHE_PATH','/tmp/ss-swiss-eph')
        if not (Path(ephe)/'semo_18.se1').exists():self.skipTest('Swiss files unavailable')
        audit.swe.set_ephe_path(ephe)
        core=audit.ss.Core(audit.WITNESS,manda_witness=audit.WITNESS)
        r=self.d['cases'][-1]
        with tempfile.TemporaryDirectory() as tmp:
            with audit.diag.json_log(str(Path(tmp)/'trace.jsonl'),detail=True):
                actual=audit.case(core,r['label'],r['jd_ut'])
        for key in ('source_lunar_manda_deg','source_solar_manda_deg','source_true_minus_reference_true_phase_deg','swiss_j2000_minus_date_lunar_lat_arcmin'):
            self.assertAlmostEqual(actual[key],r[key],places=6)
        self.assertEqual(Fraction(self.d['source_epoch_jd_nominal']),audit.ss.EPOCH)

if __name__=='__main__':unittest.main()
