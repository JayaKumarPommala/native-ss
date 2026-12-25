"""Rebuild all-chapter SS accuracy ledgers from recovered DB and collated witness.

Example: python research/ss-accuracy/build_ledger.py /path/ss_expanded_reference.sqlite
 /path/gretil_web_numbered_lines.txt /path/archived/reports
GRETIL text is used only to compute collation metadata, not copied to the repo.
"""
from pathlib import Path
from collections import defaultdict,Counter
from difflib import SequenceMatcher
import csv,hashlib,json,re,sqlite3,sys,unicodedata
from bindings import EXACT,ACTIVE,CANDIDATES,NEW_TESTED,SOURCE_V2_EXACT,SOURCE_V2_PARTIAL

ROOT=Path(__file__).resolve().parent
db_path,gretil_path,reports=map(Path,sys.argv[1:4])
c=sqlite3.connect(db_path);c.row_factory=sqlite3.Row

def digest(s):return hashlib.sha256(s.encode('utf-8')).hexdigest()
def csvout(name,rows):
    rows=list(rows)
    with (ROOT/name).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def rows(table,order=''):
    return [dict(r) for r in c.execute('SELECT * FROM '+table+(' ORDER BY '+order if order else ''))]

# Preserve known edition labels as data. A normalized match excludes spacing,
# line punctuation and avagraha notation; spelling differences are NOT ignored.
def norm(s,external=False):
    s=unicodedata.normalize('NFC',s)
    if external:
        s=re.sub(r'\([^)]*\)','',s)
        s=re.sub(r'\b(?:checked|sic|corr\.?|B|C|D|ḍ)\b','',s)
        s=s.replace('H','ḥ').replace('M','ṃ').replace('+','')
    s=s.lower()
    return ''.join(q for q in s if q.isalpha() or unicodedata.category(q).startswith('M'))
# The GRETIL transliteration repeatedly prints e/o +a where the archive
# writes an apostrophe and omits the explicitly marked elided initial a.
# Restrict this to the e/o avagraha context; no free vowel deletions.
def norm_avagraha(s,external=False):
    if external:s=re.sub(r'([eo])\s*\+a',r'\1',s)
    return norm(s,external).translate(str.maketrans('ṁēō','ṃeo'))

def norm_nasal(s):
    # Only anusvāra and its corresponding place-of-articulation stop nasal.
    # Do not normalize vowels, sibilants, dental/retroflex stops or arbitrary m.
    for chars,n in [('kg','ṅ'),('cj','ñ'),('ṭḍ','ṇ'),('td','n'),('pb','m')]:
        s=re.sub('ṃ(?=['+chars+'])',n,s)
    return s

lines=[]
for line in gretil_path.read_text(encoding='utf-8').splitlines():
    if re.match(r'^L\d+:',line):
        k,t=line.split(':',1);lines.append((int(k[1:]),t.strip()))
raw_lines='\n'.join(t for _,t in lines)
pat=re.compile(r'(?<!\w)(\d{1,2})\.(\d{1,3})([a-z]):')
markers=list(pat.finditer(raw_lines)); groups=defaultdict(list)
# map marker byte-position to page line number
offsets=[];o=0
for n,t in lines: offsets.append((o,n));o+=len(t)+1
import bisect
positions=[x[0] for x in offsets]
for i,m in enumerate(markers):
    key=f'SS.{int(m[1])}.{int(m[2])}'
    line=offsets[bisect.bisect_right(positions,m.start())-1][1]
    groups[key].append((m[3],raw_lines[m.end():markers[i+1].start() if i+1<len(markers) else len(raw_lines)].strip(),line))

