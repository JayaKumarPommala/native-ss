"""Reproduce the V8 all-chapter source-defined fixture audit and request."""
from pathlib import Path
from collections import Counter
import sys,json
ROOT=Path(__file__).resolve().parent
REPO=ROOT.parents[1]
sys.path[:0]=[str(REPO/'optimized'),str(REPO/'tests')]
from ss_accuracy import ss_v8 as v
from ss_accuracy.api import _plain,run_accuracy_request
from test_ss_accuracy08 import C,pathval,steps
from accuracy05_text_audit import read,write

def run():
    fs=read('MASTER_FORMULA_LEDGER.csv')
    vs=read('MASTER_VERSE_LEDGER.csv')
    assert len(fs)==len(C)==125 and set(C)==set(v.GROUPS)
    request=dict(mode='source_accuracy',profile=v.PROFILE,operation='engine_execute',arguments=dict(steps=steps()))
    result=v.engine_execute(request['arguments']['steps'])
    assert result['all_requested_chapters_executed'] and result['executed_unique_groups']==125
    json.dumps(run_accuracy_request(request),allow_nan=False)
    formula={f['formula_id']:f for f in fs}
    audit=[]
    for r in result['steps']:
        f=formula[r['formula_id']]
        _,path,expected=C[f['formula_id']]
        actual=pathval(r['result'],path)
        assert actual==expected and r['execution_status']=='EXECUTED_DECLARED_OPERATION',r['id']
        ch=r['id'].split(':')[0]
        audit.append(dict(chapter=ch,formula_id=f['formula_id'],verse_ids=f['verse_ids'],operation=r['operation'],
            result_path='.'.join(path),expected=json.dumps(_plain(expected),ensure_ascii=False),
            actual=json.dumps(_plain(actual),ensure_ascii=False),status='PASS',
            scope='SOURCE_DEFINED_DECLARED_INPUT_FIXTURE',observational_certification='NOT_CERTIFIED'))
    queue=read('TEXT_REVIEW_QUEUE_08.csv')
    reviewed=read('VERSE_ADJUDICATION_08.csv')
    chs=read('CHAPTER_STATUS.csv')
    chapters=[]
    for c in chs:
        ch=c['chapter']
        groups=[f for f in fs if ch in f['chapters'].split(';')]
        passed=[r for r in audit if r['chapter']==ch]
        assert len(groups)==len(passed) and {f['formula_id'] for f in groups}=={r['formula_id'] for r in passed}
        reviewed_count=sum(r['chapter']==ch for r in reviewed)
        open_count=sum(r['chapter']==ch for r in queue)
        chapters.append(dict(chapter=ch,name=c['name_sanskrit'],verses=c['verses'],linked_groups=len(groups),
            source_fixture_passes=len(passed),reading_records_reviewed=reviewed_count,edition_resolved=reviewed_count-open_count,
            edition_open=open_count,independent_observation_certified='NO',critical_text_certified='NO'))
    summary=dict(profile=v.PROFILE,chapters=len(chapters),unique_formula_groups=len(C),
        chapter_group_fixture_passes=len(audit),chapter_group_fixture_failures=0,operations=len(v.OPERATORS),
        astronomical_observation_certified=0,critical_text_certified=0,
        qualification='One explicit expected result per formula group per linked chapter, not exhaustive domain correctness or independent astronomical observations.')
    write('FORMULA_VALIDATION_08.csv',audit);write('CHAPTER_VALIDATION_08.csv',chapters)
    (ROOT/'CHAPTER_VALIDATION_SUMMARY_08.json').write_text(json.dumps(summary,indent=2)+'\n')
    (REPO/'examples').mkdir(exist_ok=True)
    (REPO/'examples'/'ss_accuracy08_all_chapters.json').write_text(json.dumps(request,ensure_ascii=False,indent=2)+'\n')
    return summary
if __name__=='__main__':print(json.dumps(run(),indent=2))
