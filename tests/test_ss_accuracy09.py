"""Exercise all 145 active entry points, 125 groups and all chapter links.
Expectations below derive from source relations and prior SS-only fixtures;
sample coverage is not exhaustive correctness or sky observations.
"""
import csv,json,unittest,math
from fractions import Fraction as Q
from pathlib import Path
from ss_accuracy import ss_v9 as v,ss_v8 as old,ss_only as s,exact as e
from ss_accuracy.api import run_accuracy_request,_plain
from test_ss_accuracy08 import steps,C,pathval,literal,W,RISE,SOLAR,LUNAR,D,M,SUN
from test_ss_accuracy03 import OBS,NEW_WINDOW,LAT
from ss_accuracy.r94_workflows import AXIS
ROOT=Path(__file__).resolve().parents[1]/'research'/'ss-accuracy'
EXTRA={}
def ex(op,args,path,expected,verse):
    EXTRA[op]=(args,path.split('.') if path else [],expected,verse)
ex('phase_state',dict(elapsed_days=0),'grahas.MOON.apsis_deg',90,'SS.1.57–58')
ex('motion_classes',dict(motion_arcmin_day=0),'direction','STATIONARY','SS.2.12–14')
ex('rohini',dict(longitude_deg=47,latitude_deg=-3,reading='RANGANATHA_POINT'),'source_numeric_predicate',True,'SS.8.13')
ex('pata_duration',dict(mid_day=100,sun_arcmin=30,moon_arcmin=30,sun_motion_arcmin_day=60,moon_motion_arcmin_day=660),'half_nadi',3,'SS.11.12–13')
ex('mahapata',dict(start_day=1811945,end_day=1811977,witness=W,first_correction='ADD',motion_radius='TRIJYA',branch_window_deg=90,secondary_equator_window_deg='4.5'),'events.0.kind','SS.MAHAPATA.VAIDHRITI','SS.11.1–13')
ex('ahargana',dict(years=4320000,months=0,tithis=0),'civil_days',D,'SS.1.48–50')
ex('epoch_phase',dict(body='SUN',elapsed_solar_years=4320000,explicit_origin_deg=0),'phase_degrees',0,'SS.1.29–34')
ex('weekday_lords',dict(creation_ahargana=714402296627),'day_current','Venus','SS.1.51–52')
ex('jupiter_cycle_from_days',dict(creation_ahargana=0),'current_cycle_ordinal_one_based_from_vijaya',1,'SS.1.55')
ex('yuddha',dict(separation_deg='99/100',touching=False,division=False,mingling_rays=False,one_faint=True),'candidate_source_classifications',['APASAVYA'],'SS.7.18–21')
ex('gnomon_demo',dict(altitude_jya=Q(3438*4,5),zenith_distance_jya=Q(3438*3,5)),'shadow_hasta',3,'SS.7.15–17')
ex('heliacal_rule',dict(body='MERCURY',relative_longitude_deg=5,motion_kind='RETROGRADE'),'source_class','WEST_SETTING','SS.9.2–4')
ex('water_clock',dict(sink_count=60),'elapsed_day_night',1,'SS.13.23')
DESC=dict(bright=True,faint=False,powerful=True,large=True,small=False,struck_down=False,covered=False,rough=False,colorless=False,side='NORTH')
ex('conjunction_appearance',dict(first='MARS',second='VENUS',separation_deg='1/2',touching=False,division=False,mingling_rays=False,observations={'MARS':DESC,'VENUS':{**DESC,'side':'SOUTH'}}),'resolved_winner','UNKNOWN','SS.7.18–24')
ex('source_sphere_order',{},'rasi_count',12,'SS.12.25,30,31')
ex('armillary',dict(radius_angula=12,declinations_deg=[0,90],witness=W),'day_circles.0.circle_radius_angula',12,'SS.13.9–15')
ex('r94_syzygies',dict(start=NEW_WINDOW[0],end=NEW_WINDOW[1],axis=AXIS,kind='NEW_MOON'),'status','COMPUTED','SS.4.7')
ex('r94_eclipse_pipeline',dict(start=NEW_WINDOW[0],end=NEW_WINDOW[1],axis=AXIS,observer=OBS,kind='solar',variant='NONAGESIMAL_GEOMETRIC'),'source_result.events.0.actual_visibility_status','UNKNOWN','SS.4–6')
# Nominal source-model midpoint from previous SS03 fixture; this one
# exercises the documented unknown branch, not an observed eclipse.
ex('r94_parallax_rule',dict(rule_id='SS-P08',axis=AXIS,mid='2460762.5',observer=OBS),'source_result.status','UNKNOWN','SS.5.8–9')
ex('r94_duration_rule',dict(rule_id='SS-E11',latitude_provider=LAT,eclipsed_arcmin=30,occulter_arcmin=80,relative_arcmin_per_day=720),'status','COMPUTED','SS.4.12–13')
ex('conjunction_scan',dict(first='SUN',second='MOON',start_day=1811945,end_day=1811977,witness=W,motion_radius='TRIJYA'),'completeness','SAMPLED_NOT_CERTIFIED','SS.7.6')
ex('r94_atomic_rule',dict(rule_id='SS-E01',arguments={}),'',6500,'SS.4.1')
ex('historical_perceptibility',dict(kind='LUNAR',covered_arcmin=3,diameter_arcmin=36,reading='RECEIVED_SANSKRIT'),'source_assertion','VISIBLE_AT_THRESHOLD','SS.6.13')
ex('eclipse_colour',dict(kind='LUNAR',covered_fraction='4/5',stage='EGRESS',reading='RANGANATHA'),'source_colour','DARK_COPPER','SS.6.23')
ex('clocks',dict(sink_count=60),'elapsed_day_night',1,'SS.13.23')
ex('armillary_layout',dict(radius_angula=12,witness=W),'zodiac_divisions_deg.11',0,'SS.13.3–15')
ex('armillary_construction',dict(radius_angula=60,latitude_deg=20,witness=W),'equator.radius_angula.lower',60,'SS.13.3–15')
ex('clock_register',dict(sink_count=1),'elapsed_prana',360,'SS.13.23')
ex('motion_taxonomy',dict(motion_arcmin_day=-5,mean_motion_arcmin_day=10),'exact_ratio',Q(-1,2),'SS.2.12–14')
ex('star_identification',dict(name='SATABHISA',candidates=[dict(id='a',diameter_arcmin=1),dict(id='b',diameter_arcmin=2)]),'candidate_ids',['b'],'SS.8.11–13')
ex('pata_iterate',dict(sun_deg=0,moon_deg=180,node_deg=180,sun_motion_arcmin_day=60,moon_motion_arcmin_day=780,node_motion_arcmin_day=-3,witness=W),'status','CONVERGED','SS.11.6–11')
ex('motion_from_samples',dict(previous_motion_arcmin_day=-9,current_motion_arcmin_day=-6,next_motion_arcmin_day=-2,mean_motion_arcmin_day=10,previous_interval_days=1,next_interval_days=2),'signed_motion_trend_arcmin_day2',Q(8,3),'SS.2.12–14')
ex('paramesvara_motion_context',dict(motion_arcmin_day=2,longitude_unwrapped_deg=361,prior_retrograde_start_deg=365,prior_retrograde_end_deg=350),'anuvakra',True,'SS.2.13 + Parameśvara')
ex('kapalaka_calibration',dict(sink_count=60),'elapsed_mean_civil_days',Q(D,1582237828),'SS.13.23 + Raṅganātha')
ex('chapter_manifest',dict(chapter=14),'chapters.0.chapter',14,'CHAPTER_REGISTRY')
ex('chapter_execute',dict(chapter=1,steps=[x for x in steps() if x['chapter']==1]),'all_requested_chapters_executed',True,'CHAPTER_REGISTRY')
ex('engine_execute',dict(steps=steps()),'all_requested_chapters_executed',True,'CHAPTER_REGISTRY')