# Transliteration for display ONLY. Original IAST and normalized IAST remain
# byte-faithful to corpus records. Nonstandard source glyphs are preserved.
V={'a':'अ','ā':'आ','i':'इ','ī':'ई','u':'उ','ū':'ऊ','ṛ':'ऋ','ṝ':'ॠ','ḷ':'ऌ','ḹ':'ॡ','e':'ए','ai':'ऐ','o':'ओ','au':'औ','ē':'ए','ō':'ओ'}
M={'a':'','ā':'ा','i':'ि','ī':'ी','u':'ु','ū':'ू','ṛ':'ृ','ṝ':'ॄ','ḷ':'ॢ','ḹ':'ॣ','e':'े','ai':'ै','o':'ो','au':'ौ','ē':'े','ō':'ो'}
C=dict(zip('k kh g gh ṅ c ch j jh ñ ṭ ṭh ḍ ḍh ṇ t th d dh n p ph b bh m y r l v ś ṣ s h ḻ'.split(),'क ख ग घ ङ च छ ज झ ञ ट ठ ड ढ ण त थ द ध न प फ ब भ म य र ल व श ष स ह ळ'.split()))
TOK=re.compile('|'.join(sorted(map(re.escape,set(V)|set(C)|{'||','ṃ','ṁ','ḥ','’',"'",'+'}),key=len,reverse=True))+r'|.',re.DOTALL)
def devanagari(s):
    s=unicodedata.normalize('NFC',s.lower())
    out=[]; pending=False
    for t in TOK.findall(s):
        if t in C:
            if pending:out.append('्')
            out.append(C[t]);pending=True
        elif t in V:
            out.append(M[t] if pending else V[t]);pending=False
        elif t in ('ṃ','ṁ','ḥ'):
            if pending:out.append('्')
            out.append('ः' if t=='ḥ' else 'ं');pending=False
        else:
            if pending:out.append('्');pending=False
            out.append({'||':'॥','|':'।','’':'ऽ',"'":'ऽ','+':'ऽ'}.get(t,t.translate(str.maketrans('0123456789','०१२३४५६७८९'))))
    if pending:out.append('्')
    return ''.join(out)

chapters=rows('chapters','ch'); verses=rows('verses','ch,v'); formulas=rows('formulas','id')
assert len(chapters)==14 and len(verses)==500 and len(formulas)==125
issues=rows('issues','id'); issues_by=defaultdict(list)
for i in issues:issues_by[i['verse_id']].append(i)
link_by=defaultdict(list); links=defaultdict(list)
for l in rows('formula_verses','formula_id,verse_id'):
    link_by[l['verse_id']].append(l['formula_id']);links[l['formula_id']].append(l['verse_id'])
old={r['id']:r for r in csv.DictReader(open(reports/'FORMULA_EXECUTION_LEDGER_V1_1.csv',encoding='utf-8-sig'))}
actions={r['id']:r for r in csv.DictReader(open(reports/'CHAPTER_IMPLEMENTATION_ACTIONS_NEW.csv',encoding='utf-8-sig'))}
vm=[];by_v={}
for v in verses:
    vid=v['id']; g=groups.get(vid,[])
    labels=[x[0] for x in g]
    ext=norm(' '.join(x[1] for x in g),True);raw=norm(v['text_raw']);normalized=norm(v['text_norm'] or v['text_raw'])
    if not g:status='WITNESS_ID_MISSING'
    elif labels not in (['a','b'],['a','b','c']):status='WITNESS_NUMBERING_CONFLICT'
    elif raw==ext:status='RAW_MATCH_NORMALIZED_ORTHOGRAPHY'
    elif normalized==ext:status='CORRECTED_READING_MATCH_NORMALIZED_ORTHOGRAPHY'
    elif raw.translate(str.maketrans('ṁēō','ṃeo'))==ext.translate(str.maketrans('ṁēō','ṃeo')):
        status='RAW_MATCH_NORMALIZED_TRANSLITERATION_VARIANTS'
    elif normalized.translate(str.maketrans('ṁēō','ṃeo'))==ext.translate(str.maketrans('ṁēō','ṃeo')):
        status='CORRECTED_READING_MATCH_NORMALIZED_TRANSLITERATION_VARIANTS'
    else:status='DIFFERENCE_REVIEW_REQUIRED'
    prior_status=status
    ra=norm_avagraha(v['text_raw']); ca=norm_avagraha(v['text_norm'] or v['text_raw']); wa=norm_avagraha(' '.join(x[1] for x in g),True)
    if status=='DIFFERENCE_REVIEW_REQUIRED':
        if ra==wa:status='RAW_MATCH_NORMALIZED_AVAGRAHA_NOTATION'
        elif ca==wa:status='CORRECTED_MATCH_NORMALIZED_AVAGRAHA_NOTATION'
        elif norm_nasal(ra)==norm_nasal(wa):status='RAW_MATCH_NORMALIZED_AVAGRAHA_OR_HOMORGANIC_NASAL'
        elif norm_nasal(ca)==norm_nasal(wa):status='CORRECTED_MATCH_NORMALIZED_AVAGRAHA_OR_HOMORGANIC_NASAL'
    nd=SequenceMatcher(None,norm_nasal(ca),norm_nasal(wa),autojunk=False)
    edits=[(op,j-i,l-k) for op,i,j,k,l in nd.get_opcodes() if op!='equal']
    row={'verse_id':vid,'chapter':v['ch'],'verse':v['v'],'kind':v['kind'],'topic':v['topic'],
         'sanskrit_iast_raw':v['text_raw'],'sanskrit_iast_corpus_correction':v['text_norm'] or '',
         'devanagari_display_from_raw_iast':devanagari(v['text_raw']),'corpus_reading_note':v['reading_note'] or '',
         'archived_source_id':v['source_id'],'formula_ids':';'.join(link_by[vid]),
         'corpus_issue_ids':';'.join(str(x['id']) for x in issues_by[vid]),
         'independent_witness_location':'GRETIL 2020-07-31 lines '+','.join(str(x[2]) for x in g) if g else '',
         'witness_half_labels':','.join(labels),'collation_status':status,'collation_status_v1':prior_status,
         'refined_normalized_similarity':f'{nd.ratio():.6f}' if g else '',
         'remaining_edit_blocks':len(edits) if g else '',
         'remaining_edit_shape':';'.join(f'{op}:{a}>{b}' for op,a,b in edits) if g else '',
         'normalized_character_similarity':f'{SequenceMatcher(None,normalized,ext,autojunk=False).ratio():.6f}' if g else '',
         'witness_normalized_sha256':digest(ext) if g else '',
         'critical_authentication':'OPEN — edition/commentary adjudication, even where normalized text agrees',
         'verse_formula_scope':'FORMULA_LINKED' if link_by[vid] else 'CONTEXT_OR_DESCRIPTIVE_REVIEW_REQUIRED'}
    vm.append(row);by_v[vid]=row
