from pathlib import Path
import sys
import unittest
from unittest.mock import patch

from ss_accuracy import ss_v9 as v, resolution
from ss_accuracy.api import run_accuracy_request
from test_ss_accuracy09 import link_case, literal

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'research'/'ss-accuracy'))
import accuracy16
import grantha16 as g


def step(ch,f,op):
    return dict(id='origin',chapter=ch,formula_id=f,operation=op,arguments=literal(link_case(f,op)[0]))


class Dependencies(unittest.TestCase):
    def test_real_partial_projection(self):
        origin=step(6,'F.phase_on_path','r94_atomic_rule')
        target=dict(id='target',chapter=3,formula_id='F.gnomon',operation='gnomon',
                    arguments=dict(value={'$result':'origin','path':['classification']}))
        # Inspect the actual resolved argument before a consumer can coerce it.
        with patch.dict(v.OPERATORS,gnomon=lambda value: value):
            self.assertEqual(v.engine_execute([origin,target])['steps'][1]['result'],'PARTIAL')

    def test_nested_guard(self):
        self.assertFalse(v.contains_limit({'classification':'PARTIAL','candidate':'PARTIAL_CANDIDATE'}))
        for bad in [{'status':'PARTIAL'},{'status':'PARTIAL_CONTACTS_UNRESOLVED'},
                    {'classification':'UNKNOWN'},{'other':'PARTIAL'},{'candidate':'PARTIAL'},
                    {'classification':'PARTIAL','other':[None]}, {'nested':{'status':'NO_SEED'}}]:
            self.assertTrue(v.contains_limit(bad))

    def test_audit(self):
        rows,fields=accuracy16.links()
        self.assertEqual(len(rows),26)
        self.assertEqual(len(fields),190)
        self.assertEqual({r['step'] for r in rows},{f['step'] for f in fields})

    def test_supplement(self):
        s=step(2,'F.motion_class','motion_taxonomy')
        result=run_accuracy_request(dict(mode='source_accuracy',profile=resolution.PROFILE,operation='review',
            arguments=dict(step=s,context=dict(motion_trend_arcmin_day2=-1))))['result']
        self.assertEqual(result['supplement']['source_class'],'ATIVAKRĀ')
        self.assertEqual(result['original']['result']['numeric_subclass'],'UNKNOWN')
        self.assertRaises(ValueError,resolution.review,s,{'motion_arcmin_day':3})
        clock=resolution.review(step(13,'F.clocks','clock_register'))['supplement']
        self.assertEqual(clock['water_bowl']['vessel']['capacity_water_mass_pala'],60)
        self.assertEqual(clock['orifice_diameter'],'UNKNOWN')


class Grantha(unittest.TestCase):
    def test_transliterate(self):
        self.assertEqual(g.iast('𑌕𑌾𑌲𑌃'), 'kālaḥ')
        self.assertEqual(g.iast('𑌸𑍂𑌰𑍍𑌯'), 'sūrya')
        self.assertEqual(g.iast('𑌕𑍍𑌷𑍇𑌤𑍍𑌰𑌂'), 'kṣetraṃ')
        self.assertRaises(ValueError,g.iast,'𑌾')
        self.assertRaises(ValueError,g.iast,'sūrya')

    def test_no_auto_authentication(self):
        row=dict(verse_id='SS.1.1',line_ids='1r-01',crop_sha256='a',grantha='𑌕?')
        anchors=[dict(line_id='1r-01',crop_sha256='a')]
        out=g.collate([row],anchors)[0]
        self.assertEqual(out['comparison'],'INCOMPLETE')
        self.assertEqual(out['authentication'],'REVIEW_REQUIRED')
        self.assertRaises(ValueError,g.collate,[row,row],anchors)
        self.assertRaises(ValueError,g.collate,[dict(row,crop_sha256='b')],anchors)
