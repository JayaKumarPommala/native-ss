"""Civil time regression; all astronomy and legacy workflow tests remain separate."""
import copy
import json
import unittest
from fractions import Fraction as Q
from pathlib import Path
import numpy as np
from solver_v4 import run_request
from ss_accuracy.birth_time import (
    clock_zone, named_zone, location_clock, parse_instant, calendar_jdn, julian_jdn,
    julian, jdn, gregorian, unix_native, native_unix, Output, OffsetSeries,
    UNIX_JDN, ZONE_NAMES, TZDB_VERSION, parts,
)
from ss_accuracy.birth_workflow import Config

ROOT=Path(__file__).resolve().parents[1]

def convert(value,zones=('UTC','IST','EST','PST'),calendars=('GREGORIAN','JULIAN','SS_AHARGANA'),precision=0,loc=None):
    return run_request({'mode':'time_conversion','input':value,
        'location':loc or {},'output':{'timezones':list(zones),'calendars':list(calendars),'precision':precision}})

def stamp(r,z='UTC',cal='GREGORIAN'):
    return r['time_conversions']['timezones'][z]['calendars'][cal]['iso_with_offset']

def instant(value):
    return parse_instant(value,clock_zone('UTC'))

class BirthTimeTests(unittest.TestCase):
    def test_cross_zone_date_rollovers(self):
        r=convert({'datetime':'2026-12-26T00:15:00Z'},('UTC','IST','EST','CST','MST','PST','EDT','PDT','UTC+05:45'))
        expected={'UTC':'2026-12-26T00:15:00+00:00','IST':'2026-12-26T05:45:00+05:30',
                  'EST':'2026-12-25T19:15:00-05:00','CST':'2026-12-25T18:15:00-06:00',
                  'MST':'2026-12-25T17:15:00-07:00','PST':'2026-12-25T16:15:00-08:00',
                  'EDT':'2026-12-25T20:15:00-04:00','PDT':'2026-12-25T17:15:00-07:00',
                  'UTC+05:45':'2026-12-26T06:00:00+05:45'}
        for z,v in expected.items():self.assertEqual(stamp(r,z),v)
        roundtrip=convert({'datetime':stamp(r,'PST')});self.assertEqual(stamp(roundtrip),stamp(r))
        json.dumps(r,allow_nan=False)
    def test_julian_gregorian_historical_boundary(self):
        r=convert({'calendar':'JULIAN','datetime':'1582-10-04T00:00:00Z'})
        self.assertEqual(stamp(r),'1582-10-14T00:00:00+00:00')
        self.assertEqual(stamp(r,'UTC','JULIAN'),'1582-10-04T00:00:00+00:00')
        r=convert({'datetime':'1582-10-15T00:00:00Z'})
        self.assertEqual(stamp(r,'UTC','JULIAN'),'1582-10-05T00:00:00+00:00')
    def test_astronomical_bce_calendar_roundtrips(self):
        for y,m,d in [(-100000,2,29),(-10000,2,29),(-3101,2,18),(-1200,2,29),(0,2,29),(1,1,1),(1582,10,4),(1900,2,28),(2000,2,29),(10000,12,31),(100000,12,31)]:
            self.assertEqual(gregorian(jdn(y,m,d)),(y,m,d))
            self.assertEqual(julian(julian_jdn(y,m,d)),(y,m,d))
        self.assertEqual(calendar_jdn('JULIAN',1900,2,29),julian_jdn(1900,2,29))
        with self.assertRaises(ValueError):calendar_jdn('GREGORIAN',1900,2,29)
        r=convert({'year':0,'month':1,'day':1,'time':'00:00:00','timezone':'UTC'})
        self.assertEqual(r['time_conversions']['timezones']['UTC']['calendars']['GREGORIAN']['year'],1)
        self.assertEqual(r['time_conversions']['timezones']['UTC']['calendars']['GREGORIAN']['era'],'BCE')
    def test_exact_native_epoch_and_ahargana(self):
        r=convert({'calendar':'JULIAN','datetime':'-3101-02-18T00:00:00','timezone':'LOCAL_MEAN_TIME'},
                  ('UTC','LOCAL_MEAN_TIME','IST'),loc={'longitude_deg':75.78},precision=6)
        a=r['time_conversions'];self.assertEqual(a['native_day_exact'],'0')
        self.assertEqual(a['ss_ahargana']['integer_day'],0)
        self.assertEqual(stamp(r,'LOCAL_MEAN_TIME','JULIAN'),'-3101-02-18T00:00:00.000000+05:03:07.2')
        self.assertEqual(instant({'calendar':'JULIAN','datetime':stamp(r,'LOCAL_MEAN_TIME','JULIAN')}),0)
        q=convert({'calendar':'SS_AHARGANA','elapsed_kali_civil_days':'-1/4'})
        self.assertEqual(q['time_conversions']['ss_ahargana']['integer_day'],-1)
        self.assertEqual(q['time_conversions']['ss_ahargana']['fractional_day'],'3/4')
        self.assertEqual(instant({'julian_date':a['model_julian_date_exact']}),0)
    def test_historical_iana_and_fixed_distinct(self):
        r=convert({'datetime':'1880-01-01T00:00:00Z'},('UTC','EST','America/New_York','IST','Asia/Kolkata'))
        n=r['time_conversions']['timezones']
        self.assertEqual(n['America/New_York']['utc_offset'],'-04:56:02')
        self.assertEqual(n['America/New_York']['clock_status'],'EXTRAPOLATED_PRE_TRANSITION')
        self.assertEqual(n['EST']['utc_offset'],'-05:00')
        r=convert({'datetime':'1900-01-01T00:00:00Z'},('Asia/Kolkata','IST'))
        self.assertNotEqual(stamp(r,'Asia/Kolkata'),stamp(r,'IST'))
        self.assertEqual(r['time_conversions']['timezones']['Asia/Kolkata']['clock_status'],'TZDB_PRE_1970_LIMITED')
    def test_ancient_and_far_future_named_projection(self):
        for y in (-4999,0,10000):
            r=convert({'year':y,'month':7,'day':1,'time':'12:00:00','timezone':'UTC'},('UTC','America/New_York','Asia/Kolkata'))
            a=r['time_conversions']['timezones']['America/New_York']
            self.assertTrue(a['calendar_cycle_projection'])
            self.assertFalse(a['historical_civil_time_verified'])
            self.assertEqual(a['utc_offset'],'-04:56:02' if y<=0 else '-04:00')
            self.assertEqual(a['clock_status'],'EXTRAPOLATED_PRE_TRANSITION' if y<=0 else 'TZDB_RECURRING_OR_FIXED_RULE')
    def test_ambiguous_fall_fold_roundtrip(self):
        v={'datetime':'2026-11-01T01:30:00','timezone':'America/New_York'}
        with self.assertRaisesRegex(ValueError,'ambiguous'):convert(v)
        a,b=(convert({**v,'fold':f},('UTC','America/New_York')) for f in (0,1))
        self.assertEqual(stamp(a),'2026-11-01T05:30:00+00:00')
        self.assertEqual(stamp(b),'2026-11-01T06:30:00+00:00')
        self.assertEqual(a['time_conversions']['timezones']['America/New_York']['fold'],0)
        self.assertEqual(b['time_conversions']['timezones']['America/New_York']['fold'],1)
        self.assertEqual((Q(b['time_conversions']['native_day_exact'])-Q(a['time_conversions']['native_day_exact']))*86400,3600)
    def test_spring_gap_and_whole_date_skip(self):
        for v in [{'datetime':'2026-03-08T02:30:00','timezone':'America/New_York'},
                  {'datetime':'2011-12-30T12:00:00','timezone':'Pacific/Apia'}]:
            with self.assertRaisesRegex(ValueError,'nonexistent'):convert(v)
        a=convert({'datetime':'2026-03-08T06:59:59.999999Z'},('America/New_York',),precision=6)
        b=convert({'datetime':'2026-03-08T07:00:00Z'},('America/New_York',),precision=6)
        self.assertEqual(stamp(a,'America/New_York'),'2026-03-08T01:59:59.999999-05:00')
        self.assertEqual(stamp(b,'America/New_York'),'2026-03-08T03:00:00.000000-04:00')
    def test_dst_half_hour_and_negative_dst(self):
        a=convert({'datetime':'2026-01-01T12:00:00Z'},('Australia/Lord_Howe','Europe/Dublin','America/Los_Angeles'))
        b=convert({'datetime':'2026-07-01T12:00:00Z'},('Australia/Lord_Howe','Europe/Dublin','America/Los_Angeles'))
        self.assertEqual(a['time_conversions']['timezones']['Australia/Lord_Howe']['utc_offset'],'+11:00')
        self.assertEqual(b['time_conversions']['timezones']['Australia/Lord_Howe']['utc_offset'],'+10:30')
        self.assertEqual(a['time_conversions']['timezones']['Europe/Dublin']['utc_offset'],'+00:00')
        self.assertEqual(b['time_conversions']['timezones']['Europe/Dublin']['utc_offset'],'+01:00')
        self.assertEqual(a['time_conversions']['timezones']['America/Los_Angeles']['utc_offset'],'-08:00')
        self.assertEqual(b['time_conversions']['timezones']['America/Los_Angeles']['utc_offset'],'-07:00')
    def test_all_zone_transition_types(self):
        lo=(jdn(1800,1,1)-UNIX_JDN)*86400;hi=(jdn(2040,1,1)-UNIX_JDN)*86400
        count=0
        for key in sorted(ZONE_NAMES):
            z=named_zone(key)
            for t,offset in z.changes(lo,hi):
                count+=1
                self.assertEqual(z.info(t)['offset_seconds'],offset,(key,t))
        self.assertEqual(count,41030)
        self.assertGreater(len(ZONE_NAMES),590)
        # Test the 400-year recurrence projection outside datetime's range.
        lo=(jdn(9999,1,1)-UNIX_JDN)*86400;hi=(jdn(10002,1,1)-UNIX_JDN)*86400
        extended=0
        for key in sorted(ZONE_NAMES):
            z=named_zone(key)
            for t,offset in z.changes(lo,hi):
                extended+=1
                self.assertEqual(z.info(t)['offset_seconds'],offset,(key,t))
        self.assertEqual(extended,1140)
    def test_vector_offset_vs_scalar_both_sides(self):
        for key in ['America/New_York','America/Los_Angeles','Asia/Kolkata','Australia/Lord_Howe','Europe/Dublin','Pacific/Apia','Africa/Casablanca','Asia/Gaza']:
            zone=named_zone(key);a=float(instant({'datetime':'1800-01-01T00:00:00Z'}));b=float(instant({'datetime':'2040-01-01T00:00:00Z'}))
            series=OffsetSeries(zone,a,b)
            # One second to either side, avoiding floating representation at the jump.
            ticks=np.concatenate([series.times-1/86400,series.times+1/86400])
            np.testing.assert_allclose(series.at(ticks)*86400,[zone.info(unix_native(float(t)))['offset_seconds'] for t in ticks],atol=1e-9)
    def test_invalid_inputs(self):
        for v in [{'datetime':'1900-02-29T00:00:00Z'},{'datetime':'2026-12-31T23:59:60Z'},
                  {'datetime':'2026-01-01T00:00:00Z','timezone':'UTC'},
                  {'datetime':'2026-01-01T00:00:00','timezone':'Bad/Zone'},
                  {'datetime':'2026-01-01T00:00:00','timezone':'UTC+14:01'},
                  {'native_day':True},{'datetime':'2026-01-01T00:00:00Z','fold':1}]:
            with self.subTest(v=v):
                with self.assertRaises(ValueError):convert(v)
        with self.assertRaises(ValueError):convert({'native_day':0},('LOCAL_MEAN_TIME',))
        with self.assertRaises(ValueError):location_clock({'timezone':'UTC','utc_offset_minutes':330})
    def test_birth_workflow_dst_fold_and_gap(self):
        for day,hour,expected in [('2026-11-01',1.5,2),('2026-03-08',2.5,0)]:
            req={'mode':'birth_workflow','location':{'latitude_deg':40.7,'longitude_deg':-74,'timezone':'America/New_York'},
                 'search_window':{'start':{'datetime':day+'T04:00:00Z'},'end':{'datetime':day+'T09:00:00Z'}},
                 'obliquity_deg':23.44,'constraints':[{'kind':'local_time','hour':hour,'tolerance_minutes':5,'basis':'OUTPUT_CLOCK'}],
                 'output':{'calendars':['GREGORIAN','JULIAN','SS_AHARGANA'],'timezones':['UTC','IST','America/New_York','PST','LOCAL_MEAN_TIME']},
                 'solver':{'resolution_seconds':1}}
            result=run_request(req);self.assertEqual(result['confirmed_window_count'],expected)
            self.assertTrue(result['search_complete']);self.assertEqual(result['candidate_window_count'],expected)
            if expected:
                self.assertEqual({c['birth_local']['fold'] for c in result['results']},{0,1})
                for c in result['results']:
                    self.assertTrue(c['all_constraints_match_at_representative'])
                    self.assertEqual(set(c['time_conversions']['timezones']),set(req['output']['timezones']))
                    self.assertIn('start_time_conversions',c['candidate_window'])
    def test_legacy_and_multiformat_candidate_identical(self):
        request=json.loads((ROOT/'examples/birth_workflow_request.json').read_text())
        a=run_request(request);request['output']={'calendars':['GREGORIAN','JULIAN','SS_AHARGANA'],
            'timezones':['UTC','IST','EST','PST','Asia/Kolkata','America/New_York','America/Los_Angeles','LOCAL_MEAN_TIME']}
        b=run_request(request)
        self.assertEqual(a['status'],b['status']);self.assertEqual(a['diagnostics'],b['diagnostics'])
        self.assertEqual(a['results'][0]['representative_native_day'],b['results'][0]['representative_native_day'])
        self.assertEqual(a['results'][0]['grahas'],b['results'][0]['grahas'])
        self.assertEqual(len(b['results'][0]['time_conversions']['timezones']),8)
    def test_julian_search_years_and_named_location(self):
        req={'mode':'birth_workflow','location':{'latitude_deg':25,'longitude_deg':82.5,'timezone':'Asia/Kolkata'},
            'search_window':{'start_year':-1199,'end_year':-1199,'calendar':'JULIAN'},
            'obliquity_deg':24,'constraints':[{'kind':'tithi','number':1}]}
        c=Config(req)
        self.assertAlmostEqual(c.start,float(parse_instant({'calendar':'JULIAN','year':-1199,'month':1,'day':1},c.primary_zone)),places=8)
        self.assertEqual(c.window_calendar,'JULIAN')
        self.assertLess(c.end,float(parse_instant({'calendar':'JULIAN','year':-1198,'month':1,'day':1},c.primary_zone))+1e-10)