csvout('MASTER_VERSE_LEDGER.csv',vm)
csvout('TEXT_REVIEW_QUEUE.csv',[{k:v[k] for k in ('verse_id','chapter','verse','formula_ids','independent_witness_location','collation_status_v1','collation_status','refined_normalized_similarity','remaining_edit_blocks','remaining_edit_shape','critical_authentication')} for v in vm if 'MATCH_NORMALIZED' not in v['collation_status']])
fm=[]
for f in formulas:
    short=f['id'].removeprefix('F.'); vids=sorted(links[f['id']],key=lambda s:tuple(map(int,s.split('.')[1:])))
    assert set(vids)==set(f['verse_ids'].split(','))
    coll=Counter(by_v[v]['collation_status'] for v in vids)
    scope=('EXACT_DECLARED_ARITHMETIC' if short in EXACT or short in SOURCE_V2_EXACT else 'PARTIAL_EXECUTABLE_BINDING' if short in ACTIVE or short in SOURCE_V2_PARTIAL else
           'RECOVERED_CANDIDATE_NOT_PROMOTED' if short in CANDIDATES else 'OPEN_NO_VERIFIED_BINDING')
    binding=('SOURCE_V2:'+SOURCE_V2_EXACT[short] if short in SOURCE_V2_EXACT else 'SOURCE_V2:'+SOURCE_V2_PARTIAL[short] if short in SOURCE_V2_PARTIAL else 'EXACT:'+EXACT[short] if short in EXACT else ACTIVE.get(short,''))
    if short=='sine_recursion':binding+='; SOURCE_V2:sine_recursion_commentary'
    fm.append({'formula_id':f['id'],'name':f['name'],'verse_ids':';'.join(vids),'chapters':';'.join(map(str,sorted({int(v.split('.')[1]) for v in vids}))),
               'source_statement_archived':f['statement'],'source_expression_archived':f['expression'],'inputs':f['inputs'],'outputs':f['outputs'],
               'archived_notes':f['notes'] or '','historical_ledger_status':old[f['id']]['status'],
               'historical_next_action':actions[f['id']]['next_action'],'source_collation_counts':json.dumps(coll,ensure_ascii=False,sort_keys=True),
               'source_issue_ids':';'.join(str(x['id']) for v in vids for x in issues_by[v]),
               'present_scope':scope,'executable_binding':binding,'other_recovered_candidate':CANDIDATES.get(short,''),
               'fresh_test_scope':'SELECTED_COMPONENT_REGRESSION' if short in NEW_TESTED else 'CARRY_FORWARD_OR_OPEN',
               'textual_formula_authentication':'OPEN — compare original procedure, units, variants and commentary',
               'astronomical_validation':'NOT_CERTIFIED','closure':'OPEN',
               'next_gate':'Adjudicate linked verse readings and dependencies; verify stage arithmetic and applicable independent astronomical evidence.'})