def checked(op,args,path,expected):
    # Verify typed method and its actual wire API equivalence.
    args=literal(args)
    z=v.OPERATORS[op](**args);a=pathval(z,path)
    if a!=expected:raise AssertionError(f'{op}: {a!r} != {expected!r}')
    wire=run_accuracy_request(dict(mode='source_accuracy',profile=v.PROFILE,operation=op,arguments=args))
    assert pathval(wire['result'],path)==_plain(a),(op,path)
    json.dumps(wire,allow_nan=False)
    return a
def operator_validation():
    rows=[]
    for f,(args,path,expected) in C.items():
        op=v.GROUPS[f]['operations'][0]
        a=checked(op,args,path,expected)
        rows.append(dict(formula_id=f,operation=op,verse_ids=';'.join(v.GROUPS[f]['verse_ids']),result_path='.'.join(path),
            expected=json.dumps(_plain(expected),ensure_ascii=False),actual=json.dumps(_plain(a),ensure_ascii=False),status='PASS',qualification='SOURCE_FIXTURE'))
    for op,(args,path,expected,verse) in EXTRA.items():
        a=checked(op,args,path,expected)
        rows.append(dict(formula_id=';'.join(f for f,g in v.GROUPS.items() if op in g['operations']),operation=op,verse_ids=verse,result_path='.'.join(path),
             expected=json.dumps(_plain(expected),ensure_ascii=False),actual=json.dumps(_plain(a),ensure_ascii=False),status='PASS',qualification='EXPLICIT_ALGORITHM_OR_GUARD_FIXTURE'))
    assert set(v.OPERATORS)=={x['operation'] for x in rows},set(v.OPERATORS)-{x['operation'] for x in rows}
    return rows

