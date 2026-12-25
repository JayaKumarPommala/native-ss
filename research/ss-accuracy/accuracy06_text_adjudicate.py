"""One-pass, edition-scoped collation for the 311 SS05 outstanding readings.
Inputs: GRETIL numbered HTML extract, eBharati numbered Devanagari PDF
extract, NSKTU Raṅganātha numbered PDF extract. The public page locators
are committed; the recently digitized full extracts are not redistributed.
OCR errors are not automatically promoted to Sanskrit readings.
"""
from pathlib import Path
from collections import defaultdict,Counter
from difflib import SequenceMatcher
import csv,re,json,sys,unicodedata,hashlib
from accuracy05_text_audit import normalize,norm,read,write,digest,ROOT
# Layout chapter starts verified in the two numbered PDF extracts; source
# page headers and OCR chapter numbers are occasionally wrong.
STARTS={
    'MUM_TEXT':[0,262,529,718,824,895,993,1093,1179,1252,1312,1409,1750,1853,1956],
    'RANGANATHA_PRINT':[51,634,1104,1496,1717,1904,2075,2249,2386,2523,2618,2835,3434,3614,3835]}
DIGITS=str.maketrans('०१२३४५६७८९','0123456789')
CONS=dict(zip('क ख ग घ ङ च छ ज झ ञ ट ठ ड ढ ण त थ द ध न प फ ब भ म य र ल व श ष स ह ळ'.split(),'k kh g gh ṅ c ch j jh ñ ṭ ṭh ḍ ḍh ṇ t th d dh n p ph b bh m y r l v ś ṣ s h ḷ'.split()))
VOW=dict(zip('अ आ इ ई उ ऊ ऋ ॠ ऌ ॡ ए ऐ ओ औ'.split(),'a ā i ī u ū ṛ ṝ ḷ ḹ e ai o au'.split()))
MAT=dict(zip('ा ि ी ु ू ृ ॄ ॢ ॣ े ै ो ौ'.split(),'ā i ī u ū ṛ ṝ ḷ ḹ e ai o au'.split()))
def deva_roman(t):
    """Preserve vowels and consonants, no speculative OCR correction."""
    t=unicodedata.normalize('NFC',t)
    out=[];pending=False
    for c in t:
        if c in CONS:
            if pending:out.append('a')
            out.append(CONS[c]);pending=True
        elif c in MAT:
            if pending:pending=False
            out.append(MAT[c])
        elif c=='्':pending=False
        else:
            if pending:out.append('a');pending=False
            if c in VOW:out.append(VOW[c])
            elif c in 'ंँ':out.append('ṃ')
            elif c=='ः':out.append('ḥ')
            elif c=='ऽ':out.append("'")
            elif c.isspace():out.append(' ')
    if pending:out.append('a')
    return ''.join(out)
def numbered_lines(path):
    # Retrieval chunks may split a line. Rejoin continuation before parsing.
    rows={}
    for line in path.read_text().splitlines():
        m=re.match(r'^L(\d+): (.*)$',line)
        if m:n=int(m[1]);rows[n]=m[2]
        elif rows:rows[n]+=line
    return rows
def gretil_groups(path):
    raw='\n'.join(t for _,t in sorted(numbered_lines(path).items()))
    markers=list(re.finditer(r'(?<!\w)(\d{1,2})\.(\d{1,3})([a-z]):',raw)); groups=defaultdict(list)
    for i,m in enumerate(markers):
        key=f'SS.{int(m[1])}.{int(m[2])}'
        groups[key].append((m[3],raw[m.end():markers[i+1].start() if i+1<len(markers) else len(raw)].strip()))
    assert len(groups)==500
    return groups

def candidates(path,source):
    """Candidate source verses only where a terminal explicit verse number
    occurs; 1–4 successive verse lines handles printed line wraps.
    A high sequence score is necessary but never enough for exact support.
    """
    rows=numbered_lines(path); starts=STARTS[source]; out=defaultdict(list)
    for ch,(lo,hi) in enumerate(zip(starts,starts[1:]),1):
        for n in range(lo,hi):
            line=rows.get(n,''); bare=line.strip('* ').translate(DIGITS)
            if source=='RANGANATHA_PRINT':
                m=re.search(r'॥\s*(\d{1,2})\s*॥\s*$',bare)
            else:
                m=re.search(r'(?:॥\s*|\s)(\d{1,2})\s*(?:॥)?\s*$',bare)
            if not m or not re.search(r'[\u0904-\u0939]',line):continue
            num=int(m[1])
            for count in range(1,5):
                ns=range(n-count+1,n+1)
                if min(ns)<lo:continue
                texts=[rows.get(i,'') for i in ns]
                if not all(re.search(r'[\u0904-\u0939]',t) and not t.startswith(('#','[','इति ','अथ ')) and len(t)<230 for t in texts):continue
                # Past verse terminator may not be absorbed into this verse.
                if any(re.search(r'\d+\s*(?:॥)?\s*\**$',z.translate(DIGITS).strip()) for z in texts[:-1]):continue
                t=' '.join(texts)
                # Number/punctuation cannot become letters under romanization.
                val=normalize(deva_roman(t))
                if len(val)>=25:out[ch,num].append((val,f'lines {min(ns)}–{n}'))
    return out

