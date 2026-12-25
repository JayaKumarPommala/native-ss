"""Reproduce SS05 text comparison from numbered source extracts, without distributing the extracted text.
Usage: python accuracy05_text_audit.py GRETIL_NUMBERED_TXT COMMENTARY_DIRECTORY
Commentary files: ch1..14 (Ranganatha), p1..14 (Paramesvara), k2..14 (Kamalakara; portal chapter labels differ).
Explicit Original links only; headings are not treated as evidence of an aligned verse.
"""
from pathlib import Path
from collections import Counter,defaultdict
from difflib import SequenceMatcher
import bisect,csv,hashlib,json,re,sys,unicodedata
ROOT=Path(__file__).resolve().parent
def digest(s):return hashlib.sha256(s.encode('utf-8')).hexdigest()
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

def read(n):
    with (ROOT/n).open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def write(n,rows):
    with (ROOT/n).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def normalize(s,external=False):return norm_nasal(norm_avagraha(s,external))
def main(gretil,commentary):
    lines=[(int(m[1]),m[2].strip()) for line in gretil.read_text().splitlines() if (m:=re.match(r'^L(\d+): (.*)$',line))]
    raw='\n'.join(t for _,t in lines); offsets=[];o=0
    for n,t in lines:offsets.append(o);o+=len(t)+1
    markers=list(re.finditer(r'(?<!\w)(\d{1,2})\.(\d{1,3})([a-z]):',raw));groups=defaultdict(list)
    for i,m in enumerate(markers):
        groups[f'SS.{int(m[1])}.{int(m[2])}'].append((m[3],raw[m.end():markers[i+1].start() if i+1<len(markers) else len(raw)].strip()))
    verses=read('MASTER_VERSE_LEDGER.csv')
    assert len(verses)==len(groups)==500
    quotes=defaultdict(lambda:defaultdict(list)); files=[]
    for prefix,name,first in [('ch','RANGANATHA',1),('p','PARAMESVARA',1),('k','KAMALAKARA',2)]:
        for ch in range(first,15):
            path=commentary/f'{prefix}{ch}.txt'; data=path.read_text(); files.append(dict(witness=name,portal_chapter=ch,extract_sha256=digest(data)))
            heading='';pending=[]
            for line in data.splitlines():
                m=re.match(r'^L(\d+): (.*)$',line)
                if not m:continue
                lineno,t=int(m[1]),m[2]
                if t.startswith('### '):heading=t;pending=[]
                elif t.startswith('> Original: Sūryasiddhānta '):
                    m=re.search(r'Sūryasiddhānta (\d+)\.(\d+)\s*$',t)
                    if m and pending:
                        text=' '.join(pending)
                        quotes[f'SS.{int(m[1])}.{int(m[2])}'][name].append((text,f'portal ch {ch}; {heading.split("†")[-1].split("】")[0]}; line {lineno}'))
                    pending=[]
                elif t.startswith('> '):pending.append(t[2:])
                elif t!='>':pending=[]
    audit=[]; rejected=0
    for v in verses:
        vid=v['verse_id']; g=groups[vid]
        ext=' '.join(z[1] for z in g)
        assert digest(norm(ext,True))==v['witness_normalized_sha256'],vid
        a=normalize(v['sanskrit_iast_raw']); b=normalize(v['sanskrit_iast_corpus_correction'] or v['sanskrit_iast_raw']); w=normalize(ext,True)
        matcher=SequenceMatcher(None,b,w,autojunk=False)
        diffs=[]
        for tag,i,j,k,l in matcher.get_opcodes():
            if tag!='equal':diffs.append(dict(op=tag,archive_start=i,archive_length=j-i,witness_start=k,witness_length=l-k,archive_sha256=digest(b[i:j]),witness_sha256=digest(w[k:l])))
        row=dict(verse_id=vid,chapter=v['chapter'],gretil_location=v['independent_witness_location'],gretil_match=v['collation_status'],gretil_digest_verified='YES',
                 normalized_edit_spans=json.dumps(diffs,separators=(',',':')),numbering_check='OK' if [z[0] for z in g] in [['a','b'],['a','b','c']] else 'OPEN')
        corroborations=0
        for name in ('RANGANATHA','PARAMESVARA','KAMALAKARA'):
            candidate=quotes[vid][name]; evidence=[]; matches=[]
            for quote,loc in candidate:
                q=normalize(quote,True)
                scores=[SequenceMatcher(None,q,x,autojunk=False).ratio() for x in (a,b,w)]
                # Portal links can be erroneous; an unmatched label is not attestation.
                status='ARCHIVE_RAW_MATCH' if q==a else 'ARCHIVE_CORRECTION_MATCH' if q==b else 'GRETIL_MATCH' if q==w else 'ALIGNED_VARIANT' if max(scores)>=.75 else 'LINK_NOT_TEXT_ALIGNED'
                if status=='LINK_NOT_TEXT_ALIGNED':rejected+=1
                if status.endswith('_MATCH'):matches.append(status)
                evidence.append(dict(location=loc,quote_sha256=digest(q),status=status,similarity=round(max(scores),6)))
            row[name.lower()+'_evidence']=json.dumps(evidence,ensure_ascii=False,separators=(',',':'))
            if any(m in ('ARCHIVE_RAW_MATCH','ARCHIVE_CORRECTION_MATCH','GRETIL_MATCH') for m in matches):corroborations+=1
        row['commentary_witnesses_exact_normalized']=corroborations
        row['edition_assessment']='NUMBERING_OPEN' if row['numbering_check']=='OPEN' else 'NORMALIZED_AGREEMENT' if 'MATCH_NORMALIZED' in v['collation_status'] else 'VARIANT_REQUIRES_ADJUDICATION'
        row['critical_status']='OPEN'
        audit.append(row)
        v.update(accuracy05_edition_assessment=row['edition_assessment'],accuracy05_commentary_witnesses=corroborations,accuracy05_audit_ref=vid)
    write('VERSE_AUTHENTICATION_05.csv',audit);write('MASTER_VERSE_LEDGER.csv',verses)
    write('TEXT_REVIEW_QUEUE.csv',[r for r in audit if r['edition_assessment']!='NORMALIZED_AGREEMENT'])
    summary=dict(verse_count=len(audit),edition_assessment=dict(Counter(r['edition_assessment'] for r in audit)),
                 verses_with_exact_commentary_quote=sum(r['commentary_witnesses_exact_normalized']>0 for r in audit),
                 exact_commentary_by_witness={n:sum(any(e['status'].endswith('_MATCH') for e in json.loads(r[n.lower()+'_evidence'])) for r in audit) for n in ('RANGANATHA','PARAMESVARA','KAMALAKARA')},
                 rejected_quote_occurrences=rejected,commentary_extracts=files,qualification='Normalized edition-level cross-check; portal text links can be inaccurate; variant and manuscript-level adjudication are not inferred.')
    (ROOT/'TEXT_AUTHENTICATION_SUMMARY_05.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n')
    print({k:v for k,v in summary.items() if k!='commentary_extracts'})
if __name__=='__main__':main(Path(sys.argv[1]),Path(sys.argv[2]))