csvout('MASTER_FORMULA_LEDGER.csv',fm)
# Preserve numeric source provenance (not reclassified as independently decoded).
params=[]
for p in rows('parameters','id'):
    params.append({**p,'verse_collation_status':by_v[p['verse_id']]['collation_status'],
                   'precision_gate':'SOURCE_RECONSTRUCTED_REVIEW' if p['decode_check']=='reconstructed' else 'DECLARED_ARCHIVE_VALUE_REVIEW',
                   'independent_observational_validation':'NOT_CERTIFIED'})
csvout('PARAMETER_LEDGER.csv',params)
csvout('SOURCE_ISSUE_LEDGER.csv',[{**i,'verse_collation_status':by_v.get(i['verse_id'],{}).get('collation_status',''),
     'resolution':'OPEN — retain raw reading and proposed correction separately'} for i in issues])
# R94 40 rule-level IDs keep the original verse ranges and dependency status.
E=['4.1','4.1','4.2','4.2–3','4.4–5','4.6','4.6–8','4.9','4.10–11','4.12–13','4.14–15','4.16–17','4.18–21','4.22–23','4.24–25','4.26']
P=['5.1','5.1–2','5.3','5.4–5','5.5–6','5.6–7','5.7–8','5.9','5.10–11','5.12','5.13','5.14–17','5.17']
X=['6.2–3','6.4–5','6.6–8','6.8–9','6.10–11','6.12','6.13','6.14–16','6.17–19','6.20–22','6.23']
fnE=['solar_diameter','lunar_diameter','corrected_diameter','solar_on_lunar_orbit','shadow_diameter','shadow_longitude','nodal_phase','eclipse_cause','magnitude','half_durations','refine_durations','contact_times','obscuration_at_offset','obscuration_times','valana','projection_scale']
fnP=['zero_longitude','zero_latitude','orient_sine','meridian_sine','drkksepa','drggati','lambana','conjunction','avanati','apparent_lunar_latitude','eclipse_with_apparent_latitude','source_external_contacts','source_total_contacts']
fnX=['circles','contact_directions','contact_projection','middle_directions','maximum_obscuration','reverse_hemisphere','historical_threshold','path','specified_stage','internal_contacts','historical_colour']
blocked={'SS-E11','SS-E14','SS-P08','SS-P12','SS-P13'}
atoms=[]
for prefix,refs,names in [('E',E,fnE),('P',P,fnP),('X',X,fnX)]:
    for i,(ref,name) in enumerate(zip(refs,names),1):
        id=f'SS-{prefix}{i:02}'
        atoms.append({'rule_id':id,'source_verse_range':ref,'source_archive':'UNVE_CORE_R94 (R92 source rules retained)',
                      'function':name,'api_mode':'SOURCE_ACCURACY' if id not in blocked else 'INTERNAL_DEPENDENCY_REQUIRED',
                      'fresh_regression':'R94 scalar/rule fixtures; no complete observation certification',
                      'source_authentication':'OPEN — source drawing/sign/variant adjudication','closure':'OPEN'})
