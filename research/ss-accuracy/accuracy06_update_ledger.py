"""Advance source scope without changing historical formula descriptions."""
from pathlib import Path
from collections import Counter
import csv,json,sys
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parents[1]/'optimized'))
from ss_accuracy.ss_v6 import OPERATORS,PROFILE
from accuracy05_text_audit import read,write
# Explicit source locus, new operator, status, completed part, remaining gate.
P='DECLARED_PROCEDURE';T='TEXTUAL_CONSTRUCTION'
NEW={
'armillary':('armillary_construction armillary_layout',T,'XIII.3–15; Raṅganātha XIII.4,9–15','Scaled ring geometry, rational axis offsets, radial enclosures, zodiac, junction stars and supplied other circles.','Physical assembly parameters and unprovided star declinations; self-motion method withheld.'),
'clocks':('clock_register clocks water_clock',T,'XIII.16–24; Raṅganātha XIII.16–24','Instrument register, bottom-hole copper bowl, 60 sinks/day; exact nāḍī and prāṇa counts, III.37–39 shadow hour-angle reuse on clear day.','Vessel calibration, sand and self-moving mechanisms not specified; shadow alone does not determine time.'),
'eclipse_colour':('colour_rule',P,'VI.23; Raṅganātha VI.23','Received and commentary predicates incl. boundary, egress and totality.','Exactly half and physical colour are unspecified; alternate reading retained.'),
'gnomon_demo':('gnomon_construction gnomon_demo',P,'VII.15–17; Raṅganātha commentary on VII.15–17','Mirror reversal; 120-digit staffs with 24 buried, 96 exposed; scale shadow and signed separation, exact rays.','Observed shadow vectors and direction required; no silently merged observer tips.'),
'heliacal_rule':('heliacal_class heliacal',P,'IX.2–8; Raṅganātha IX.2–3','Relative motion event class incl. slow-direct case in commentary; received named branch preserved.','Slow-direct numerical threshold and physical visibility not supplied.'),
'motion_class':('motion_taxonomy station_rule',T,'II.12–14,53–55; Raṅganātha on II.12–14','Eight names and direct, retrograde, stationary, exact relative-rate ratio.','No numerical cutoffs for eight subclasses; no fitted or assumed boundaries.'),
'pata':('pata_linear pata_iterate pata_duration mahapata',P,'XI.6–15,19; Raṅganātha XI.8–11','All inverse/table knots and exact isolated signed declination equality roots in local constant-bhukti model; flat intervals and iterative trace.','Full time-varying nonlinear solver still sampled; branch windows explicitly declared, iteration can fail.'),
'perceptible':('perceptibility_rule',P,'VI.13; Raṅganātha VI.13','Distinct received and commentary thresholds; horizon condition included.','No universal inequalities or atmospheric visibility inferred.'),
'rohini_cart':('rohini_cart_rule',P,'VIII.13; Raṅganātha VIII.13','Ordinal-bin and point interpretation; strict commentary southern bound from catalogue.','Textual predicate only; no actual cart polygon.'),
'star_catalogue':('star_catalogue star_identification',P,'VIII.1–12,16–21; Raṅganātha VIII.16–19','28 polar junction stars, 7 extras, all descriptors; candidate ranking and ties, remainder group.','Śatabhiṣaj commentary omission and actual star IDs not resolved.'),
'star_visibility':('star_visibility_rule heliacal',P,'IX.12–18; Raṅganātha IX.18','Kālāṃśa thresholds plus six named exceptions, retaining explicit commentary context.','Interpretation of aṣṭākṣamāyām and actual atmospheric visibility not generalized.'),
'vyatipata':('pata_linear pata_iterate pata_duration mahapata',P,'XI.1–2,6–15,19; Raṅganātha XI.8–11','Exact local enumeration of signed equality, family selection, secondary branch and iterative correction; both families share solver.','Fixed-bhukti interval only; nonlinear and broader source adjudication remain open.'),
'yuddha':('yuddha_geometry',P,'VII.18–24; Raṅganātha on VII.18–19','Disc-contact half-sum and latitude gap; strict/inclusive degree, explicit rays, small/large visible discs.','Appearance and victor not derived numerically; ambiguous competing labels retained.'),
}
rows=read('MASTER_FORMULA_LEDGER.csv');verses={r['verse_id']:r for r in read('MASTER_VERSE_LEDGER.csv')}
audit=[];gaps=[]
for f in rows:
    name=f['formula_id'][2:];prior=f.get('accuracy06_prior_scope',f['present_scope'])
    assert prior==f['accuracy05_status']
    if name in NEW:
        ops,status,locus,done,gate=NEW[name]
        assert prior==T
        test='test_ss_accuracy06.Accuracy06.test_'+name
        names=ops.split()
        gaps.append(dict(formula_id=f['formula_id'],verse_ids=f['verse_ids'],source_locus=locus,scope=status,completed_source_defined_part=done,remaining_source_gate=gate,operation_names=ops,test=test))
    else:
        assert prior!=T
        status=prior;gate=f['accuracy05_gate'];done='Inherited V5 behavior unchanged.'
        test=f.get('accuracy06_prior_test',f['fresh_test_scope'])
        names=[x.split(':')[-1] for x in f['executable_binding'].split(';')]
    assert all(n in OPERATORS for n in names),(name,names)
    f['accuracy06_prior_scope']=prior
    f['accuracy06_prior_test']=f.get('accuracy06_prior_test',f['fresh_test_scope'])
    f['present_scope']=status
    f['executable_binding']=';'.join(PROFILE+':'+n for n in names)
    f['fresh_test_scope']=test
    f['accuracy06_completed_source_defined_part']=done
    f['accuracy06_remaining_gate']=gate
    if name in NEW:f['next_gate']=gate
    f['textual_formula_authentication']='EDITION_SCOPED; CRITICAL_INTERPRETATION_OPEN'
    f['accuracy06_linked_readings']=json.dumps(dict(Counter(verses[x]['accuracy06_decision'] for x in f['verse_ids'].split(';') if x in verses)),sort_keys=True)
    audit.append({k:f[k] for k in ('formula_id','verse_ids','accuracy06_prior_scope','present_scope','executable_binding','fresh_test_scope','accuracy06_completed_source_defined_part','accuracy06_remaining_gate','accuracy06_linked_readings','closure')})
