import math
import random
import unittest
from ss_recovered import ss_source_projection_rules as p

class SSProjectionRules(unittest.TestCase):
    def test_x01_circles(self):
        z=p.circles(30,44);self.assertEqual((z['valana_radius'],z['aggregate_radius'],z['eclipsed_radius'],z['eclipsing_radius']),(49,37,15,22))
        with self.assertRaises(ValueError):p.circles(0,1)
        self.assertEqual(set(p.SOURCE_RULES),{'SS-X%02d'%i for i in range(1,12)})

    def test_x02_directions(self):
        for kind in p.KINDS:
            for phase in p.SIDES:
                sign=(1 if kind=='lunar' else -1)*(1 if phase=='ingress' else -1)
                for v in (-49,-20,0,20,49):
                    z=p.contact_directions(kind,phase,v)
                    self.assertEqual(z['axis_sign'],sign);self.assertEqual(z['signed_deflection_digit'],sign*v)
                    self.assertAlmostEqual(math.hypot(*z['outer_point']),49)
        with self.assertRaises(ValueError):p.contact_directions('solar','ingress',50)

    def test_x03_contact_tangency(self):
        rng=random.Random(922)
        for _ in range(1000):
            a=rng.uniform(.1,50);b=rng.uniform(.1,50);S=(a+b)/2
            v=rng.uniform(-49,49);beta=rng.uniform(-S,S)
            for kind in p.KINDS:
                for stage in p.SIDES:
                    z=p.contact_projection(kind,stage,v,beta,a,b);c=z['occulter_center'];q=z['eclipsed_limb_point']
                    self.assertAlmostEqual(math.hypot(*c),S,places=10)
                    self.assertAlmostEqual(math.hypot(*q),a/2,places=10)
                    self.assertAlmostEqual(math.dist(c,q),b/2,places=10)
                    self.assertAlmostEqual(z['signed_projected_latitude'],beta if kind=='solar' else -beta)
        self.assertEqual(p.contact_projection('lunar','egress',0,5,4,4)['status'],'UNKNOWN')
        self.assertTrue(p.contact_projection('lunar','egress',0,4,4,4)['grazing'])

    def test_x04_middle_direction(self):
        for v in (-23,23):
            for beta in (-2,2):
                for kind in p.KINDS:
                    z=p.middle_directions(kind,v,beta);same=(v*beta>0)
                    east=same if kind=='lunar' else not same
                    self.assertEqual(z['deflection_side'],'EAST' if east else 'WEST')
                    self.assertEqual(z['latitude_base'],'NORTH' if (beta>0)==(kind=='solar') else 'SOUTH')
        self.assertEqual(p.middle_directions('solar',10,0)['latitude_base'],'UNDETERMINED')
        self.assertEqual(p.middle_directions('solar',0,10)['deflection_side'],'ON_AXIS')

    def test_x05_overlap_area_and_linear(self):
        z=p.maximum_obscuration('solar',0,1,2,2)
        self.assertAlmostEqual(z['geometric_overlap_area_digits2'],2*math.pi/3-math.sqrt(3)/2)
        self.assertEqual(z['source_linear_obscuration_digits'],1)
        self.assertEqual(p.maximum_obscuration('lunar',45,-.5,2,4)['classification'],'TOTAL')
        self.assertEqual(p.maximum_obscuration('solar',0,0,4,2)['classification'],'SMALLER_DISK_CONTAINED')
        self.assertEqual(p.maximum_obscuration('lunar',0,5,2,4)['classification'],'NONE')

    def test_x06_viewpoint(self):
        z=p.reverse_hemisphere((3,-2),'WESTERN')
        self.assertEqual(z['point'],(-3,2))
        self.assertEqual(p.reverse_hemisphere(z['point'],'WESTERN')['point'],(3,-2))
        self.assertEqual(p.reverse_hemisphere((3,-2),'EASTERN')['point'],(3,-2))
        with self.assertRaises(ValueError):p.reverse_hemisphere((1,2),'UNKNOWN')

    def test_x07_sources_keep_disagreement(self):
        b=p.historical_threshold('lunar',2.5,30,variant='BURGESS')
        w=p.historical_threshold('lunar',2.5,30,variant='WILKINSON_COMMENTARY')
        self.assertEqual(b['historical_label'],'SOURCE_OBSERVABLE_AT_THRESHOLD')
        self.assertEqual(w['historical_label'],'SOURCE_NOT_OBSERVABLE_AT_OR_BELOW_THRESHOLD')
        for z in (b,w,p.historical_threshold('solar',3,32,variant='BURGESS')):
            self.assertEqual(z['actual_visibility_status'],'UNKNOWN')
        self.assertEqual(p.historical_threshold('solar',4,32,variant='BURGESS')['status'],'UNKNOWN')
        self.assertEqual(p.historical_threshold('lunar',1,30,variant='BURGESS')['status'],'UNKNOWN')

    def test_x08_circumcircle_and_degeneracy(self):
        a,b,c=(4,2),(0,0),(-4,2)
        for x,y,z in ((a,b,c),(c,b,a)):
            v=p.path(x,y,z);self.assertEqual(v['path_type'],'CIRCLE_ARC')
            self.assertAlmostEqual(v['radius'],5)
            self.assertAlmostEqual(v['center'][0],0);self.assertAlmostEqual(v['center'][1],5)
            for q in (x,y,z):self.assertAlmostEqual(math.dist(v['center'],q),5)
            self.assertAlmostEqual(v['middle_parameter'],.5)
        self.assertEqual(p.path((3,0),(0,0),(-3,0))['status'],'UNKNOWN')
        self.assertEqual(p.path((3,0),(0,0),(-3,0),collinear_fallback=True)['path_type'],'LINE_FALLBACK_NONLITERAL')
        self.assertEqual(p.path((3,0),(4,0),(-3,0),collinear_fallback=True)['status'],'UNKNOWN')
        self.assertEqual(p.path((3,0),(3,0),(-3,0),collinear_fallback=True)['status'],'UNKNOWN')

    def test_x09_circle_branch_and_magnitude(self):
        a,b,c=(4,2),(0,0),(-4,2);v=p.path(a,b,c)
        r,R=1,math.sqrt(20)-1
        for phase in p.SIDES:
            for d in (0,.5,2,math.sqrt(20)):
                z=p.specified_stage(v,phase,r+R-d,2*r,2*R)
                self.assertEqual(z['status'],'COMPUTED',z)
                q=z['occulter_center'];self.assertAlmostEqual(math.hypot(*q),d,places=10)
                self.assertAlmostEqual(math.dist(q,v['center']),v['radius'],places=10)
                self.assertTrue(q[0]>=-1e-10 if phase=='ingress' else q[0]<=1e-10)
        v=p.path((3,0),(0,0),(-3,0),collinear_fallback=True)
        self.assertEqual(p.specified_stage(v,'egress',1,2,4)['occulter_center'],(-2.,0.))
        self.assertEqual(p.specified_stage(p.path((0,1),(1,0),(0,-1)),'ingress',1,1,3)['status'],'UNKNOWN')

    def test_x10_internal_contact_tangent(self):
        v=p.path((4,2),(0,0),(-4,2));r,R=1,math.sqrt(20)-1
        z=p.internal_contacts(v,2*r,2*R);self.assertEqual(z['classification'],'TOTAL_DARKNESS_CONTACTS')
        for stage in ('immersion','emergence'):
            q=z[stage];self.assertAlmostEqual(math.hypot(*q['eclipsed_limb_point']),r)
            self.assertAlmostEqual(math.dist(q['occulter_center'],q['eclipsed_limb_point']),R)
        self.assertEqual(p.internal_contacts(v,4,2)['classification'],'NOT_TOTAL_POSSIBLE')
        self.assertEqual(p.internal_contacts(v,2,2)['status'],'UNKNOWN')

    def test_x11_colour_variants(self):
        q=lambda f,**k:p.historical_colour('lunar',f,**k)
        b=dict(variant='SANSKRIT_RELEASE');w=dict(variant='WILKINSON_THREE_QUARTERS')
        self.assertEqual(q(.25,stage='ingress',**b)['historical_colour'],'SMOKY')
        self.assertEqual(q(.8,stage='ingress',**b)['historical_colour'],'BLACK')
        self.assertEqual(q(.8,stage='ingress',**w)['historical_colour'],'DUSKY_COPPER')
        self.assertEqual(q(.25,stage='egress',**b)['historical_colour'],'DARK_COPPER')
        self.assertEqual(q(.5,stage='ingress',**b)['status'],'UNKNOWN')
        self.assertEqual(q(.75,**w)['historical_colour'],'BLACK')
        self.assertEqual(q(1,stage='egress',**b)['historical_colour'],'TAWNY')
        self.assertEqual(q(.8,**b)['status'],'UNKNOWN')
        self.assertEqual(q(.8,stage='egress',**b)['actual_colour_status'],'UNKNOWN')
        self.assertEqual(p.historical_colour('solar',.8,**w)['status'],'UNKNOWN')

    def test_end_to_end_projection(self):
        z=p.projection('lunar',2,4,ingress=(0,-1),middle=(0,-.5),egress=(0,-1),hemisphere='WESTERN')
        self.assertEqual(z['status'],'COMPUTED');self.assertEqual(z['path']['path_type'],'CIRCLE_ARC')
        self.assertEqual(z['middle']['classification'],'TOTAL')
        self.assertEqual(z['internal_contacts']['classification'],'TOTAL_DARKNESS_CONTACTS')
        self.assertEqual(z['display_centers']['middle'],(0.,-.5))
        self.assertEqual(z['actual_visibility_status'],'UNKNOWN')
        no=p.projection('solar',2,4,ingress=(0,0),middle=(0,0),egress=(0,0))
        self.assertEqual(no['status'],'PARTIAL')
        yes=p.projection('solar',2,4,ingress=(0,0),middle=(0,0),egress=(0,0),collinear_fallback=True)
        self.assertEqual(yes['path']['path_type'],'LINE_FALLBACK_NONLITERAL')

if __name__=='__main__':unittest.main(verbosity=2)