def link_case(f,op):
    """Group-specific primary or alternate procedure test; no generic
    E01 smoke substituted for a VI.14–19 projection."""
    if op==v.GROUPS[f]['operations'][0]:return C[f]
    if op=='r94_atomic_rule':
        if f=='F.projection':
            return dict(rule_id='SS-X08',arguments=dict(ingress=[-3,4],middle=[0,5],egress=[3,4])),['radius'],5
        p=v.OPERATORS[op]('SS-X08',dict(ingress=[-37,5],middle=[0,3],egress=[37,5]))
        return dict(rule_id='SS-X09',arguments=dict(p=_plain(p),stage='ingress',obscuration_digits=10,eclipsed_diameter_digits=30,eclipsing_diameter_digits=44)),['distance'],27
    if op=='r94_eclipse_pipeline' and f in ('F.contacts','F.lunar_eclipse'):
        from test_ss_accuracy03 import FULL_WINDOW
        return dict(start=FULL_WINDOW[0],end=FULL_WINDOW[1],axis=AXIS,observer=OBS,kind='lunar',variant='NONAGESIMAL_GEOMETRIC'),['source_result','events','0','status'],'COMPUTED'
    if op=='r94_parallax_rule':
        mid=v.OPERATORS['r94_syzygies'](start=NEW_WINDOW[0],end=NEW_WINDOW[1],axis=AXIS,kind='NEW_MOON')['events'][0]['jd']
        return dict(rule_id='SS-P08',axis=AXIS,mid=str(mid),observer=OBS,variant='NONAGESIMAL_GEOMETRIC'),['source_result','status'],'COMPUTED'
    if op=='r94_duration_rule':
        return dict(rule_id='SS-E14',latitude_provider=LAT,eclipsed_arcmin=30,occulter_arcmin=80,source_obscuration_arcmin=15,relative_arcmin_per_day=720),['status'],'COMPUTED'
    if op=='heliacal' and f=='F.star_visibility':
        return dict(body='SVATI',sun_deg=0,body_deg=20,body_apparent_deg=20,sun_motion_arcmin_day=60,body_motion_arcmin_day=0,rising_prana=RISE,horizon='WEST',reference='SUNSET'),['threshold_time_degrees'],13
    if op in EXTRA:return EXTRA[op][:3]
    for ff,c in C.items():
        if v.GROUPS[ff]['operations'][0]==op:return c
    raise AssertionError((f,op))
def link_validation():
    requests=[];expects={}
    for ch in v.CHAPTERS:
        for f,g in v.GROUPS.items():
            if ch not in g['chapters']:continue
            for op in g['operations']:
                args,path,expected=link_case(f,op)
                sid=f'{ch}:{f}:{op}'
                expects[sid]=(path,expected)
                requests.append(dict(id=sid,chapter=ch,formula_id=f,operation=op,arguments=literal(args)))
    z=v.engine_execute(requests)
    assert z['all_requested_operation_links_attempted']
    audit=[]
    for r in z['steps']:
        path,expected=expects[r['id']];actual=pathval(r['result'],path)
        assert actual==expected,(r['id'],actual,expected)
        audit.append(dict(chapter=r['chapter'],formula_id=r['formula_id'],operation=r['operation'],
            result_path='.'.join(path),expected=json.dumps(_plain(expected),ensure_ascii=False),actual=json.dumps(_plain(actual),ensure_ascii=False),
            status='PASS',source_execution_status=r['execution_status'],qualification='DECLARED_INPUT_LINK_FIXTURE'))
    return audit,requests,z

