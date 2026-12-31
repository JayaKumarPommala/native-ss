"""Test transcription, source outcome, and observed/reference residual arithmetic."""
import importlib.util,json,unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('eclipse_readings',ROOT/'benchmarks/ss-independent-eclipse-readings.py')
mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)

class ObservedReadingsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data=json.loads((ROOT/'research/ss-accuracy/SS_INDEPENDENT_ECLIPSE_READINGS.json').read_text())

    def test_2025_transcription_and_classification(self):
        d=self.data['visual_contacts_2025']; rows=d['contacts']
        self.assertEqual([r['reported_observed_ut'] for r in rows],['05:09:15','06:26:05','07:31:35','08:47:50'])
        self.assertEqual(d['source_classification'],'partial')
        for i in (1,2):
            self.assertIsNone(rows[i]['source_ut_like'])
            self.assertEqual(d['source_events']['durations'][('internal_first','internal_last')[i-1]]['status'],'NO_SEED')
        self.assertIn('not given',d['uncertainty'])

    def test_published_moon_centre_and_swiss_difference(self):
        a=self.data['lunar_astrometry_2019']; p=a['observed_derived_moon_centre_j2000']; s=a['swiss_j2000_apparent']; d=a['swiss_minus_observed_derived']
        self.assertEqual(p['distance_km'],357046)
        self.assertAlmostEqual((s['ra_hours']-p['ra_hours'])*54000,d['ra_coordinate_arcsec'],places=8)
        self.assertAlmostEqual(s['distance_km']-p['distance_km'],d['distance_km'],places=8)
        self.assertFalse(self.data['constants_changed']);self.assertFalse(self.data['baseline_changed'])

if __name__=='__main__':unittest.main()
