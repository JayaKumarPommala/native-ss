"""Append accuracy-03 evidence without changing archived source wording.
Idempotent over the generated Accuracy-02 ledgers. Run after build_ledger.py.
"""
from pathlib import Path
from collections import Counter
import csv,json
ROOT=Path(__file__).resolve().parent
def read(n):
    with (ROOT/n).open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def write(n,rs):
    with (ROOT/n).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rs[0]));w.writeheader();w.writerows(rs)
# Exact scope means declared inputs and arithmetic only; not independent
# certification. Irrational stages, temporal dependencies, visibility remain partial.
exact_updates={
 'variable_epicycle':('correction','SS II.34–38 exact circumference interpolation'),
 'manda':('correction','SS II.29–39 signed tabular inverse arc'),
 'equation_sign':('correction','SS II.45 signed equation; physical explanation not certified'),
 'sun_moon_true':('planet_trace','SS II.43 exact single manda on declared tabular phase'),
 'latitude':('latitude_from_stage','SS II.56–57 exact ratio on explicit final node and hypotenuse inputs; generated hypotenuse remains approximate'),
 'latitude_direction':('latitude_from_stage','SS II.56–57 source signed direction at quadrant boundaries'),
 'declination':('declination','SS II.28 exact tabular jyā/arc with declared ayanāṃśa'),
 'true_declination':('declination','SS II.58 exact signed sum, not spherical rotation'),
}
updates={
 'epoch':('epoch_anchors','I.45–58 end-Krta and Kali phases; 11 historical slow-point matches; civil JD association not physical'),
 'ahargana':('ahargana_calendar','I.48–52 mean quotient and explicit observed adhika +1 alternative; 1860 worked count exact'),
 'weekday':('weekday_lords','I.51–52 completed/current labels and month/year block conventions'),
 'jupiter_cycle':('jupiter_cycle_from_days','I.55 worked 1860 example current year 39 from Vijaya'),
 'mean_longitude':('phase_state','I.53–54 full creation-law mean phase across explicit native axes; no bīja'),
 'sighra':('correction','II.39–42 rational radicand and 60-digit Decimal root; historical worked Mercury equation difference 7.92 arcsec'),
 'correction_sequence':('planet_trace','II.43–45 exact declared stage ordering and retained radical approximation; compare V4 and R94'),
 'true_motion':('planet_trace','II.47–51 explicit trijya/cosine radius readings, exact or approximated stage values; original ICRE literal formula parity'),
 'retrogression':('planet_trace','II.52–55 threshold test separate from traditional signed speed; station anomaly discrepancy unresolved'),
 'lunar_eclipse':('eclipse_pipeline','R94 IV/VI full source contact and drawing workflow on unchanged R94 continuous luminaries; no observed timing certification'),
 'solar_eclipse':('eclipse_pipeline','R94 V/VI full source contact and drawing workflow; no physical visibility'),
 'eclipse_condition':('eclipse_pipeline','R94 new/full moon root inputs; no global grazing/exclusion certification'),
 'half_duration':('duration_rule','SS-E11 explicit lunar latitude provider; recovered IV.14–15 iterations'),
 'time_for_grasa':('duration_rule','SS-E14 explicit lunar latitude provider; recovered IV.22–23 inverse'),
 'contacts':('eclipse_pipeline','R94 independent side-specific source contacts and projection; numerical roots only'),
 'parallax_full':('parallax_rule','SS-P08/P12/P13 restored with coherent R94 core and declared observer'),
 'lambana':('parallax_rule','SS-P08 explicit true new-moon root and nominal observer required'),
 'nati':('parallax_rule','SS-P12/P13 source apparent latitude and side-specific source contacts'),
 'projection':('eclipse_pipeline','R93/R94 IV.26/VI composed scale/path, exact archive replay on same roots; observer required'),
 'phase_on_path':('eclipse_pipeline','R93/R94 source path and optional requested magnitude/stage samples'),
 'eclipse_magnitude':('eclipse_pipeline','R94 composed middle/contact magnitude; planar no atmospheric claim'),
 'grasa_at':('eclipse_pipeline','R94 stage obscuration and optional phase samples'),
 'digits':('eclipse_pipeline','R93/R94 common-scale drawing with declared observer'),
 'valana':('eclipse_pipeline','R93/R94 stage-specific valana with explicit nominal observer'),
 'eclipse_colour':('eclipse_pipeline','R93/R94 historical thresholds/colour variants; actual colour stays UNKNOWN'),
 'perceptible':('eclipse_pipeline','R93/R94 historical threshold; actual visibility stays UNKNOWN'),
 'yuddha':('conjunction_appearance','VII.20–23 qualitative rules with explicit observations; uncertain precedence and victory not fabricated'),
 'meeting_kind':('conjunction_appearance','VII.20–23 Moon conjunction scope, brightness/power predicates; no inferred physical outcome'),
 'lords':('source_sphere_order','XII.30–31 source sphere order and XII.78–79 lord procedure remain separately scoped'),
 'angle_units':('source_sphere_order','XII.25 twelve rasi and twenty-seven nakshatra counts explicitly registered'),
}
updates.update(exact_updates)
rows=read('MASTER_FORMULA_LEDGER.csv')
for r in rows:
    k=r['formula_id'][2:]
    if 'accuracy03_prior_scope' not in r:r['accuracy03_prior_scope']=r['present_scope']
    if k in updates:
        op,evidence=updates[k];addition='SOURCE_V3:'+op
        if addition not in r['executable_binding']:r['executable_binding']+='; '+addition
        r['fresh_test_scope']='ACCURACY03_SOURCE_COMPONENT_AND_REGRESSION'
        r['accuracy03_evidence']=evidence
        if k in exact_updates:r['present_scope']='EXACT_DECLARED_ARITHMETIC'
    else:r['accuracy03_evidence']='No new formula implementation claim in this iteration'
    r['accuracy03_additional_context_verses']=''
