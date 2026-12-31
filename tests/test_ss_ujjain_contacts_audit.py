import importlib.util,json,unittest
from pathlib import Path
P=Path(__file__).resolve().parents[1]
HAS_SWISS=importlib.util.find_spec('swisseph') is not None
if HAS_SWISS:
 spec=importlib.util.spec_from_file_location('ujjain_contacts',P/'benchmarks/ss-ujjain-contacts-audit.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
@unittest.skipUnless(HAS_SWISS,'optional Swiss Ephemeris not installed')
class ContactsAudit(unittest.TestCase):
 def test_fractional_jd_roundtrip_and_sign(self):
  self.assertEqual(m.utc('4903090/2'),'2000-01-01T12:00:00Z')
  self.assertAlmostEqual(m.contact('4903090/2',2451545.5,'test')['source_minus_swiss_minutes'],-720)
 def test_scope_and_unresolved_horizon(self):
  d=json.loads((P/'research/ss-accuracy/SS_UJJAIN_CONTACTS_AUDIT.json').read_text())
  self.assertEqual([x['contact'] for x in d['2026_lunar']['contacts']],['U1','U2','U3','U4'])
  self.assertEqual([x['contact'] for x in d['2027_solar']['contacts']],['C1','C4'])
  self.assertEqual(d['2026_lunar']['source_local_visibility'],'UNKNOWN')
  self.assertEqual(d['2027_solar']['source_local_visibility'],'UNKNOWN')
  g=d['2026_lunar']['same_time_geocentric_horizon_diagnostic'];self.assertGreater(abs(g['source_declination_deg']-g['swiss_declination_deg']),10)
if __name__=='__main__': unittest.main()
