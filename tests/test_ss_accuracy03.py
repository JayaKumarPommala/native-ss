"""Precision gates against exact identities, historical example and archived models."""
import unittest,random,math,json
from fractions import Fraction as Q
from ss_accuracy import exact as e,epoch_rules as a,planet_rules as p,r94_workflows as r,context_rules as c
from ss_accuracy.api import run_accuracy_request
from ss_recovered import unve_native as u, ss_source_eclipse_rules as iv
from ss_recovered.api import _icre
from native_model import Native,MEAN0,AP0,NODE0,REV,D

W='ICRE_DECLARED'
AX='KALI_CIVIL_AHARGANA'
OBS={'latitude':0,'longitude':0,'model':'SS_NOMINAL'}
NEW_WINDOW=('2460762.5','2460766.5')
FULL_WINDOW=('2460731.5','2460771.5')
LAT={'model':'LINEAR_DAILY_MOTION','moon_deg':0,'node_deg':0,'moon_daily_deg':13,'node_daily_deg':-.05}
def wrap(a):return (a+180)%360-180
def call(op,**args):
    res=run_accuracy_request({'mode':'source_accuracy','profile':a.PROFILE,'operation':op,'arguments':args})
    json.dumps(res,allow_nan=False)
    return res['result']

class Accuracy03(unittest.TestCase):
    def test_epoch_anchors(self):
        x=a.epoch_anchors()
        self.assertEqual(x['krta_elapsed_civil_days'],713613337713)
        self.assertEqual(x['kali_elapsed_civil_days'],714402296627)
        self.assertEqual(x['krta_to_kali_elapsed_days'],e.CIVIL//2)
        self.assertEqual(x['krta_phases_deg']['MOON_APOGEE'],270)
        self.assertEqual(x['kali_phases_deg']['MOON_APOGEE'],90)
        for ph in ('krta_phases_deg','kali_phases_deg'):
            self.assertEqual(x[ph]['MOON_NODE'],180)
            self.assertTrue(all(x[ph][k]==0 for k in e.REV if k not in ('MOON_APOGEE','MOON_NODE')))
        ph=a.phase_state(0,AX)['grahas']
        for b in a.BODIES:
            self.assertEqual(float(ph[b]['mean_longitude_deg']),MEAN0[b.title()])
            self.assertEqual(float(ph[b]['apsis_deg']),AP0[b.title()])
            if b in a.PLANETS:self.assertEqual(float(ph[b]['node_deg']),NODE0[b.title()])
        self.assertEqual(x['nominal_icre_minus_r94_day'],Q(2273,10800))
    def test_historical_ahargana(self):
        z=a.ahargana_calendar(4960,9,7,year_origin='KALI_START',intercalation_adjustment=0)
        self.assertEqual([z[k] for k in ('solar_months','adhika_months_used','lunar_tithis','omitted_tithis','creation_ahargana','kali_ahargana')],
                         [23470619529,721384703,725760126967,11356018395,714404108572,1811945])
        self.assertEqual(z['lords']['day_current'],'Sun')
        self.assertEqual(a.weekday_lords(714402296627)['day_current'],'Venus')
        self.assertEqual(a.jupiter_cycle_from_days(z['creation_ahargana'])['current_cycle_ordinal_one_based_from_vijaya'],39)
        q=a.ahargana_calendar(4960,9,7,year_origin='KALI_START',intercalation_adjustment=1)
        self.assertEqual(q['lunar_tithis']-z['lunar_tithis'],30)
        self.assertIn(q['creation_ahargana']-z['creation_ahargana'],(29,30))
    def test_exact_phase_axes(self):
        n=Native();ss=_icre();rng=random.Random(510)
        for t in [0, Q(-1,10), Q(1,10),-e.CIVIL, e.CIVIL, Q(10**18,3)]+[Q(rng.randrange(-2000000,2000000),7) for _ in range(150)]:
            s=a.phase_state(t,AX)
            self.assertEqual(s['phases_deg'],a.phase_state(t+a.AXES[r.AXIS],r.AXIS)['phases_deg'])
            self.assertEqual(s['phases_deg'],a.phase_state(t+a.AXES['ICRE_DECLARED_JD_TT_APPROX'],'ICRE_DECLARED_JD_TT_APPROX')['phases_deg'])
            self.assertEqual((s['ketu_deg']-s['rahu_deg'])%360,180)
            if abs(t)>10**9:continue
            for b in a.BODIES:
                z=s['grahas'][b]
                self.assertLess(abs(wrap(float(z['mean_longitude_deg'])-n.mean(float(t),b.title()))),1e-7)
                self.assertLess(abs(wrap(float(z['apsis_deg'])-ss.apsis(b,float(t)))),1e-7)
    def test_tabular_stages(self):
        from native_model import Native
        n=Native();rng=random.Random(194)
        for t in [0,1811945,-1,1]+[rng.randrange(-2000000,2000000) for _ in range(70)]:
            for b in a.BODIES:
                z=p.planet_trace(t,AX,b,'V4_DECLARED',motion_radius='TRIJYA')
                self.assertLess(abs(wrap(float(z['true_longitude_deg'])-n.graha(t,b.title()))),1e-8)
                self.assertAlmostEqual(float(z['traditional_motion_arcmin_day']),z['icre_literal_motion_float64'].true_motion_arcmin_day,places=9)
                if b in a.PLANETS:
                    o=n.planet_stages(t,b.title());st=z['stages']
                    for k,expected in [('first_sighra',2*o['half_shighra']),('first_manda',2*o['half_manda']),('third_manda',o['full_manda']),('fourth_sighra',o['full_shighra'])]:
                        self.assertLess(abs(float(st[k]['equation_deg'])-expected),1e-8)
                    q=p.planet_trace(t,AX,b,'UNVE_R94_DECLARED',motion_radius='COSINE_FINAL_SIGHRA')
                    self.assertAlmostEqual(float(q['traditional_motion_arcmin_day']),q['icre_literal_motion_float64'].true_motion_arcmin_day,places=9)
                    # R94 standalone source with exactly the SAME mean inputs.
                    t0=q['mean_state'];L,C,A=(float(t0[k]) for k in ('mean_longitude_deg','sighrocca_deg','apsis_deg'))
                    lon,_=u.stages(L,C,A,u.P[b.title()],True)
                    self.assertLess(abs(wrap(float(q['true_longitude_deg'])-lon)),1e-9)
    def test_cardinal_geometry(self):
        for x in range(0,361,15):
            m=p.correction('SUN','MANDA',0,x,W)
            self.assertEqual(m['epicycle_deg'],14-Q(1,3)*abs(e.sine_sample(x,W)['normalized_sine']))
        for x in (0,180,360):
            self.assertEqual(p.correction('MARS','SIGHRA',0,x,W)['equation_deg'],0)
        for x,expect in ((90,1),(270,-1)):
            z=p.latitude_from_stage('MOON',x,0,W)
            self.assertEqual(z['latitude_arcmin'],270*expect)
            self.assertEqual(z['direction'],'NORTH' if expect>0 else 'SOUTH')
        self.assertEqual(p.declination(90,0,60,W)['source_true_declination_deg'],e.inverse_sine_jya(1397,W)['principal_arc_degrees']+1)
        self.assertEqual(p.latitude_from_stage('MERCURY',0,10,W,sighrocca_deg=95,manda_equation_deg=5,final_hypotenuse=3438)['latitude_arcmin'],120)
    def test_r94_callbacks(self):
        z=call('duration_rule',rule_id='SS-E11',latitude_provider=LAT,eclipsed_arcmin=30,occulter_arcmin=80,relative_arcmin_per_day=720)
        self.assertEqual(z['status'],'COMPUTED')
        f=call('duration_rule',rule_id='SS-E14',latitude_provider=LAT,eclipsed_arcmin=30,occulter_arcmin=80,source_obscuration_arcmin=15,relative_arcmin_per_day=720)
        self.assertEqual(f['status'],'COMPUTED')
        for side in ('first','last'):
            off=f[side]['offset_ghatika']
            beta=r.latitude_callback(LAT)(off)
            self.assertAlmostEqual(iv.obscuration_at_offset(30,80,beta,720,off)['source_obscuration_arcmin'],15,places=6)
        events=r.syzygies(*NEW_WINDOW,r.AXIS,'NEW_MOON')['events'];self.assertEqual(len(events),1)
        mid=str(events[0]['jd'])
        for rule in ('SS-P08','SS-P12','SS-P13'):
            out=call('parallax_rule',rule_id=rule,axis=r.AXIS,mid=mid,observer=OBS,variant='NONAGESIMAL_GEOMETRIC')['source_result']
            self.assertEqual(out['status'],'COMPUTED')
        self.assertEqual(call('parallax_rule',rule_id='SS-P08',axis=r.AXIS,mid='2460762.5',observer=OBS)['source_result']['status'],'UNKNOWN')
    def test_eclipse_pipeline(self):
        for k,w in [('solar',NEW_WINDOW),('lunar',FULL_WINDOW)]:
            result=call('eclipse_pipeline',start=w[0],end=w[1],axis=r.AXIS,observer=OBS,kind=k,variant='NONAGESIMAL_GEOMETRIC')['source_result']
            self.assertEqual(result['status'],'COMPUTED')
            self.assertEqual(len(result['events']),1)
            z=result['events'][0]
            self.assertEqual(z['status'],'COMPUTED')
            self.assertEqual(z['actual_visibility_status'],'UNKNOWN')
            self.assertEqual(z['actual_colour_status'],'UNKNOWN')
            # Same roots, reversed session ownership.
            kind='NEW_MOON' if k=='solar' else 'FULL_MOON'
            self.assertEqual(r.syzygies(*w,r.AXIS,kind)['events'],list(reversed(r.syzygies(*w[::-1],r.AXIS,kind)['events'])))
    def test_unlinked_context(self):
        self.assertEqual(call('source_sphere_order')['rasi_count'],12)
        self.assertEqual(call('source_sphere_order')['nakshatra_count'],27)
        x=dict(bright=True,faint=False,powerful=True,large=True,small=False,struck_down=False,covered=False,rough=False,colorless=False,side='NORTH')
        y={**x,'side':'SOUTH'}
        z=call('conjunction_appearance',first='MARS',second='VENUS',separation_deg='1/2',touching=False,division=False,mingling_rays=False,observations={'MARS':x,'VENUS':y})
        self.assertIn('SAMAGAMA',z['source_classification_candidates'])
        self.assertTrue(z['body_description_evidence']['VENUS']['usual_victor_textual_tendency'])
        self.assertEqual(z['resolved_winner'],'UNKNOWN')
        z=call('conjunction_appearance',first='MARS',second='VENUS',separation_deg=1,touching=False,division=False,mingling_rays=False,observations={'MARS':x,'VENUS':y})
        self.assertNotIn('SAMAGAMA',z['source_classification_candidates'])
    def test_api_and_invalid_context(self):
        samples={'epoch_anchors':{},'phase_state':{'value':0,'axis':AX},
            'ahargana_calendar':dict(years=0,months=0,tithis=0,year_origin='KALI_START',intercalation_adjustment=0),
            'weekday_lords':{'creation_ahargana':0},'jupiter_cycle_from_days':{'creation_ahargana':0},
            'correction':dict(body='SUN',kind='MANDA',position_deg=0,reference_deg=90,witness=W),
            'declination':dict(longitude_deg=90,ayanamsa_deg=0,latitude_arcmin=0,witness=W),
            'latitude_from_stage':dict(body='MOON',longitude_deg=90,node_deg=0,witness=W),
            'planet_trace':dict(value=0,axis=AX,body='MARS',witness=W,motion_radius='TRIJYA'),
            'syzygies':dict(start=NEW_WINDOW[0],end=NEW_WINDOW[1],axis=r.AXIS,kind='NEW_MOON')}
        for op,args in samples.items():self.assertTrue(call(op,**args))
        with self.assertRaises(ValueError):call('phase_state',value=1.1,axis=AX)
        with self.assertRaises(ValueError):call('syzygies',start=0,end=1,axis=AX,kind='NEW_MOON')
        with self.assertRaises(ValueError):call('duration_rule',rule_id='SS-E11',latitude_provider={'model':'bogus'})
        with self.assertRaises(ValueError):call('ahargana_calendar',years=0,months=0,tithis=0,year_origin='KALI_START',intercalation_adjustment=-1)

if __name__=='__main__':unittest.main()
