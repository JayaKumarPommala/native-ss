"""Generate reproducible V9 precision evidence, with explicit scope gates."""
from pathlib import Path
from collections import Counter
import json,sys,io,unittest
ROOT=Path(__file__).resolve().parent;REPO=ROOT.parents[1]
sys.path[:0]=[str(REPO/'optimized'),str(REPO/'tests')]
from accuracy05_text_audit import read,write
from ss_accuracy import ss_v9 as v
from ss_accuracy.api import _plain,run_accuracy_request
from test_ss_accuracy09 import operator_validation,link_validation
from test_ss_accuracy import r94_fixtures
from test_ss_accuracy03 import LAT,NEW_WINDOW,OBS
from ss_accuracy.r94_workflows import AXIS
from test_recovered_eclipse import SourceEclipse92
from test_recovered_parallax import TestSourceRulesR92
from test_recovered_projection import SSProjectionRules
from test_ss_accuracy03 import Accuracy03
E=['test_e01_e02_mean_diameters','test_e01_e02_mean_diameters','test_e03_corrected','test_e04_projection_variants','test_e05_burgess_appendix_shadow',
   'test_e06_e07_phase_nodal_and_propagation','test_e06_e07_phase_nodal_and_propagation','test_e08_cause','test_e09_magnitude_and_tangencies','test_e10_half_duration_boundary',
   'test_e11_separate_latitude_iterations','test_e12_contacts_order','test_e13_obscuration','test_e14_inverse_asymmetric_and_solar_ratio','test_e15_valana','test_e16_projection_scale']
X=['test_x01_circles','test_x02_directions','test_x03_contact_tangency','test_x04_middle_direction','test_x05_overlap_area_and_linear','test_x06_viewpoint',
   'test_x07_sources_keep_disagreement','test_x08_circumcircle_and_degeneracy','test_x09_circle_branch_and_magnitude','test_x10_internal_contact_tangent','test_x11_colour_variants']
P=['test_registry_and_zero_conditions']*2+['test_source_scalar_parity']*5+['test_r94_callbacks']+['test_source_scalar_parity']*2+['test_initial_classification']+['test_r94_callbacks']*2
def atomic():
    fixtures=r94_fixtures();ledger=read('MASTER_ATOMIC_RULE_LEDGER.csv');out=[];done=set()
    mid=v.OPERATORS['r94_syzygies'](start=NEW_WINDOW[0],end=NEW_WINDOW[1],axis=AXIS,kind='NEW_MOON')['events'][0]['jd']
    for x in ledger:
        k=x['rule_id'];kind=k[3];i=int(k[4:])-1
        cls,name=(SourceEclipse92,E[i]) if kind=='E' else (SSProjectionRules,X[i]) if kind=='X' else (Accuracy03,P[i]) if P[i]=='test_r94_callbacks' else (TestSourceRulesR92,P[i])
        if (cls,name) not in done:
            res=unittest.TextTestRunner(stream=io.StringIO()).run(unittest.TestSuite([cls(name)]))
            assert res.wasSuccessful(),(cls,name,res.failures,res.errors)
            done.add((cls,name))
        op='r94_atomic_rule'
        if k in fixtures:args=dict(rule_id=k,arguments=_plain(fixtures[k]));z=v.OPERATORS[op](**args)
        elif k in ('SS-E11','SS-E14'):
            op='r94_duration_rule';args=dict(rule_id=k,latitude_provider=LAT,eclipsed_arcmin=30,occulter_arcmin=80,relative_arcmin_per_day=720)
            if k=='SS-E14':args['source_obscuration_arcmin']=15
            z=v.OPERATORS[op](**args);assert z['status']=='COMPUTED'
        else:
            assert k in ('SS-P08','SS-P12','SS-P13')
            op='r94_parallax_rule';args=dict(rule_id=k,axis=AXIS,mid=str(mid),observer=OBS,variant='NONAGESIMAL_GEOMETRIC')
            z=v.OPERATORS[op](**args);assert z['source_result']['status']=='COMPUTED'
        wire=run_accuracy_request(dict(mode='source_accuracy',profile=v.PROFILE,operation=op,arguments=args))
        assert wire['result']==_plain(z),(k,op)
        out.append(dict(rule_id=k,source_verse_range=x['source_verse_range'],operator=op,
            numerical_assertion_test=cls.__module__+'.'+cls.__name__+'.'+name,
            status='PASS',wire_dispatch='PASS',qualification='Existing SS source rule assertion + V9 route fixture; not critical source or astronomical certification'))
    assert len(out)==40 and len({x['rule_id'] for x in out})==40
    return out
def main():
    operations=operator_validation();links,requests,z=link_validation();atom=atomic()
    write('OPERATOR_VALIDATION_09.csv',operations);write('CHAPTER_OPERATION_VALIDATION_09.csv',links);write('ATOMIC_VALIDATION_09.csv',atom)
    prev=read('VERSE_ADJUDICATION_09.csv');notes=json.loads((ROOT/'READING_IMPACT_NOTES_09.json').read_text());assert set(notes)=={x['verse_id'] for x in prev}
    impact=[dict(verse_id=r['verse_id'],chapter=r['chapter'],topic=r['topic'],formula_ids=r['formula_ids'],edition_decision=r['decision'],interpretation_gate=notes[r['verse_id']],
         gate='NO_UNSUPPORTED_CHANGE',critical_status=r['critical_status']) for r in prev]
    write('READING_IMPACT_09.csv',impact)
    verse=read('MASTER_VERSE_LEDGER.csv');queue=read('TEXT_REVIEW_QUEUE_09.csv');rows=[]
    for ch in z['chapters']:
        n=str(ch['chapter']);r=[x for x in links if x['chapter']==int(n)]
        assert len(r)==ch['operation_links']
        rows.append(dict(chapter=n,name=v.CHAPTERS[int(n)],verses=sum(x['chapter']==n for x in verse),formula_groups=ch['formula_groups'],
            operation_links=len(r),checked_links=sum(x['status']=='PASS' for x in r),resolved_links=ch['resolved_operation_links'],
            reviewed_readings=sum(x['chapter']==n for x in prev),open_readings=sum(x['chapter']==n for x in queue),critical_certified='NO',observational_certified='NO'))
    write('CHAPTER_VALIDATION_09.csv',rows)
    summary=dict(profile=v.PROFILE,chapters=len(rows),formula_groups=len(v.GROUPS),api_operators=len({x['operation'] for x in operations}),
        operator_fixture_assertions=len(operations),chapter_operation_links=len(links),chapter_operation_link_passes=sum(x['status']=='PASS' for x in links),
        resolved_operation_links=sum(x['resolved_links'] for x in rows),atomic_rules=len(atom),atomic_rule_fixture_passes=sum(x['status']=='PASS' for x in atom),
        all_group_fixtures_pass=True,critical_certified=0,observational_certified=0,
        qualification='Declared-input fixtures with explicit expected results plus retained source-rule assertions. Not exhaustive input-domain proof, independent observation, or critical textual authentication.')
    (ROOT/'CHAPTER_VALIDATION_SUMMARY_09.json').write_text(json.dumps(summary,indent=2)+'\n')
    (REPO/'examples'/'ss_accuracy09_all_operations.json').write_text(json.dumps(dict(mode='source_accuracy',profile=v.PROFILE,operation='engine_execute',arguments=dict(steps=requests)),ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(summary,indent=2))
if __name__=='__main__':main()