def closest(cands,ch,num,a,g):
    # Same chapter and explicit verse number. Wrong OCR number can be
    # separately reviewed but cannot be silently relabelled.
    best=None
    for x,loc in cands[ch,num]:
        sa=SequenceMatcher(None,a,x,autojunk=False).ratio()
        sg=SequenceMatcher(None,g,x,autojunk=False).ratio()
        v=max(sa,sg)
        if best is None or v>best[0]:best=(v,x,loc,sa,sg)
    if not best or best[0]<.68:return None
    return best

def site_support(src,ref,x,i,j,k,l):
    """Local variant support only if *exact* anchors flank edit in the OCR
    witness. Distinguish selected span from an OCR approximation.
    Unanchored, overlapping or ambiguous matches are deliberately UNKNOWN.
    """
    # use up to 8 chars exact anchor on each side, at least 4 available
    left=ref[max(0,k-8):k];right=ref[l:l+8]
    if len(left)<4 or len(right)<4:return 'UNALIGNED'
    ar=src[i:j];gr=ref[k:l]
    found=[]
    for label,span in [('ARCHIVE',ar),('GRETIL',gr)]:
        pattern=left+span+right
        if x.count(pattern)==1:found.append(label)
    return found[0] if len(found)==1 else 'AMBIGUOUS' if found else 'UNALIGNED'

def commentary_lines(directory,ch):
    # Portal section titles are sometimes displaced; an exact contextual
    # phrase in the commentator's prose is evidence at its actual line,
    # not an assertion that the portal's heading is the correct verse.
    if not directory:return {}
    out={}
    for name,prefix in [('RANGANATHA','ch'),('PARAMESVARA','p'),('KAMALAKARA','k')]:
        path=directory/f'{prefix}{ch}.txt'
        if not path.exists():continue
        out[name]=[(n,normalize(t,True)) for n,t in numbered_lines(path).items()
                   if not t.startswith(('>','#','[')) and len(t)>40]
    return out

def prose_support(a,g,i,j,k,l,lines):
    # Longer anchors required for prose than explicitly numbered printed verse.
    left,right=g[max(0,k-12):k],g[l:l+12]
    if min(len(left),len(right))<7:return {}
    out={}
    for name,rows in lines.items():
        matches={}
        for label,span in [('ARCHIVE',a[i:j]),('GRETIL',g[k:l])]:
            phrase=left+span+right
            if len(phrase)<20:continue
            hits=[n for n,t in rows if phrase in t]
            if hits:matches[label]=hits
        if matches:out[name]=matches
    return out

