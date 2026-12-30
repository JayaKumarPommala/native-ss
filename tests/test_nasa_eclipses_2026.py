import importlib.util
import json
import unittest
from fractions import Fraction
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('ss_nasa_eclipse_audit',ROOT/'benchmarks/ss-nasa-eclipses-2026.py')
audit=importlib.util.module_from_spec(spec);spec.loader.exec_module(audit)

class NasaEclipseAuditTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.fixture=json.loads(audit.FIXTURES.read_text(encoding='utf8'))
        cls.results=audit.run(cls.fixture['events'],None)

    def test_catalog_scope_and_clock(self):
        self.assertEqual(len(self.results),4)
        self.assertEqual([x['nasa_type'] for x in self.results],['ANNULAR','TOTAL','TOTAL','PARTIAL'])
        self.assertEqual(audit.julian('2000-01-01T12:00:00'),Fraction(2451545))
        self.assertEqual(audit.iso(Fraction(2451545)),'2000-01-01T12:00:00Z')

    def test_catalog_clock_preserves_fraction_and_offset(self):
        base=audit.julian('2026-03-03T11:37:48Z')
        self.assertEqual(audit.julian('2026-03-03T11:37:48.5Z')-base,Fraction(1,172800))
        self.assertEqual(audit.julian('2026-03-03T05:37:48.5-06:00'),base+Fraction(1,172800))
        self.assertEqual(audit.julian('2026-03-04T01:07:48+13:30'),base)

    def test_contact_roots_include_exact_sample_and_sign_bracket(self):
        grid=[0.,1.,2.,3.]
        f=lambda x:(x-1)*(x-2.5)
        roots=audit.contact_roots(grid,[f(x) for x in grid],f)
        self.assertEqual(len(roots),2)
        self.assertEqual(roots[0],1.)
        self.assertAlmostEqual(roots[1],2.5,places=9)
        tangent=lambda x:(x-1)**2
        self.assertEqual(audit.contact_roots(grid,[tangent(x) for x in grid],tangent),[1.])
        with self.assertRaises(ValueError):audit.contact_roots(grid,[1.],f)

    def test_solar_bounds_do_not_assert_totality(self):
        for row in (self.results[0],self.results[2]):
            self.assertIn(row['source_at_nasa_greatest']['source_necessary_bound_status'],('NOT_EXCLUDED','EXCLUDED'))
            self.assertNotIn('source_planar_stage',row['source_at_nasa_greatest'])

    def test_lunar_totality_discrepancy_and_minimum_search(self):
        march,august=self.results[1],self.results[3]
        self.assertEqual(march['source_at_nasa_greatest']['source_planar_stage'],'TOTAL_UMBRAL_OVERLAP')
        self.assertEqual(len(august['source_lunar_contacts']['inner_totality']),2)
        for row in (march,august):
            middle=audit.julian(row['source_lunar_contacts']['minimum_source_center_separation_utc_nominal'].removesuffix('Z'))
            core=audit.r.Core('UNVE_R94_DECLARED')
            f=lambda t:audit.point(core,t,'LUNAR')['source_center_separation_arcmin']
            # The optimizer must find an interior minimum, including despite the
            # large absolute Julian day. This catches a misleading early stop.
            self.assertLess(f(middle),f(middle-Fraction(5,1440)))
            self.assertLess(f(middle),f(middle+Fraction(5,1440)))

if __name__=='__main__':unittest.main()