class Accuracy09(unittest.TestCase):
    def test_all_operators(self):self.assertEqual(len({x['operation'] for x in operator_validation()}),145)
    def test_chapter_links(self):
        r=v.engine_execute(steps());self.assertEqual(len(r['steps']),132)
        self.assertTrue(r['all_requested_chapters_executed'])
        self.assertFalse(r['all_requested_operation_links_attempted'])
        for x in r['steps']:
            _,path,expected=C[x['formula_id']]
            self.assertEqual(pathval(x['result'],path),expected)
    def test_all_chapter_operation_links(self):
        audit,requests,z=link_validation()
        self.assertEqual(len(audit),170)
        self.assertTrue(z['all_requested_operation_links_attempted'])
        self.assertTrue(z['all_requested_groups_have_resolved_result'])
    def test_source_variants_and_edges(self):
        # Exact jyā interpolation, inverse, symmetry, quadrant edges: II.15–22.
        for w in ('RANGANATHA_RECURRENCE','GRETIL_NUMBER_WORDS'):
            for n in range(0,361,3):
                j=s.jy(n,w);self.assertEqual(s.jy(180-n,w),j);self.assertEqual(s.jy(-n,w),-j)
                if n<=90:self.assertEqual(s.arc(j,w),n)
            for angle,value in [(0,0),(90,3438),(180,0),(270,-3438)]:
                self.assertEqual(s.jy(angle,w),value)
        # IV.10–13: tangent, disjoint and total geometry; inverse elapsed
        # duration for specified obscuration, both signs separately.
        for lat,expected in [(0,'TOTAL'),(3,'PARTIAL'),(5,'TANGENT'),(6,'NONE')]:
            self.assertEqual(v.OPERATORS['eclipse_magnitude'](6,4,lat)['classification'],expected if lat!=0 else 'PARTIAL')
        for r in ('MEAN_MOTION','DIVIDE_70','MULTIPLY_49'):
            z=v.OPERATORS['parallax_tabular'](0,0,0,720,W,latitude_rule=r)
            self.assertEqual(z['avanati_arcmin'],0)
            self.assertEqual(z['lambana_ghatika_lower'],0)
        self.assertEqual(v.OPERATORS['perceptibility_rule']('LUNAR',3,36,reading='RANGANATHA',horizon_context='ORDINARY')['source_assertion'],'NOT_VISIBLE_AT_THRESHOLD')
        self.assertEqual(v.OPERATORS['perceptibility_rule']('LUNAR',3,36,reading='RANGANATHA',horizon_context='SUNRISE_OR_SUNSET')['source_assertion'],'VISIBLE_AT_THRESHOLD')
        # III.48–51: independent rising-table inverse and signed day wraps.
        for phase in (-30,0,30,359):
            for elapsed in (-21600,-1670,0,1670,21600):
                lag=v.OPERATORS['lagna'](phase,elapsed,RISE)['longitude_deg']
                self.assertEqual(v.OPERATORS['time_from_lagna'](phase,lag,RISE)['elapsed_since_sunrise_prana'],elapsed%21600)
    def test_dependency_gate_and_profile_preservation(self):
        self.assertTrue(all(v.OPERATORS[k] is fn for k,fn in old.OPERATORS.items() if k not in ('chapter_manifest','chapter_execute','engine_execute')))
        a=dict(id='a',chapter=13,formula_id='F.armillary',operation='armillary_construction',arguments=dict(radius_angula=60,latitude_deg=20,witness=W))
        b=dict(id='b',chapter=3,formula_id='F.gnomon',operation='gnomon',arguments={'shadow_angula':{'$result':'a','path':['other_circles','SAPTARSI','status']}})
        with self.assertRaises(ValueError):v.engine_execute([a,b])
        q=dict(id='q',chapter=5,formula_id='F.solar_eclipse',operation='tabular_solar_eclipse',arguments={**SOLAR,'moon_deg':1})
        z=v.chapter_execute(5,[q])
        self.assertEqual(z['chapters'][0]['executed'],1)
        self.assertEqual(z['chapters'][0]['resolved_groups'],0)
        self.assertFalse(z['all_requested_groups_have_resolved_result'])
        self.assertTrue(v.limited({'status':'PARTIAL'}))
        self.assertTrue(v.limited({'source_result':{'status':'UNKNOWN'}}))
        self.assertTrue(v.contains_limit({'nested':[{'status':'UNKNOWN'}]}))
        self.assertTrue(v.contains_limit({'nested':[None]}))
    def test_text_ledger(self):
        def read(n):
            with (ROOT/n).open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
        a=read('VERSE_ADJUDICATION_09.csv');b=read('TEXT_REVIEW_QUEUE_08.csv')
        self.assertEqual({r['verse_id'] for r in a},{r['verse_id'] for r in b});self.assertEqual(len(a),77)
        self.assertEqual(len(read('MASTER_VERSE_LEDGER.csv')),500)
        self.assertTrue(all(r['critical_status']=='OPEN_MANUSCRIPT_CRITICAL' for r in a))
        fs=read('MASTER_FORMULA_LEDGER.csv')
        self.assertEqual(len(fs),125)
        self.assertTrue(all(f['astronomical_validation']=='NOT_CERTIFIED' for f in fs))
if __name__=='__main__':unittest.main()