def main(gretil,mum,printfile,commentary=None):
    verses=read('MASTER_VERSE_LEDGER.csv'); audit={r['verse_id']:r for r in read('VERSE_AUTHENTICATION_05.csv')}
    raw=gretil_groups(gretil)
    # Check that the previous immutable witness digests still reproduce.
    for r in verses:
        assert digest(norm(' '.join(x[1] for x in raw[r['verse_id']]),True))==r['witness_normalized_sha256'],r['verse_id']
    # GRETIL line 222 mistakenly labels II.34b III.34b. Its position is
    # between II.34a and II.35a, and II.34 is otherwise missing b. Preserve
    # original labels in prior ledger; only the derived grouping is fixed.
    assert [x[0] for x in raw['SS.2.34']]==['a']
    assert [x[0] for x in raw['SS.3.34']]==['b','a','b']
    raw['SS.2.34'].append(raw['SS.3.34'].pop(0))
    sources={n:candidates(p,n) for n,p in [('MUM_TEXT',mum),('RANGANATHA_PRINT',printfile)]}
    print('numbered source candidate loci', {k:len(x) for k,x in sources.items()})
    issues=[];results=[]
    prose={ch:commentary_lines(commentary,ch) for ch in range(1,15)}
    for v in verses:
        vid=v['verse_id'];ch,num=int(v['chapter']),int(v['verse']); prev=audit[vid];a=normalize(v['sanskrit_iast_corpus_correction'] or v['sanskrit_iast_raw'])
        g=normalize(' '.join(x[1] for x in raw[vid]),True)
        assert [x[0] for x in raw[vid]] in (['a','b'],['a','b','c']),vid
        evidence={n:closest(c,ch,num,a,g) for n,c in sources.items()}
        variants=[]
        for op,i,j,k,l in SequenceMatcher(None,a,g,autojunk=False).get_opcodes():
            if op=='equal':continue
            ev={name:site_support(a,g,x[1],i,j,k,l) if x else 'NO_ALIGNED_VERSE' for name,x in evidence.items()}
            cp=prose_support(a,g,i,j,k,l,prose[ch])
            votes={z for z in ev.values() if z in ('ARCHIVE','GRETIL')}|{z for match in cp.values() for z in match}
            result='BOTH_READINGS_ATTESTED' if len(votes)==2 else next(iter(votes))+'_LOCALLY_ATTESTED' if votes else 'NOT_LOCALLY_CORROBORATED'
            variants.append(dict(op=op,archive_span=a[i:j],gretil_span=g[k:l],archive_start=i,gretil_start=k,source_support=ev,commentary_phrase_support=cp,disposition=result))
        # Exact entire verse match and local corroboration are different gates.
        # A GRETIL verse can always be selected specifically as a received
        # edition reading, but that is not a claim of its authorial primacy.
        exact=[n for n,x in evidence.items() if x and x[1]==g]
        exact_a=[n for n,x in evidence.items() if x and x[1]==a]
        all_g=bool(variants) and all(x['disposition']=='GRETIL_LOCALLY_ATTESTED' for x in variants)
        all_a=bool(variants) and all(x['disposition']=='ARCHIVE_LOCALLY_ATTESTED' for x in variants)
        mixed=bool(variants) and any(x['disposition']=='BOTH_READINGS_ATTESTED' for x in variants)
        if vid in ('SS.2.34','SS.3.34'):
            # Numbering resolved by order and neighbouring IDs even if OCR
            # reading variants still require interpretation.
            decision='NUMBERING_CORRECTED_EDITION_SCOPED'
        elif a==g:decision='NORMALIZED_AGREEMENT'
        elif exact and exact_a or mixed:decision='PRINTED_VARIANTS_RETAINED'
        elif exact or all_g:decision='GRETIL_READING_CORROBORATED'
        elif exact_a or all_a:decision='ARCHIVE_READING_CORROBORATED'
        else:decision='GRETIL_EDITION_READING_SELECTED_VARIANT_OPEN'
        support={n:dict(location=x[2],normalized_sha256=digest(x[1]),similarity_to_archive=round(x[3],6),similarity_to_gretil=round(x[4],6),exact_archive=x[1]==a,exact_gretil=x[1]==g) if x else {'status':'NO_ALIGNED_NUMBERED_OCR_VERSE'} for n,x in evidence.items()}
        resolution=dict(verse_id=vid,chapter=ch,prior_issue=prev['edition_assessment'],edition_decision=decision,
            selected_witness='ARCHIVE' if decision=='ARCHIVE_READING_CORROBORATED' else 'GRETIL_DERIVED_GROUPING',
            gretil_normalized_sha256=digest(g),gretil_location=('GRETIL line 222: II.34b mislabelled III.34b; II.34a + reassigned half' if vid=='SS.2.34' else 'GRETIL III.34a,b only; misplaced II.34b excluded' if vid=='SS.3.34' else v['independent_witness_location']),
            print_evidence=json.dumps(support,ensure_ascii=False,separators=(',',':')),
            variant_spans=json.dumps(variants,ensure_ascii=False,separators=(',',':')),
            critical_status='OPEN — no manuscript-level adjudication')
        if prev['edition_assessment']!='NORMALIZED_AGREEMENT':issues.append(resolution)
        v['accuracy06_decision']=decision;v['accuracy06_selected_witness']=resolution['selected_witness'];v['accuracy06_derived_witness_sha256']=digest(g)
        v['accuracy06_print_witnesses_aligned']=sum(x is not None for x in evidence.values())
        v['accuracy06_critical_status']='OPEN'
        results.append(resolution)
    assert len(issues)==311
    write('VERSE_ADJUDICATION_06.csv',issues);write('MASTER_VERSE_LEDGER.csv',verses)
    unresolved=[r for r in issues if r['edition_decision'] in ('GRETIL_EDITION_READING_SELECTED_VARIANT_OPEN','PRINTED_VARIANTS_RETAINED') or r['edition_decision']=='NUMBERING_CORRECTED_EDITION_SCOPED' and json.loads(r['variant_spans'])]
    write('TEXT_REVIEW_QUEUE_06.csv',unresolved)
    summary=dict(issues_reviewed=len(issues),decisions=dict(Counter(x['edition_decision'] for x in issues)),
        total_verse_records=len(results),numbering_labels_corrected=2,
        source_alignment={n:sum('location' in json.loads(r['print_evidence'])[n] for r in issues) for n in sources},
        open_editional_variants=len(unresolved),critical_authentication_completed=0,
        witness_extract_sha256={n:digest(p.read_text()) for n,p in [('GRETIL',gretil),('MUM_TEXT',mum),('RANGANATHA_PRINT',printfile)]},
        qualification='Edition-scoped reading selection, numbered printed-PDF OCR collation and exact contextual phrases in commentary prose. Same normalized reading is not independent manuscript agreement; OCR approximation never called exact.')
    (ROOT/'TEXT_ADJUDICATION_SUMMARY_06.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(summary,ensure_ascii=False,indent=2))
if __name__=='__main__':main(*map(Path,sys.argv[1:]))
