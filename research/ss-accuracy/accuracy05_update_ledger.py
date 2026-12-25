"""SS-only master ledger updater; retains original source statements as archival."""
from pathlib import Path
from collections import Counter
import csv,json,sys
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parents[1]/'optimized'))
from ss_accuracy.ss_v5 import OPERATORS,PROFILE
def read(n):
    with (ROOT/n).open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def write(n,rows):
    with (ROOT/n).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
# Each entry records the actual V5 procedure and the remaining source/algorithm gate.
# Empty gate means declared-input computation covered, not critical certification.
NEW={
'armillary':('armillary_layout','TEXTUAL_CONSTRUCTION','Physical assembly and withheld mechanism not given.'),
'ayana_season':('ayana_season','DECLARED_PROCEDURE',''),
'cities':('cities','DECLARED_PROCEDURE',''),
'clocks':('clocks','TEXTUAL_CONSTRUCTION','Device calibration and withheld self-motion mechanism not specified.'),
'conjunction':('conjunction conjunction_scan','DECLARED_PROCEDURE',''),
'contacts':('tabular_lunar_eclipse r94_eclipse_pipeline','DECLARED_PROCEDURE',''),
'correction_sequence':('planet_state','DECLARED_PROCEDURE',''),
'crescent':('crescent moon_bright','DECLARED_PROCEDURE',''),
'digits':('projection_digits','EXACT_DECLARED_ARITHMETIC',''),
'directions':('directions','EXACT_DECLARED_ARITHMETIC',''),
'eclipse_colour':('eclipse_colour','TEXTUAL_CONSTRUCTION','VI.23 alternatives and unspecified boundary; physical colour not source-defined.'),
'eclipse_condition':('tabular_lunar_eclipse r94_syzygies','DECLARED_PROCEDURE',''),
'eclipse_magnitude':('eclipse_magnitude','EXACT_DECLARED_ARITHMETIC',''),
'gnomon':('gnomon','DECLARED_PROCEDURE',''),
'gnomon_demo':('gnomon_demo','TEXTUAL_CONSTRUCTION','VII.15–17 mirror and two-gnomon placement remain partial.'),
'grasa_at':('eclipse_at_offset','DECLARED_PROCEDURE',''),
'half_duration':('eclipse_half_duration tabular_lunar_eclipse','DECLARED_PROCEDURE',''),
'heliacal_days':('heliacal','DECLARED_PROCEDURE',''),
'heliacal_kalamsa':('heliacal','DECLARED_PROCEDURE',''),
'heliacal_rule':('heliacal','TEXTUAL_CONSTRUCTION','Intermediate speed class not given; no invented threshold.'),
'horn':('horn','DECLARED_PROCEDURE',''),
'jupiter_year':('jupiter_heliacal_year','DECLARED_PROCEDURE',''),
'kalamsa':('heliacal','DECLARED_PROCEDURE',''),
'lambana':('parallax_tabular r94_parallax_rule','DECLARED_PROCEDURE',''),
'latitude_from_shadow':('latitude_from_shadow','DECLARED_PROCEDURE',''),
'lunar_eclipse':('tabular_lunar_eclipse r94_eclipse_pipeline','DECLARED_PROCEDURE',''),
'mean_from_true':('mean_from_true','DECLARED_PROCEDURE',''),
'meeting_kind':('meeting_kind','EXACT_DECLARED_ARITHMETIC',''),
'moon_rise_set':('moon_rise_set','DECLARED_PROCEDURE',''),
'motion_class':('motion_classes station_rule','TEXTUAL_CONSTRUCTION','Eight names given; no quantitative subclass boundaries authenticated.'),
'nati':('parallax_tabular','EXACT_DECLARED_ARITHMETIC',''),
'noon_shadow':('noon_shadow','DECLARED_PROCEDURE',''),
'overhead_sun':('overhead_sun','EXACT_DECLARED_ARITHMETIC',''),
'parallax_full':('parallax_tabular r94_parallax_rule','DECLARED_PROCEDURE',''),
'pata':('pata_duration mahapata','TEXTUAL_CONSTRUCTION','Sampled root model; exhaustive branches and convergence not established.'),
'perceptible':('historical_perceptibility','TEXTUAL_CONSTRUCTION','Conflicting Sanskrit and Raṅganātha threshold reading; physical visibility unknown.'),
'phase_on_path':('projection_path r94_atomic_rule','DECLARED_PROCEDURE',''),
'polar_day':('polar_day','DECLARED_PROCEDURE',''),
'projection':('projection_path r94_atomic_rule','DECLARED_PROCEDURE',''),
'rohini_cart':('rohini','TEXTUAL_CONSTRUCTION','XVII-degree point vs ordinal bin and southern boundary; physical intersection unknown.'),
'shadow_from_altitude':('shadow_from_altitude','DECLARED_PROCEDURE',''),
'shadow_tip':('shadow_tip','DECLARED_PROCEDURE',''),
'sighra':('correction planet_state','DECLARED_PROCEDURE',''),
'solar_eclipse':('r94_eclipse_pipeline','DECLARED_PROCEDURE',''),
'star_catalogue':('star_catalogue','TEXTUAL_CONSTRUCTION','Text gives remainder group; commentary excerpt omits explicit Śatabhiṣaj description; no modern identification.'),
'star_conjunction':('star_conjunction','DECLARED_PROCEDURE',''),
'star_visibility':('heliacal','TEXTUAL_CONSTRUCTION','IX.18 never-lost statement vs threshold; not atmospheric visibility.'),
'sun_from_shadow':('sun_from_shadow','DECLARED_PROCEDURE',''),
'time_for_grasa':('time_for_grasa r94_duration_rule','DECLARED_PROCEDURE',''),
'true_motion':('planet_state','DECLARED_PROCEDURE',''),
'valana':('valana_tabular','DECLARED_PROCEDURE',''),
'vyatipata':('mahapata pata_duration','TEXTUAL_CONSTRUCTION','Sampled candidates; no exhaustive all-epoch event guarantee.'),
'yuddha':('yuddha conjunction_appearance','TEXTUAL_CONSTRUCTION','Qualitative appearance inputs; no numerical photometric predicate in SS.')}
rows=read('MASTER_FORMULA_LEDGER.csv');audit=[];verses={r['verse_id']:r for r in read('MASTER_VERSE_LEDGER.csv')}
assert len(NEW)==53
for f in rows:
    short=f['formula_id'][2:]
    prior=f.get('accuracy05_prior_scope',f['present_scope'])
    binding=f['accuracy04_ss_only_binding']
    # Remove retired route identifiers and comparison evidence rather than
    # rewriting the previous claims to imply their continued availability.
    for k in ('accuracy04_archived_binding','other_recovered_candidate','accuracy03_evidence','accuracy04_source_evidence','accuracy04_authentication','accuracy04_test_scope','historical_next_action','historical_ledger_status'):
        f.pop(k,None)
    if short in NEW:
        assert prior=='PARTIAL_EXECUTABLE_BINDING'
        names,status,gate=NEW[short];binding=';'.join(PROFILE+':'+n for n in names.split())
        f['present_scope']=status;f['next_gate']=gate or 'Full edition and commentary adjudication; verify all input domains.'
        test='test_ss_accuracy05.Accuracy05.test_all_53_groups:'+short
    else:
        assert prior=='EXACT_DECLARED_ARITHMETIC'
        names=' '.join(x.split(':')[-1] for x in binding.split(';') if x)
        binding=';'.join(PROFILE+':'+n.strip() for n in names.split())
        status=prior;gate='';test='CARRIED_FORWARD_SS_REGRESSION'
    assert all(x.split(':')[-1] in OPERATORS for x in binding.split(';')),f['formula_id']
    f['executable_binding']=binding;f['fresh_test_scope']=test
    f['textual_formula_authentication']='EDITION_LEVEL_CHECKED; CRITICAL_INTERPRETATION_OPEN'
    f['accuracy05_prior_scope']=prior
    f['accuracy05_status']=status
    f['accuracy05_gate']=gate
    linked=[verses[x] for x in f['verse_ids'].split(';') if x in verses]
    f['accuracy05_linked_verse_review']=json.dumps(dict(Counter(x['accuracy05_edition_assessment'] for x in linked)),sort_keys=True)
    f['accuracy05_commentary_linked_verses']=sum(int(x['accuracy05_commentary_witnesses'])>0 for x in linked)
    audit.append({k:f[k] for k in ('formula_id','verse_ids','accuracy05_prior_scope','accuracy05_status','executable_binding','fresh_test_scope','accuracy05_linked_verse_review','accuracy05_commentary_linked_verses','accuracy05_gate','closure')})
