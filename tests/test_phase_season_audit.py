import unittest
from fractions import Fraction
from ss_accuracy import exact, r94_workflows as r

class PhaseSeasonAuditTest(unittest.TestCase):
    def test_ss_six_and_twelve_months_from_exact_counts(self):
        count=exact.REV['MOON']-exact.REV['SUN']
        self.assertEqual(count,53433336)
        self.assertEqual(exact.CIVIL,1577917828)
        for n,days,axis in ((6,177.1835276764,4.0205911905),(12,354.3670553529,8.0411823810)):
            dt=Fraction(n*exact.CIVIL,count)
            self.assertAlmostEqual(float(dt),days,places=8)
            self.assertAlmostEqual(float((dt*(r.RATES['Sun']-r.RATES['Rahu']))%180),axis,places=8)

    def test_six_year_phase_ownership(self):
        # JD boundaries are literal 00:00 UTC labels, with source axis nominal.
        bounds=('2459215.5','2459580.5','2459945.5','2460310.5','2460676.5','2461041.5','2461406.5')
        totals={'NEW_MOON':0,'FULL_MOON':0}
        for start,end in zip(bounds,bounds[1:]):
            session=r.Session(start,end)
            for kind in totals:
                stream=session.events(kind)
                self.assertEqual(stream['status'],'COMPUTED')
                totals[kind]+=len(stream['events'])
                self.assertTrue(all(session.lo<x['jd']<=session.hi for x in stream['events']))
        self.assertEqual(totals,{'NEW_MOON':74,'FULL_MOON':74})

if __name__=='__main__': unittest.main()
