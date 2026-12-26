"""Validate the published textual apparatus without the external OCR files."""
import csv
import json
import unittest
from collections import Counter
from fractions import Fraction
from pathlib import Path

from ss_accuracy import ss_only, ss_v9

ROOT = Path(__file__).resolve().parents[1]/'research'/'ss-accuracy'


def read(name):
    with (ROOT/name).open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


class ReadingReview(unittest.TestCase):
    def test_full_queue(self):
        queue = read('TEXT_REVIEW_QUEUE_10.csv')
        records = read('VERSE_ADJUDICATION_11.csv')
        self.assertEqual(len(records), 74)
        self.assertEqual([r['verse_id'] for r in records], [r['verse_id'] for r in queue])
        self.assertEqual({int(r['chapter']) for r in records}, set(range(1,15)))
        self.assertEqual({r['critical_status'] for r in records}, {'OPEN'})
        self.assertEqual([r['verse_id'] for r in read('READING_IMPACT_11.csv')],
                         [r['verse_id'] for r in records])
        master = read('MASTER_VERSE_LEDGER.csv')
        self.assertEqual(len(master),500)
        self.assertEqual({r['verse_id']:r['accuracy11_selected_contexts'] for r in master
                          if r['accuracy11_selected_contexts']},
                         {r['verse_id']:r['selected_contexts'] for r in records})

    def test_site_provenance(self):
        rows = read('LOCUS_EVIDENCE_11.csv')
        summary = json.loads((ROOT/'TEXT_ADJUDICATION_SUMMARY_11.json').read_text())
        self.assertEqual(len(rows),150)
        self.assertEqual(Counter(r['selection'] for r in rows),summary['site_choices'])
        expected = [(r['verse_id'],str(i),d) for r in read('TEXT_REVIEW_QUEUE_10.csv')
                    for i,d in enumerate(json.loads(r['variant_sites']),1)]
        for r,(vid,i,d) in zip(rows,expected,strict=True):
            self.assertEqual((r['verse_id'],r['site']),(vid,i))
            self.assertEqual((r['archive'],r['gretil']),(d['archive_span'],d['gretil_span']))
            self.assertEqual(r['previous_evidence'],d['status'])
            self.assertTrue(r['locator'] and r['normalized_context'])
            self.assertRegex(r['source_sha256'],r'^[a-f0-9]{64}(;[a-f0-9]{64})?$')
            self.assertEqual(r['selected_span_or_window'],
                             r[{'A':'archive','G':'gretil','W':'normalized_context'}[r['selection']]])

    def test_v7_square_of_one_sign_sine(self):
        for w in ss_only.WITNESSES:
            one_sign = ss_only.jy(30,w)
            self.assertEqual(one_sign,1719)
            for angle in (-90,-30,0,30,90):
                r = ss_v9.OPERATORS['parallax_tabular'](angle,0,0,720,w,latitude_rule='MEAN_MOTION')
                value = Fraction(ss_only.jy(angle,w)*3438,one_sign**2)
                self.assertEqual(r['lambana_ghatika_lower'],value)
                self.assertEqual(r['lambana_ghatika_upper'],value)