# The recovered 67 not linked in the original master are all reviewed.
# Preserve the original formula_ids and archive verse mappings; new links
# live in a supplemental context register and are not counted as source collation.
v=read('MASTER_VERSE_LEDGER.csv');u=[x for x in v if not x['formula_ids']]
assert len(u)==67
links={
 'SS.7.20':('F.yuddha;F.meeting_kind','New appearance predicates: >1° with both powerful, and vanquished descriptors.'),
 'SS.7.21':('F.yuddha','Explicit north/south and appearance descriptors; no invented conflict precedence.'),
 'SS.7.22':('F.yuddha;F.meeting_kind','Close bright bodies and both small/struck-down classifications.'),
 'SS.7.23':('F.yuddha;F.meeting_kind','Venus usual tendency, not forced win; Moon conjunction scope.'),
 'SS.12.25':('F.angle_units;F.panchanga','Explicit twelve signs and twenty-seven asterisms; no new physical origin.'),
 'SS.12.30':('F.orbit;F.star_orbit','Textual nesting of star and sky circles; no extra numeric orbit.'),
 'SS.12.31':('F.lords;F.orbit','Explicit outer-to-inner order; not a modern planet order.'),
}
context={
 'SS.1.2':('F.epoch','Narrative temporal anchor end of Krta, computation supplied in I.45–58.'),
 'SS.1.9':('F.epoch','Statement of changing epochs; no extra rate or correction specified.'),
 'SS.11.4':('F.pata;F.vyatipata','Names of the aspects; not an extra algorithm.'),
 'SS.11.16':('F.pata','Ritual significance of interval between calculated contacts.'),
 'SS.11.17':('F.pata','Describes interval of disk relationship; no new numeric duration supplied.'),
 'SS.11.22':('F.third_vyatipata;F.gandanta','Ritual avoidance attaches to previously computed classifications.'),
 'SS.12.2':('F.earth_circumference','Question answered by source Earth model; no new parameter here.'),
 'SS.12.3':('F.polar_day','Question about day and night; computed in XII.45–67.'),
 'SS.12.4':('F.polar_day','Question about opposite polar days.'),
 'SS.12.5':('F.pitr_day;F.time_chain','Restates ancestral month and human sixty-nadi duration; source context.'),
 'SS.12.6':('F.lords','Question about the lord sequence and sphere.'),
 'SS.12.7':('F.orbit;F.height','Question about the sizes and separation of orbits.'),
 'SS.12.8':('F.measures;F.ayana_season','Question on seasonal sunlight and kinds of time; no new quantified formula.'),
 'SS.12.19':('F.yugas','Symbolic annual wheel and seven horses; no new numerical time conversion.'),
 'SS.12.32':('F.earth_circumference','Spherical Earth description; no independent diameter value.'),
 'SS.12.53':('F.pole','Local vertical on a sphere; no additional quantitative rule.'),
 'SS.12.54':('F.earth_circumference','Qualitative apparent flatness of small observers on a sphere.'),
 'SS.13.2':('F.armillary','Demonstration and teaching context.'),
 'SS.13.18':('F.armillary;F.clocks','Construction knowledge is transmitted via teacher; no omitted mechanism fabricated.'),
}
review=[]
for x in u:
    vid=x['verse_id']
    if vid in links:
        binding,note=links[vid];scope='SOURCE_RULE_OR_STRUCTURAL_LINK'
    elif vid in context:
        binding,note=context[vid];scope='CONTEXT_LINK_ONLY'
    else:
        binding='';scope='NONALGORITHMIC_CONTEXT'
        note='Narrative, cosmological description, praise, ritual or teaching context: '+x['topic']+'. No standalone executable formula identified in this passage.'
    review.append({'verse_id':vid,'chapter':x['chapter'],'topic':x['topic'],'original_formula_ids':x['formula_ids'],
                   'accuracy03_context_class':scope,'supplemental_formula_ids':binding,'review_note':note,
                   'source_locator':x['independent_witness_location'],'critical_authentication':'OPEN'})
