import unittest
from fractions import Fraction
from scipy.optimize import brentq
from ss_accuracy import r94_workflows as r, observational_intersections as obs

class PhaseRootAuditTest(unittest.TestCase):
    def test_2026_stream_matches_direct_longitude_roots(self):
        for witness in (None,'UNVE_R94_DECLARED'):
            session=r.Session('2461041.5','2461406.5',manda_witness=witness)
            total=0
            for kind,target in (('NEW_MOON',0),('FULL_MOON',180)):
                for event in session.events(kind)['events']:
                    total+=1;t=event['jd'];j=float(t);p=session.core.reduced(t)
                    a=session.core.corrected(t,'Sun');b=session.core.corrected(t,'Moon')
                    wrap=lambda x:(x+180)%360-180
                    direct=wrap(b['longitude_deg']-a['longitude_deg']-target)
                    mean=wrap(p['Moon']-p['Sun']-target)
                    self.assertLess(abs(direct),1e-6)
                    self.assertLess(abs(wrap(mean+b['manda_deg']-a['manda_deg']-direct)),1e-9)
                    def residual(x):
                        q=Fraction(str(x));sun=session.core.corrected(q,'Sun')['longitude_deg'];moon=session.core.corrected(q,'Moon')['longitude_deg']
                        return wrap(moon-sun-target)
                    control=brentq(residual,j-.25,j+.25,xtol=1e-9)
                    self.assertLess(abs(control-j)*86400,.01)
            self.assertEqual(total,25)

    def test_node_only_offset_does_not_move_syzygy(self):
        for witness in (None,'UNVE_R94_DECLARED'):
            base=r.Session('2461101','2461105',manda_witness=witness)
            shifted=r.Session('2461101','2461105',manda_witness=witness)
            shifted.core=obs._AnchoredCore(None,0,4,manda_witness=witness)
            self.assertEqual(base.events('FULL_MOON')['events'][0]['jd'],shifted.events('FULL_MOON')['events'][0]['jd'])

if __name__=='__main__':unittest.main()
