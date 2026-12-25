"""Promote only source-defined procedures; retain earlier profiles and gates."""
from pathlib import Path
from collections import Counter
import json,sys
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parents[1]/'optimized'))
from ss_accuracy.ss_v7 import OPERATORS,PROFILE
from accuracy05_text_audit import read,write
P='DECLARED_PROCEDURE';T='TEXTUAL_CONSTRUCTION'
NEW={
'armillary':('armillary_assembly armillary_construction armillary_layout','XIII.3–18; Raṅganātha Hall print ad XIII.4–18','Nominal radius and circumference, unique zodiac parallels, native stellar circles, declared axis and node geometry; westward rotation 6 degrees per sidereal nāḍī.','Physical drive dimensions, individual missing declinations and axis projections are unspecified; no physical instrument accuracy or self-motion certified.','PHYSICAL_MECHANISM_OPEN'),
'clocks':('clock_instrument_model kapalaka_calibration clock_register water_clock','I.11–12; XIII.19–24; Raṅganātha Hall print ad XIII.21,23','Nominal copper bowl dimensions, mass and pin recipe, 60 pala water, explicit sidereal calibration, exact count and clay-marker register.','Actual orifice and fluid-flow calibration, sand and release mechanism unspecified; no physical instrument accuracy certified.','PHYSICAL_MECHANISM_OPEN'),
'motion_class':('motion_classification motion_from_samples paramesvara_motion_context motion_taxonomy station_rule','II.12–14; Kamalākara Sauravāsanā ad II.12–14; Parameśvara ad II.13','Eight classes using signed motion, change of speed and comparison to mean; separately declared Parameśvara retrograde-arc context.','Extremum and transition ambiguity, Parameśvara low-motion cutoff, and actual instantaneous/observational accuracy not inferred.','SOURCE_BOUNDARY_OPEN'),
}
rows=read('MASTER_FORMULA_LEDGER.csv');verses={r['verse_id']:r for r in read('MASTER_VERSE_LEDGER.csv')}
audit=[];gaps=[]
for f in rows:
    name=f['formula_id'][2:]
    prior=f.get('accuracy07_prior_scope',f['present_scope'])
    oldtest=f.get('accuracy07_prior_test',f['fresh_test_scope'])
    if name in NEW:
        ops,locus,done,gate,limit=NEW[name];assert prior==T
        names=ops.split();status=P;test='test_ss_accuracy07.Accuracy07.test_'+name
        gaps.append(dict(formula_id=f['formula_id'],verse_ids=f['verse_ids'],source_locus=locus,scope=status,
          completed_source_defined_part=done,remaining_source_gate=gate,remaining_limit_kind=limit,operation_names=ops,test=test))
        f['next_gate']=gate
    else:
        assert prior!=T
        names=[x.split(':')[-1] for x in f['executable_binding'].split(';')]
        status=prior;test=oldtest;done='Inherited V6 behavior unchanged.';gate=f['accuracy06_remaining_gate'];limit='INHERITED_GATE'
    assert all(n in OPERATORS for n in names),(name,names)
    f.update(accuracy07_prior_scope=prior,accuracy07_prior_test=oldtest,present_scope=status,
        executable_binding=';'.join(PROFILE+':'+n for n in names),fresh_test_scope=test,
        accuracy07_completed_source_defined_part=done,accuracy07_remaining_gate=gate,accuracy07_limit_kind=limit,
        accuracy07_linked_readings=json.dumps(dict(Counter(verses[x]['accuracy07_decision'] for x in f['verse_ids'].split(';') if x in verses)),sort_keys=True))
    audit.append({k:f[k] for k in ('formula_id','verse_ids','accuracy07_prior_scope','present_scope','executable_binding','fresh_test_scope','accuracy07_completed_source_defined_part','accuracy07_remaining_gate','accuracy07_limit_kind','accuracy07_linked_readings','closure')})
assert len(rows)==125 and len(gaps)==3
for n,r in [('MASTER_FORMULA_LEDGER.csv',rows),('SOURCE_GAP_RESOLUTION_07.csv',gaps),('SS_ONLY_BINDING_AUDIT_07.csv',audit)]:write(n,r)
summary=json.loads((ROOT/'LEDGER_SUMMARY.json').read_text())
summary.update(formula_scope=dict(Counter(r['present_scope'] for r in rows)),source_v7_profile=PROFILE,
    source_v7_operations=len(OPERATORS),source_v7_formula_groups_reviewed=len(gaps),source_v7_new_declared_procedures=3,
    source_v7_remaining_textual_construction_only=0,source_v7_physical_mechanisms_open=2,source_v7_motion_boundary_open=1,
    source_v7_certification_complete=0,source_v7_text=json.loads((ROOT/'TEXT_ADJUDICATION_SUMMARY_07.json').read_text()),
    note='125 executable groups; all three remaining source-defined procedures implemented, with physical and boundary gates retained. All 204 V6 open readings re-collated; 115 edition-scoped decisions, 89 open. No critical or independent astronomical certification.')
(ROOT/'LEDGER_SUMMARY.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n')
chs=read('CHAPTER_STATUS.csv')
for c in chs:
    ch=c['chapter'];fs=[f for f in rows if ch in f['chapters'].split(';')];vs=[v for v in verses.values() if v['chapter']==ch]
    c['accuracy07_computational_scope']=json.dumps(dict(Counter(f['present_scope'] for f in fs)),sort_keys=True)
    c['accuracy07_verse_decisions']=json.dumps(dict(Counter(v['accuracy07_decision'] for v in vs)),sort_keys=True)
    c['formula_groups_exact_declared_arithmetic']=sum(f['present_scope']=='EXACT_DECLARED_ARITHMETIC' for f in fs)
    c['formula_groups_partial_binding']=sum(f['present_scope']==T for f in fs)
write('CHAPTER_STATUS.csv',chs)
print(summary['formula_scope'],len(OPERATORS))