csvout('MASTER_ATOMIC_RULE_LEDGER.csv',atoms)
# 14 reader pages with every verbatim Sanskrit corpus verse and display script.
for ch in chapters:
    vs=[v for v in vm if v['chapter']==ch['ch']]
    lines2=[f"# {ch['ch']}. {ch['name_skt']} — {ch['name_en']}",'',
        f"{len(vs)} verses. Sanskrit IAST is the recovered corpus reading; Devanagari is an automatic script rendering of that same reading, not a manuscript transcription. Corrections are separately identified. GRETIL collation compares normalized text, not commentarial meaning.",'']
    for v in vs:
        lines2.extend([f"## {v['verse_id']}",'',v['devanagari_display_from_raw_iast'],'',v['sanskrit_iast_raw'],'',
                       f"**Collation:** {v['collation_status']} · **Formula groups:** {v['formula_ids'] or 'none registered'}"])
        if v['sanskrit_iast_corpus_correction']:lines2 += ['',f"**Archived proposed reading:** {v['sanskrit_iast_corpus_correction']}"]
        if v['corpus_reading_note']:lines2 += ['',f"**Reading note:** {v['corpus_reading_note']}"]
        if v['corpus_issue_ids']:lines2 += ['',f"**Source issues:** {v['corpus_issue_ids']}"]
        lines2.append('')
    (ROOT/'chapters'/f"SS_CH_{ch['ch']:02d}.md").write_text('\n'.join(lines2)+'\n',encoding='utf-8')
summary=[]
for ch in chapters:
    vs=[v for v in vm if v['chapter']==ch['ch']]
    fs=[f for f in fm if str(ch['ch']) in f['chapters'].split(';')]
    summary.append({'chapter':ch['ch'],'name_sanskrit':ch['name_skt'],'name_english':ch['name_en'],
                    'verses':len(vs),'formula_groups_linked':len(fs),'normalized_text_matches':sum('MATCH_NORMALIZED' in v['collation_status'] for v in vs),
                    'verse_review_required':sum('MATCH_NORMALIZED' not in v['collation_status'] for v in vs),
                    'formula_groups_exact_declared_arithmetic':sum(f['present_scope']=='EXACT_DECLARED_ARITHMETIC' for f in fs),
                    'formula_groups_partial_binding':sum(f['present_scope']=='PARTIAL_EXECUTABLE_BINDING' for f in fs),
                    'formula_groups_open_or_candidate':sum(f['present_scope'] in ('OPEN_NO_VERIFIED_BINDING','RECOVERED_CANDIDATE_NOT_PROMOTED') for f in fs),
                    'chapter_certified':'NO'})
csvout('CHAPTER_STATUS.csv',summary)
manifest={'database_sha256':hashlib.sha256(db_path.read_bytes()).hexdigest(),
          'independent_witness':{'name':'GRETIL Sūryasiddhānta, Michio Yano, version 2020-07-31',
             'url':'https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/html/sa_sUryasiddhAnta.htm',
             'basis':'Hall 1854 plus C/D 1987. No claim of independent manuscript collation; GRETIL editorial annotations are not redistributed.',
             'normalized_numbered_text_sha256':digest(raw_lines),'numbered_verse_ids':len(groups),'half_markers':len(markers)},
          'chapters':len(chapters),'verses':len(vm),'formula_groups':len(fm),'atomic_rules':len(atoms),'parameters':len(params),'archived_issues':len(issues),
          'collation':dict(Counter(v['collation_status'] for v in vm)),
          'collation_v1':dict(Counter(v['collation_status_v1'] for v in vm)),
          'source_v2_operations':len(SOURCE_V2_EXACT)+len(SOURCE_V2_PARTIAL)+1,
          'source_v2_previously_unbound_groups':len(SOURCE_V2_EXACT)+len(SOURCE_V2_PARTIAL),
          'formula_scope':dict(Counter(f['present_scope'] for f in fm)),
          'verses_without_formula_link':sum(not v['formula_ids'] for v in vm),'fully_certified_chapters':0,
          'normalization_policy':'NFC, spacing, punctuation, verse numerals, GRETIL editorial parentheses and avagraha notation; separate additional equivalences ṁ→ṃ, ē→e, ō→o. Revision 2 separately reconciles GRETIL e/o +a (explicit elision) with omitted archive avagraha, and anusvāra versus the homorganic nasal immediately before a stop. Prior classification retained. No other spelling substitutions.',
          'note':'500 verse-level comparisons not critical textual authentication; all 125 formula groups remain open for source and applicable accuracy certification.'}
(ROOT/'LEDGER_SUMMARY.json').write_text(json.dumps(manifest,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
print(json.dumps(manifest,indent=2,ensure_ascii=False))

# Apply the additive Accuracy-03 evidence (leaves the archived verse records unchanged).
import runpy
runpy.run_path(str(ROOT/'accuracy03_update_ledger.py'),run_name='__main__')

runpy.run_path(str(ROOT/'accuracy04_update_ledger.py'),run_name='__main__')
