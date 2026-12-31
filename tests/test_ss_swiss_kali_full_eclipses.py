import importlib.util
from fractions import Fraction
from pathlib import Path
import unittest
from ss_accuracy import r94_workflows as r
P=Path(__file__).resolve().parents[1]/'benchmarks/ss-swiss-kali-full-eclipses.py'
spec=importlib.util.spec_from_file_location('ss_swiss_kali_full',P)
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)

class Offsets(unittest.TestCase):
    def test_derived_core_preserves_rates_and_source(self):
        base=r.Core(m.W,manda_witness=m.W);t=r.EPOCH
        offsets={'Sun':2.,'Moon':4.,'Sun.apsis':5.,'Moon.apsis':6.,'Rahu':7.}
        c=m.InitializedCore(offsets)
        for k,v in offsets.items():
            self.assertAlmostEqual(m.wrap(c.reduced(t)[k]-base.reduced(t)[k]),v)
            self.assertAlmostEqual(m.wrap(c.reduced(t+10)[k]-base.reduced(t+10)[k]),v)
        self.assertEqual(base.reduced(t)['Sun'],0.)
    def test_phase_roots_use_initialized_offsets(self):
        lo=Fraction('2461406.5');session=r.Session(lo,lo+35,m.W,manda_witness=m.W)
        session.core=m.InitializedCore({'Sun':2.,'Moon':4.,'Sun.apsis':5.,'Moon.apsis':6.,'Rahu':7.})
        roots=session.events('NEW_MOON')['events'];self.assertTrue(roots)
        for root in roots:
            self.assertLess(abs(m.wrap(session.core.corrected(root['jd'],'Moon')['longitude_deg']-session.core.corrected(root['jd'],'Sun')['longitude_deg'])),1e-5)
if __name__=='__main__':unittest.main()
