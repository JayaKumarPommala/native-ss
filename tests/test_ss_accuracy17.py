import sys
from pathlib import Path
import unittest
from fractions import Fraction as Q
from ss_accuracy import resolution17 as r, ss_only, exact
from ss_accuracy.api import run_accuracy_request
from test_ss_accuracy16 import step

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'research'/'ss-accuracy'))
import accuracy17
import grantha17 as g
from PIL import Image


class Review(unittest.TestCase):
    def test_all_prior_flags(self):
        rows,fields=accuracy17.audit()
        self.assertEqual((len(rows),len(fields)),(26,190))
        self.assertEqual(sum(x['source_disposition']=='SOURCE_RESULT_COMPLETE_WITH_EXCLUSIONS' for x in rows),4)
        self.assertTrue(all(x['evidence_status']=='NOT_CERTIFIED' for x in rows))

    def test_native_path_geometry(self):
        s=step(13,'F.armillary','armillary_assembly')
        epoch=dict(elapsed_days=1811981,motion_radius='TRIJYA')
        z=r.review(s,dict(native_epoch=epoch))
        paths=z['derivation']['paths']
        self.assertEqual(len(paths),6)
        self.assertEqual(paths['MOON']['inclination_deg'],Q(9,2))
        for body,params in paths.items():
            p=ss_only.planet_state(epoch['elapsed_days'],body,s['arguments']['witness'],motion_radius='TRIJYA')
            self.assertEqual(params['node_deg'],p['corrected_node_deg'])
            self.assertEqual(z['supplement']['planetary_paths'][body]['ascending_node_deg'],params['node_deg'])
        self.assertRaises(ValueError,r.review,s,dict(native_epoch=epoch,planetary_nodes={}))
        wire=run_accuracy_request(dict(mode='source_accuracy',profile=r.PROFILE,operation='review',
                                      arguments=dict(step=s,context=dict(native_epoch=epoch))))
        self.assertEqual(wire['result']['observation_certification'],'NOT_CERTIFIED')

    def test_excluded_seed_is_not_global_contact_certificate(self):
        s=step(4,'F.half_duration','eclipse_half_duration')
        out=r.review(s)
        self.assertEqual(out['issues'][0]['disposition'],'VALID_NEGATIVE_RADICAND')
        self.assertEqual(out['original']['result']['internal']['status'],'NO_SEED')


class OCR(unittest.TestCase):
    def test_consensus_abstains(self):
        p={'a':[('𑌕',.99)],'b':[('𑌗',.99)]}
        self.assertEqual(g.consensus(p)['proposal'],'?')
        p['b']=p['a']
        self.assertEqual(g.consensus(p)['status'],'UNVERIFIED_CONSENSUS')

    def test_aspect_ratio(self):
        im=Image.new('L',(10,30),0)
        padded=g.square(im)
        self.assertEqual(padded.width,padded.height)
        box=padded.point(lambda p:255-p).getbbox()
        self.assertEqual((box[2]-box[0],box[3]-box[1]),im.size)

    def test_inventory(self):
        rows=g.read('WHISH_VERSES_17.csv')
        self.assertEqual(len(rows),500)
        self.assertTrue(all(x['status']=='OPEN' and not x['diplomatic_grantha'] for x in rows))
