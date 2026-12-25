"""Promote V9 after successful fixture evidence; never close source gates."""
from pathlib import Path
from collections import Counter
import sys,json
ROOT=Path(__file__).resolve().parent;sys.path.insert(0,str(ROOT.parents[1]/'optimized'))
from ss_accuracy.ss_v9 import PROFILE,OPERATORS,GROUPS
from accuracy05_text_audit import read,write
fs=read('MASTER_FORMULA_LEDGER.csv');vs={r['verse_id']:r for r in read('MASTER_VERSE_LEDGER.csv')}
links=read('CHAPTER_OPERATION_VALIDATION_09.csv')
cv={c['chapter']:c for c in read('CHAPTER_VALIDATION_09.csv')};q={r['verse_id'] for r in read('TEXT_REVIEW_QUEUE_09.csv')}
audit=[]
for f in fs:
    fid=f['formula_id'];g=GROUPS[fid];expected={(str(c),op) for c in g['chapters'] for op in g['operations']}
    actual={(r['chapter'],r['operation']) for r in links if r['formula_id']==fid and r['status']=='PASS'}
    assert expected==actual
    f.setdefault('accuracy09_prior_binding',f['executable_binding']);f.setdefault('accuracy09_prior_test',f['fresh_test_scope'])
    f['executable_binding']=';'.join(PROFILE+':'+op for op in g['operations'])
    f['fresh_test_scope']='test_ss_accuracy09.Accuracy09.test_all_chapter_operation_links'
    f['accuracy09_operation_link_passes']=len(actual)
    f['accuracy09_open_text_refs']=';'.join(x for x in f['verse_ids'].split(';') if x in q)
    f['accuracy09_gate']='DECLARED_SOURCE_FIXTURES_PASS; CRITICAL_TEXT_AND_INDEPENDENT_OBSERVATION_OPEN'
    f['accuracy09_linked_readings']=json.dumps(dict(Counter(vs[x]['accuracy09_decision'] for x in f['verse_ids'].split(';') if x in vs)),sort_keys=True)
    audit.append({k:f[k] for k in ('formula_id','verse_ids','chapters','present_scope','executable_binding','accuracy09_prior_binding','fresh_test_scope','accuracy09_operation_link_passes','accuracy09_open_text_refs','accuracy09_linked_readings','accuracy09_gate','closure')})
write('MASTER_FORMULA_LEDGER.csv',fs);write('SS_ONLY_BINDING_AUDIT_09.csv',audit)
chs=read('CHAPTER_STATUS.csv')
for c in chs:
    ch=c['chapter'];r=cv[ch]
    c['accuracy09_verse_decisions']=json.dumps(dict(Counter(x['accuracy09_decision'] for x in vs.values() if x['chapter']==ch)),sort_keys=True)
    c['accuracy09_open_edition_readings']=r['open_readings']
    c['accuracy09_operation_links_passed']=r['checked_links']
    c['accuracy09_observation_certification']='NO'
write('CHAPTER_STATUS.csv',chs)
a=read('MASTER_ATOMIC_RULE_LEDGER.csv');by={r['rule_id']:r for r in read('ATOMIC_VALIDATION_09.csv')}
for r in a:
    b=by[r['rule_id']];r['accuracy09_fixture_test']=b['numerical_assertion_test'];r['accuracy09_dispatch']=b['wire_dispatch'];r['accuracy09_fixture_status']=b['status']
write('MASTER_ATOMIC_RULE_LEDGER.csv',a)
summary=json.loads((ROOT/'LEDGER_SUMMARY.json').read_text())
summary.update(source_v9_profile=PROFILE,source_v9_operations=len(OPERATORS),source_v9_text=json.loads((ROOT/'TEXT_ADJUDICATION_SUMMARY_09.json').read_text()),
    source_v9_validation=json.loads((ROOT/'CHAPTER_VALIDATION_SUMMARY_09.json').read_text()),
    note='125 executable groups, 145 operators, all 170 chapter/group/operator links pass declared fixtures; 40 atomic rules pass source-rule and route checks. 77 V8 open readings reviewed, one edition-level resolution, 76 open; critical and observational certification remain open.')
(ROOT/'LEDGER_SUMMARY.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n')
