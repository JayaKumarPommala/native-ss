"""Promote additive V8 chapter bindings while retaining certification gates."""
from pathlib import Path
from collections import Counter
import json,sys
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parents[1]/'optimized'))
from ss_accuracy.ss_v8 import OPERATORS,PROFILE,GROUPS
from accuracy05_text_audit import read,write
rows=read('MASTER_FORMULA_LEDGER.csv')
verses={r['verse_id']:r for r in read('MASTER_VERSE_LEDGER.csv')}
validation=read('FORMULA_VALIDATION_08.csv')
chapters={r['chapter']:r for r in read('CHAPTER_VALIDATION_08.csv')}
queue={r['verse_id'] for r in read('TEXT_REVIEW_QUEUE_08.csv')}
audit=[]
for f in rows:
    fid=f['formula_id']
    assert fid in GROUPS
    g=GROUPS[fid]
    assert set(map(str,g['chapters']))==set(f['chapters'].split(';'))
    assert all(n in OPERATORS for n in g['operations'])
    assert len([r for r in validation if r['formula_id']==fid and r['status']=='PASS'])==len(g['chapters'])
    f.setdefault('accuracy08_prior_binding',f['executable_binding'])
    f.setdefault('accuracy08_prior_test',f['fresh_test_scope'])
    f.setdefault('accuracy08_prior_scope',f['present_scope'])
    f['executable_binding']=';'.join(PROFILE+':'+n for n in g['operations'])
    f['fresh_test_scope']='test_ss_accuracy08.Accuracy08.test_every_group_all_chapters'
    f['accuracy08_case_scope']='SOURCE_DEFINED_DECLARED_INPUT_FIXTURE_PASS'
    f['accuracy08_linked_readings']=json.dumps(dict(Counter(verses[x]['accuracy08_decision'] for x in f['verse_ids'].split(';') if x in verses)),sort_keys=True)
    f['accuracy08_linked_open_readings']=';'.join(x for x in f['verse_ids'].split(';') if x in queue)
    f['accuracy08_observational_certification']='OPEN_NOT_INDEPENDENTLY_OBSERVED'
    if fid=='F.solar_eclipse':
        f['accuracy08_added_source_procedure']='V.7–17 constant true bhukti, signed dṛkkṣepa and linear reference longitude; V.13 latitude refinement and V.14–17 longitude correction.'
        f['accuracy08_remaining_gate']='Declared observer and rate geometry; witness-dependent input, other event branches and independent observations not certified.'
    else:
        f['accuracy08_added_source_procedure']='V7 operation identities retained.'
        f['accuracy08_remaining_gate']=f['next_gate']
    audit.append({k:f[k] for k in ('formula_id','verse_ids','chapters','present_scope','executable_binding','fresh_test_scope','accuracy08_prior_binding','accuracy08_case_scope','accuracy08_added_source_procedure','accuracy08_linked_readings','accuracy08_linked_open_readings','accuracy08_remaining_gate','accuracy08_observational_certification','closure')})
assert len(rows)==125
write('MASTER_FORMULA_LEDGER.csv',rows);write('SS_ONLY_BINDING_AUDIT_08.csv',audit)
chs=read('CHAPTER_STATUS.csv')
for c in chs:
    ch=c['chapter'];fs=[f for f in rows if ch in f['chapters'].split(';')];vs=[v for v in verses.values() if v['chapter']==ch]
    c['accuracy08_computational_scope']=json.dumps(dict(Counter(f['present_scope'] for f in fs)),sort_keys=True)
    c['accuracy08_verse_decisions']=json.dumps(dict(Counter(v['accuracy08_decision'] for v in vs)),sort_keys=True)
    c['accuracy08_formula_groups_verified']=chapters[ch]['source_fixture_passes']
    c['accuracy08_open_edition_readings']=chapters[ch]['edition_open']
    c['accuracy08_observation_certification']='NO'
write('CHAPTER_STATUS.csv',chs)
summary=json.loads((ROOT/'LEDGER_SUMMARY.json').read_text())
summary.update(source_v8_profile=PROFILE,source_v8_operations=len(OPERATORS),
    source_v8_formula_groups=125,source_v8_chapters=14,
    source_v8_text=json.loads((ROOT/'TEXT_ADJUDICATION_SUMMARY_08.json').read_text()),
    source_v8_validation=json.loads((ROOT/'CHAPTER_VALIDATION_SUMMARY_08.json').read_text()),
    note='All 125 formula groups executable through 14 chapter routes; source-defined fixtures passed. 89 open V7 readings reviewed, 12 edition-scoped resolutions, 77 open. No critical textual or independent observational certification.')
(ROOT/'LEDGER_SUMMARY.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n')
print(PROFILE,len(OPERATORS),len(rows))
