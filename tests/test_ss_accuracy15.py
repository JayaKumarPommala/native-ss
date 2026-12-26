"""Source-bound checks for Whish coverage and the two midnight conventions."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'research'/'ss-accuracy'))
import accuracy15 as a


class MidnightAndManuscript(unittest.TestCase):
    def test_calendar(self):
        rows = a.calendar()
        self.assertEqual([r['engine_day'] for r in rows],[1811945,1811968,1811981,1811982,1811997])
        self.assertEqual([r['delta_days'] for r in rows],[0]*5)
        self.assertEqual([r['current_lord'] for r in rows],['Sun','Mars','Moon','Mars','Mercury'])
        self.assertEqual(rows[2]['omitted'],rows[3]['omitted'])
        self.assertEqual(rows[3]['lunar_tithis']-rows[2]['lunar_tithis'],1)
        self.assertEqual(a.read('DAY_CHECKS_14.csv')[-1]['engine_minus_printed_days'],'1')

    def test_local_boundary(self):
        rows = a.opposition()
        self.assertEqual(rows[0]['kali_day'],1811982)
        for first,last in (rows[2:4],rows[4:]):
            self.assertEqual([first['kali_day'],last['kali_day']],[1811981,1811982])
            self.assertEqual([first['tithis_elapsed'],last['tithis_elapsed']],[13,15])
            self.assertLess(float(first['elongation_deg']),168)
            self.assertGreater(float(last['elongation_deg']),180)
            self.assertAlmostEqual(float(first['hours_to_opposition'])-float(last['hours_to_opposition']),24)
            self.assertAlmostEqual(float(first['opposition_local_day'])+float(a.Q(first['offset_days'])),
                                   float(rows[0]['opposition_local_day']),places=7)

    def test_captures(self):
        rows = a.read('CAPTURES_15.csv')
        self.assertEqual([int(r['capture']) for r in rows],list(range(306)))
        self.assertEqual(len({r['sha256'] for r in rows}),306)
        self.assertEqual([int(r['capture']) for r in rows if r['kind']=='Color Card'],[0,305])
        sides = a.folios()
        self.assertEqual(len({(r['capture'],r['half']) for r in sides}),44)
        self.assertEqual([sides[i]['capture'] for i in [0,41,42,43]],[195,174,174,173])
        self.assertEqual(sides[41]['candidate_folio'],'21v')
        self.assertEqual(sides[41]['half'],'lower')

    def test_verse_coverage(self):
        verses = a.ledger()
        self.assertEqual(verses,a.read('WHISH_VERSES_15.csv'))
        self.assertEqual(sum(v['whish_evidence']=='UNALIGNED' for v in verses),494)
        self.assertEqual({v['direct_authentication'] for v in verses},{'OPEN'})
        chapters = a.chapters(verses)
        self.assertEqual(len(chapters),14)
        self.assertEqual(sum(c['excerpt_comparisons'] for c in chapters),6)
        self.assertTrue(all(c['certified']=='NO' for c in chapters))
        refs = a.read('REFERENCES_15.csv')
        ids = {r['id'] for r in refs}
        self.assertEqual(len(ids),47)
        self.assertTrue(all(set(c['reference_ids'].split())<=ids for c in chapters))
