import sys
import unittest
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]/'research'/'ss-accuracy'
sys.path.insert(0,str(ROOT))
import accuracy12 as audit


class Evidence12(unittest.TestCase):
    def test_replay(self):
        for name,rows in zip(['PENN_LINKS','NUMERICAL_EVIDENCE','CHAPTER_EVIDENCE'],audit.audit(),strict=True):
            self.assertEqual(audit.read(name+'_12.csv'),[{k:str(v) for k,v in r.items()} for r in rows])

    def test_chapter_scope(self):
        samples,checks,matrix=audit.audit()
        self.assertEqual([int(c['chapter']) for c in matrix],list(range(1,15)))
        self.assertEqual(sum(int(c['verses']) for c in matrix),500)
        self.assertEqual([c['direct_penn_passages'] for c in matrix],[12,8,5,4]+[0]*10)
        self.assertEqual(len(samples),29)
        self.assertFalse(any(c['independent_events'] for c in matrix))
        self.assertEqual({r['independent_observation'] for r in checks},{'NO'})
        for s in samples:
            leaf=int(s['folio'][:-1])
            scan=leaf if s['folio'].endswith('v') else leaf-1
            self.assertEqual(s['image'],audit.PENN%scan)

    def test_readings_not_calibrations(self):
        checks=audit.audit()[1]
        delta={r['quantity']:Fraction(r['engine_minus_source']) for r in checks}
        self.assertEqual(delta['civil days per four-age cycle'],1378)
        self.assertEqual(delta['civil days per solar revolution']*86400,Fraction(689,25))
        for w,expected in [('GRETIL_NUMBER_WORDS',[2,-8,0]),('RANGANATHA_RECURRENCE',[0,0,0])]:
            self.assertEqual([delta[w+' entry '+str(i)] for i in (18,22,24)],expected)