write('MASTER_FORMULA_LEDGER.csv',rows);write('SS_ONLY_BINDING_AUDIT_05.csv',audit)
summary=json.loads((ROOT/'LEDGER_SUMMARY.json').read_text())
summary.update(formula_scope=dict(Counter(f['present_scope'] for f in rows)),source_v5_profile=PROFILE,source_v5_operations=len(OPERATORS),
    source_v5_previously_partial_groups_reviewed=len(NEW),source_v5_certification_complete=0,
    note='All 125 groups bound to SS-only operations; 53 former partial groups have named regressions and explicit source gates. No critical or observational certification.')
summary['source_v5_text']=json.loads((ROOT/'TEXT_AUTHENTICATION_SUMMARY_05.json').read_text())
(ROOT/'LEDGER_SUMMARY.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n')
chs=read('CHAPTER_STATUS.csv')
for c in chs:
    ch=c['chapter'];fs=[f for f in rows if ch in f['chapters'].split(';')];vs=[v for v in verses.values() if v['chapter']==ch]
    c['accuracy05_computational_scope']=json.dumps(dict(Counter(f['present_scope'] for f in fs)),sort_keys=True)
    c['accuracy05_commentary_linked_verses']=sum(int(v['accuracy05_commentary_witnesses'])>0 for v in vs)
    c['formula_groups_exact_declared_arithmetic']=sum(f['present_scope']=='EXACT_DECLARED_ARITHMETIC' for f in fs)
    c['formula_groups_partial_binding']=sum(f['present_scope']=='TEXTUAL_CONSTRUCTION' for f in fs)
write('CHAPTER_STATUS.csv',chs)
print(summary['formula_scope'],len(OPERATORS))
