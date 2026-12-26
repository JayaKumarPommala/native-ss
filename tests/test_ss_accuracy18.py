import math
import sys
from pathlib import Path
from fractions import Fraction as Q
import unittest
from unittest.mock import patch
from tempfile import TemporaryDirectory
from PIL import Image
import hashlib

from ss_accuracy import resolution18 as r, r94_workflows as rw
from test_ss_accuracy16 import step
from ss_recovered import ss_source_eclipse_rules as iv
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'research'/'ss-accuracy'))
import accuracy18 as a


class Proofs(unittest.TestCase):
    def test_disjoint_circle(self):
        self.assertEqual(r.no_inner_circle([11,0],[10,1],[9,0],1,2)['status'],'NO_INNER_CONTACT_ON_CIRCUMCIRCLE')
        self.assertEqual(r.no_inner_circle([11,0],[10,1],[9,0],1,10)['status'],'NOT_EXCLUDED')
        self.assertEqual(r.no_inner_circle([0,0],[1,0],[2,0],1,2)['status'],'COLLINEAR_OR_COINCIDENT')

    def test_sine_enclosures(self):
        for n in range(-720,721):
            lo,hi=r.sin_abs_bounds(Q(n,2))
            self.assertLessEqual(float(lo),abs(math.sin(math.radians(n/2)))+1e-15)
            self.assertGreaterEqual(float(hi)+1e-15,abs(math.sin(math.radians(n/2))))

    def test_lunar_bound(self):
        z=r.review(step(4,'F.contacts','r94_eclipse_pipeline'))
        e=z['original']['result']['source_result']['events'][0]
        ev=z['source_evidence']['events'][0]
        b=ev['inner_time']
        self.assertEqual(b['status'],'PROVEN_NO_TEMPORAL_INNER_CONTACT')
        self.assertGreater(b['latitude_lower_bound_arcmin'],b['inner_radius_arcmin'])
        core=rw.Core()
        for i in range(-100,101):
            t=e['syzygy']+b['half_window_days']*i/100
            beta=abs(iv.lunar_latitude_arcmin(core.corrected(t,'Moon')['longitude_deg'],
                                               core.corrected(t,'Rahu')['longitude_deg']))
            self.assertGreaterEqual(beta,float(b['latitude_lower_bound_arcmin'])-1e-9)
        self.assertEqual(ev['inner_drawing']['status'],'NO_INNER_CONTACT_ON_CIRCUMCIRCLE')
        self.assertEqual(z['observation_certification'],'NOT_CERTIFIED')

    def test_all_markers(self):
        rows,fields=a.audit()
        self.assertEqual((len(rows),len(fields)),(26,190))
        self.assertEqual(sum(x['remaining_markers']==0 for x in rows),5)
        self.assertEqual(sum(x['disposition18']=='PROVEN_NO_TEMPORAL_INNER_CONTACT' for x in fields),8)
        self.assertTrue(all(x['observation_certification']=='NOT_CERTIFIED' for x in rows))


class Manuscript(unittest.TestCase):
    def test_compare_is_not_authentication(self):
        with TemporaryDirectory() as tmp:
            p=Path(tmp)/'01r.png'
            im=Image.new('L',(10,10),127);im.save(p)
            side={'side':'1r','png_sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
            box=[1,2,5,6];digest=hashlib.sha256(im.crop(box).tobytes()).hexdigest()
            read=a.read
            def read_fixture(name):
                if name=='SIDES_16.csv':return [side]
                return read(name)
            region=dict(side='1r',box=box,sha256=digest)
            base=dict(verse_id='SS.1.1',reviewer='A',regions=[region],grantha='𑌕')
            with patch.object(a,'read',side_effect=read_fixture):
                row=a.compare_readings([base,dict(base,reviewer='B')],Path(tmp))[0]
                self.assertEqual(row['status'],'AGREEMENT_AWAITING_ADJUDICATION')
                self.assertEqual(row['authentication'],'OPEN')
                self.assertEqual(a.compare_readings([base],Path(tmp))[0]['status'],'REVIEW_REQUIRED')
                self.assertRaises(ValueError,a.compare_readings,[base,base],Path(tmp))
                self.assertRaises(ValueError,a.compare_readings,[dict(base,regions=[dict(region,sha256='x')])],Path(tmp))
