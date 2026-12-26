"""Check manuscript inventory, source provenance and discrepancies offline."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'research'/'ss-accuracy'))
import accuracy14 as a


class WhishAudit(unittest.TestCase):
    def test_manifest(self):
        rows=a.read('WHISH_14.csv')
        self.assertEqual([int(r['capture']) for r in rows],list(range(1,305)))
        self.assertEqual(len({r['streams_sha256'] for r in rows}),304)
        for i,r in enumerate(rows,1):
            self.assertEqual(r['kind'],'Cover' if i in (1,304) else 'Normal')
            self.assertEqual(r['link'],a.PDF+'#page='+str(i))
            self.assertEqual(int(r['pdf_page']),i)

    def test_evidence(self):
        rows=a.chapters()
        self.assertEqual([int(r['chapter']) for r in rows],list(range(1,15)))
        self.assertEqual(sum(int(r['verses']) for r in rows),500)
        refs=a.read('REFERENCES_14.csv')
        ids={r['id'] for r in refs}
        self.assertEqual(len(ids),len(refs))
        self.assertEqual(len(ids),44)
        for r in rows:
            self.assertTrue(set(r['reference_ids'].split())<=ids)
            self.assertEqual(r['certified'],'NO')
        self.assertTrue(all(r['independent_observation']=='NO' for r in a.read('DATE_REVIEW_14.csv')))

    def test_days(self):
        rows=a.day_checks()
        self.assertEqual([r['creation_days'] for r in rows],[714404106527,714404108572,714404108609])
        self.assertEqual([r['engine_minus_printed_days'] for r in rows],[0,0,1])
        self.assertEqual(rows[2]['omitted'],rows[1]['omitted'])

    def test_longitudes_at_printed_day(self):
        rows=a.phases()
        self.assertEqual(len(rows),10)
        self.assertEqual([r['engine_minus_print_arcsec'] for r in rows[-2:]],
                         ['+0.345821','+0.343668'])
        self.assertEqual(rows[0]['engine_minus_print_arcsec'],'+26.345821')
        self.assertEqual(rows[4]['engine_minus_print_arcsec'],'-52.656332')
        self.assertEqual(rows[5]['printed_kali_days'],1811981)
        self.assertEqual(rows[6]['engine_minus_print_arcsec'],'+0.692541')
        self.assertEqual(a.read('PHASE_CHECKS_14.csv'),[{k:str(v) for k,v in r.items()} for r in rows])