for row in rows:
    row['accuracy03_additional_context_verses']=';'.join(x['verse_id'] for x in review if row['formula_id'] in x['supplemental_formula_ids'].split(';'))
write('MASTER_FORMULA_LEDGER.csv',rows)
write('UNLINKED_VERSE_REVIEW_03.csv',review)
atoms=read('MASTER_ATOMIC_RULE_LEDGER.csv')
for row in atoms:
    id=row['rule_id']
    if 'accuracy03_prior_api_mode' not in row:row['accuracy03_prior_api_mode']=row['api_mode']
    if id in ('SS-E11','SS-E14','SS-P08','SS-P12','SS-P13'):
        row['api_mode']='SOURCE_V3_DEPENDENCY_BOUND'
        row['accuracy03_binding']='SS_SOURCE_RULES_V3:'+('duration_rule' if id.startswith('SS-E') else 'parallax_rule')
        row['fresh_regression']='Accuracy-03 original archived callback parity; explicit provider required'
    else:row['accuracy03_binding']='Prior API unchanged; applicable IV/V/VI pipeline reused'
write('MASTER_ATOMIC_RULE_LEDGER.csv',atoms)
chs=read('CHAPTER_STATUS.csv')
for ch in chs:
    fs=[r for r in rows if ch['chapter'] in r['chapters'].split(';')]
    ch['formula_groups_exact_declared_arithmetic']=sum(r['present_scope']=='EXACT_DECLARED_ARITHMETIC' for r in fs)
    ch['formula_groups_partial_binding']=sum(r['present_scope']=='PARTIAL_EXECUTABLE_BINDING' for r in fs)
    ch['accuracy03_original_unlinked_verses_reviewed']=sum(x['chapter']==ch['chapter'] for x in review)
    ch['accuracy03_supplemental_rule_context_links']=sum(x['chapter']==ch['chapter'] and bool(x['supplemental_formula_ids']) for x in review)
write('CHAPTER_STATUS.csv',chs)
s=json.loads((ROOT/'LEDGER_SUMMARY.json').read_text())
s.update(formula_scope=dict(Counter(r['present_scope'] for r in rows)),source_v3_operations=15,
         source_v3_formula_groups_refined=len(updates),source_v3_promoted_exact_declared_groups=len(exact_updates),
         source_v3_r94_dependencies_bound=5,source_v3_atomic_rule_api_coverage=40,
         original_unlinked_verses_reviewed=len(review),original_unlinked_classification=dict(Counter(x['accuracy03_context_class'] for x in review)))
(ROOT/'LEDGER_SUMMARY.json').write_text(json.dumps(s,indent=2,ensure_ascii=False)+'\n')
print('Accuracy-03',s['formula_scope'],s['original_unlinked_classification'],len(updates))
