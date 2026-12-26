"""Verify editorial traceability and conditional comparisons, without live access."""
from fractions import Fraction as Q
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'research'/'ss-accuracy'))
import accuracy13 as a


class SourceReview13(unittest.TestCase):
    def test_references(self):
        refs=a.references()
        ids={r['id'] for r in refs}
        self.assertEqual(len(ids),len(refs))
        self.assertEqual(len(ids),39)
        markdown=(a.ROOT/'REFERENCES_13.md').read_text()
        for r in refs:
            self.assertTrue(r['url'].startswith('https://'))
            self.assertIn(r['url'],markdown)
        ms=a.tsv('NEPAL_RECORDS')
        self.assertEqual(len(ms),21)
        self.assertEqual([r['id'] for r in ms if r['scope']=='I_AND_XIV_EXCERPTS'],
                         ['N04','N05','N06','N07','N09','N10','N18'])
        self.assertEqual(len({r['accession'] for r in ms}),19)
        for row in a.tsv('DATE_REVIEW'):
            self.assertTrue(set(row['sources'].split())<=ids)

    def test_date_comparison(self):
        values={r['first_correction']:r for r in a.ayana()}
        self.assertEqual(Q(values['SUBTRACT']['engine_deg']),Q(13*3600+59*60+42,3600))
        self.assertEqual(values['SUBTRACT']['engine_minus_text_arcsec'],'-18')
        self.assertEqual(values['ADD']['engine_minus_text_arcsec'],'-100782')
        self.assertTrue(all(r['independent_observation']=='NO' for r in values.values()))

    def test_conditional_calendar(self):
        self.assertEqual([r['possible_sun_arcmin'] for r in a.calendar()],
                         ['(4680,5840)','(4320,5480)','(17080,18240)','(16720,17880)'])

    def test_outputs(self):
        for key,f in [('REFERENCES',a.references),('AYANA_COMPARISON',a.ayana),
                      ('CALENDAR_CONSTRAINTS',a.calendar),('CHAPTER_EVIDENCE',a.matrix)]:
            self.assertEqual(a.read(key+'_13.csv'),[{k:str(v) for k,v in r.items()} for r in f()])
        self.assertEqual(len(a.matrix()),14)
        self.assertEqual(sum(int(r['verses']) for r in a.matrix()),500)
        self.assertTrue(all(r['certified']=='NO' and not r['qualified_new_observations'] for r in a.matrix()))