assert len(rows)==125 and len(gaps)==13
write('MASTER_FORMULA_LEDGER.csv',rows);write('SOURCE_GAP_RESOLUTION_06.csv',gaps);write('SS_ONLY_BINDING_AUDIT_06.csv',audit)
summary=json.loads((ROOT/'LEDGER_SUMMARY.json').read_text())
summary.update(formula_scope=dict(Counter(r['present_scope'] for r in rows)),source_v6_profile=PROFILE,source_v6_operations=len(OPERATORS),
    source_v6_formula_groups_reviewed=len(gaps),source_v6_new_declared_procedures=sum(r['scope']==P for r in gaps),
    source_v6_textually_underdetermined_groups=sum(r['scope']==T for r in gaps),source_v6_certification_complete=0,
    source_v6_text=json.loads((ROOT/'TEXT_ADJUDICATION_SUMMARY_06.json').read_text()),
    note='All 125 groups bound; 13 remaining V5 textual groups refined, 3 textually underdetermined. 311 reading issues reviewed, not all resolved. No critical/observational certification.')
(ROOT/'LEDGER_SUMMARY.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n')
chs=read('CHAPTER_STATUS.csv')
for c in chs:
    ch=c['chapter'];fs=[f for f in rows if ch in f['chapters'].split(';')];vs=[v for v in verses.values() if v['chapter']==ch]
    c['accuracy06_computational_scope']=json.dumps(dict(Counter(f['present_scope'] for f in fs)),sort_keys=True)
    c['accuracy06_verse_decisions']=json.dumps(dict(Counter(v['accuracy06_decision'] for v in vs)),sort_keys=True)
    c['formula_groups_exact_declared_arithmetic']=sum(f['present_scope']=='EXACT_DECLARED_ARITHMETIC' for f in fs)
    c['formula_groups_partial_binding']=sum(f['present_scope']==T for f in fs)
write('CHAPTER_STATUS.csv',chs)
print(summary['formula_scope'],len(OPERATORS))
