"""SS07: re-collate only the frozen 204 V6 open records.
Hall/Chowkhamba lineage and 1991 Kamalakara print are edition evidence,
not independent manuscripts. OCR not corrected by guessed spellings.
"""
from pathlib import Path
from collections import defaultdict,Counter
from difflib import SequenceMatcher
import csv,json,re,sys,unicodedata
from accuracy06_text_adjudicate import (numbered_lines,deva_roman,gretil_groups,closest,candidates,commentary_lines,prose_support,DIGITS)
from accuracy05_text_audit import normalize,read,write,digest,ROOT
HALL=[175,719,1194,1666,1892,2084,2254,2528,2686,2845,3008,3246,3960,4230,4542]
KAM=[1473,2420,2908,3685,3875,3975,4091,4370,4478,4606,4732,4901]
def trim_half(x):
    # Only strip after a literal verse delimiter. Footnotes may be
    # examined separately, never conflated with the received verse.
    return x.split('/',1)[0].strip()
def raw_archive_halves(x):
    return [y.strip() for y in re.split(r'\|+',x) if normalize(y)]
def score(a,b):return SequenceMatcher(None,a,b,autojunk=False).ratio()
def extract_numbered(path,starts,quoted):
    rows=numbered_lines(path);out=defaultdict(list)
    for ch,(lo,hi) in enumerate(zip(starts,starts[1:]),1):
        block=[]
        for n in range(lo,hi):
            t=rows.get(n,'').strip()
            if quoted:
                if not t.startswith('>'):
                    # Printed page headers interrupt some half-verses.
                    if not t or (len(t)<70 and ('सूर्यसिद्धान्त' in t or 'गूढार्थप्रकाश' in t)):continue
                    block=[];continue
                t=t[1:].strip()
            elif not t or t.startswith(('#','<','|','---','**','इति','अथ')) or len(t)>225:
                if t:block=[]
                continue
            if not t or not re.search('[\u0904-\u0939]',t):continue
            block.append((n,t));block=block[-4:]
            # Support native, OCR single/double danda and verse numerals.
            m=re.search(r'[।॥]+\s*(\d{1,2})\s*[।॥]+\s*(?:\*+)?$',t.translate(DIGITS))
            if not m:continue
            num=int(m[1])
            for count in range(1,len(block)+1):
                window=block[-count:]
                y=normalize(deva_roman(' '.join(s for _,s in window)))
                if len(y)>=26:
                    out[ch,num].append((y,f'lines {window[0][0]}–{n}'))
            block=[]
    return out


def half_candidates(path,starts,quoted):
    """Add half-line witnesses for editions numbering a different half at
    the verse boundary. Keep nearby explicit number and exact line locator.
    No independent verse assignment is inferred from numbering alone."""
    rows=numbered_lines(path);out=defaultdict(list)
    for ch,(lo,hi) in enumerate(zip(starts,starts[1:]),1):
        pending=[];last=0
        for n in range(lo,hi):
            t=rows.get(n,'').strip()
            if quoted:
                if not t.startswith('>'):continue
                t=t[1:].strip()
            if not re.search('[\u0904-\u0939]',t) or len(t)>210 or t.startswith(('#','<','|','अथ','इति','**')):continue
            if not re.search('[।॥]',t):continue
            # Half lines ending with danda, and numbered end. Some print
            # transcriptions attach a number to a different half of a verse.
            m=re.search(r'[।॥]+\s*(\d{1,2})\s*[।॥]+\s*$',t.translate(DIGITS))
            y=normalize(deva_roman(t))
            if len(y)>=18 and len(y)<=100:
                pending.append((y,n))
            if m:
                num=int(m[1])
                # Near printed numeral only, not global chapter-wide selection.
                if len(pending)<=5:
                    for x,loc in pending:
                        out[ch,num].append((x,f'line {loc}, nearby numeral {num}'))
                pending=[];last=num
            elif len(pending)>5:pending=pending[-5:]
    return out

def align_half(candidates,ch,num,a,g):
    pool={}
    for n in range(max(1,num-2),num+3):
        for x,loc in candidates[ch,n]:
            pool[loc]=(x,loc)
    ranked=[]
    for x,loc in pool.values():
        sa,sg=score(a,x),score(g,x)
        ranked.append((max(sa,sg),x,loc,sa,sg))
    ranked.sort(reverse=True)
    if not ranked or ranked[0][0]<.82:return None
    if len(ranked)>1 and ranked[0][0]-ranked[1][0]<.035 and ranked[0][1]!=ranked[1][1]:return None
    return ranked[0]

def half_evidence(a,g,i,j,k,l,ar_halves,gretil_halves,hs,ch,num):
    if len(ar_halves)!=len(gretil_halves):return {},{}
    oa=og=0
    for ah,gh in zip(ar_halves,gretil_halves):
        ah=normalize(ah);gh=normalize(trim_half(gh[1]),True)
        ea,eg=oa+len(ah),og+len(gh)
        if oa<=i<=j<=ea and og<=k<=l<=eg and (j>i or l>k):
            votes={};evidence={}
            for name,cands in hs.items():
                hit=align_half(cands,ch,num,ah,gh)
                if not hit:continue
                y=hit[1]
                v='ARCHIVE' if y==ah else 'GRETIL' if y==gh else support(ah,gh,y,i-oa,j-oa,k-og,l-og)
                votes[name+'_HALF']=v
                evidence[name]=dict(location=hit[2],sha256=digest(y),similarity=round(hit[0],6),support=v,exact_half=y in (ah,gh))
            return votes,evidence
        oa,og=ea,eg
    return {},{}

def portal_quotes(path):
    # Only the explicit Original link determines locus; these are linked
    # base-text quotations, not the author's independent text witness.
    out=defaultdict(list)
    for f in sorted(path.glob('*.txt')):
        if not re.fullmatch(r'(?:ch|p|k)\d+\.txt',f.name):continue
        pending=[]
        for n,t in numbered_lines(f).items():
            if t.startswith('> Original: Sūryasiddhānta '):
                m=re.search(r'Sūryasiddhānta (\d+)\.(\d+)\s*$',t)
                if m and pending:
                    x=normalize(' '.join(s for _,s in pending),True)
                    out[int(m[1]),int(m[2])].append((x,f'{f.name} lines {pending[0][0]}–{n}'))
                pending=[]
            elif t.startswith('> '):pending.append((n,t[2:]))
            elif t!='>':pending=[]
    return out

def edit_clusters(a,g):
    """Merge nearby edits until surrounding anchors lie in common text.
    SequenceMatcher isolated edits with anchors extending into other
    differences were not reliable. Use >=8 equal characters to separate
    clusters, retain correct source offsets for both readings.
    """
    ops=SequenceMatcher(None,a,g,autojunk=False).get_opcodes()
    clusters=[]
    for op,i,j,k,l in ops:
        if op=='equal':continue
        if clusters and k-clusters[-1][3]<8:
            p=clusters[-1];clusters[-1]=(p[0],j,p[2],l)
        else:clusters.append((i,j,k,l))
    return clusters

def support(a,g,x,i,j,k,l,*,whole=True):
    # Unique exact left/right context, adaptive shortened anchors only
    # down to four characters each and 12 total. At text boundaries
    # allow unambiguous prefix/suffix of a numbered whole verse.
    left=g[max(0,k-12):k];right=g[l:l+12]
    if left!=a[max(0,i-len(left)):i] or right!=a[j:j+len(right)]:
        # another edit within the long window: use common suffix/prefix
        left=''.join(reversed(list(_common_prefix(left[::-1],a[:i][::-1]))))
        right=_common_prefix(right,a[j:])
    left=left[-12:];right=right[:12]
    if (k!=0 and len(left)<4) or (l!=len(g) and len(right)<4) or len(left)+len(right)<12:return 'UNALIGNED'
    if (not left or not right) and not whole:return 'UNALIGNED'
    found=set()
    # OCR may be defective beyond the disputed site. Vary exact anchors
    # conservatively, never below 12 total or four on either non-boundary
    # side, and require unique occurrences of the full selected context.
    for nl in range(len(left),-1,-1):
        if left and nl<4:break
        for nr in range(len(right),-1,-1):
            if right and nr<4:break
            if nl+nr<12:continue
            ll=left[-nl:] if nl else '';rr=right[:nr] if nr else ''
            for label,y in [('ARCHIVE',a[i:j]),('GRETIL',g[k:l])]:
                p=ll+y+rr
                if x.count(p)!=1:continue
                if not ll and not x.startswith(p):continue
                if not rr and not x.endswith(p):continue
                found.add(label)
    return next(iter(found)) if len(found)==1 else 'AMBIGUOUS' if found else 'UNALIGNED'

def _common_prefix(a,b):
    n=0
    for u,v in zip(a,b):
        if u!=v:break
        n+=1
    return a[:n]

def apparatus_half_matches(raw,archive):
    """Attestation from explicit GRETIL edition sigla only. Confirm
    whole half-verse agreement after substitution at the flagged start,
    never synthesize a reading from a bare possible correction.
    """
    b=trim_half(raw);target=normalize(archive)
    if normalize(b,True)==target:return []
    if '*' not in b:return []
    prefix,rest=b.split('*',1)
    words=rest.split()
    out=[]
    for m in re.finditer(r'\((B|C|D|ḍ)\s+([^()]+)\)',raw):
        sig=m[1];alt=m[2].strip()
        if ',' in alt or any(x in alt for x in ('?','sic','checked')):continue
        if '/' in alt:
            if normalize(trim_half(alt),True)==target:
                out.append({'edition':sig,'match':'ENTIRE_HALF_ALTERNATIVE'})
            continue
        for n in range(1,min(5,len(words))+1):
            cand=prefix+alt+' '+' '.join(words[n:])
            if normalize(cand,True)==target:
                out.append({'edition':sig,'match':'EXPLICIT_STAR_SUBSTITUTION','replaced_word_count':n})
    return out

def main(gretil,mum,rs,kam,hall,commentary):
    old=read('TEXT_REVIEW_QUEUE_06.csv');vs=read('MASTER_VERSE_LEDGER.csv');by={v['verse_id']:v for v in vs}
    assert len(old)==204
    raw=gretil_groups(gretil)
    assert [x[0] for x in raw['SS.2.34']]==['a'] and [x[0] for x in raw['SS.3.34']]==['b','a','b']
    raw['SS.2.34'].append(raw['SS.3.34'].pop(0))
    srcs={'MUM_TEXT':candidates(mum,'MUM_TEXT'),'RANGANATHA_DIGITAL':candidates(rs,'RANGANATHA_PRINT'),
          'KAMALAKARA_1991':extract_numbered(kam,KAM,False),'HALL_PRINT_TRANSCRIPTION':extract_numbered(hall,HALL,True)}
    print('numbered loci', {k:len(x) for k,x in srcs.items()})
    hs={'HALL_PRINT_TRANSCRIPTION':half_candidates(hall,HALL,True),'KAMALAKARA_1991':half_candidates(kam,KAM,False)}
    linked=portal_quotes(commentary)
    review=[]
    for record in old:
        vid=record['verse_id'];v=by[vid];ch,num=int(v['chapter']),int(v['verse'])
        ar=v['sanskrit_iast_corpus_correction'] or v['sanskrit_iast_raw'];a=normalize(ar)
        halves=raw[vid];g=normalize(' '.join(trim_half(x[1]) for x in halves),True)
        old_g=normalize(' '.join(x[1] for x in halves),True)
        assert digest(old_g)==record['gretil_normalized_sha256'],vid
        # Evidence at same numbered locus, retain one best matching candidate;
        # whole verse exact is independent of alignment similarity.
        ev={name:closest(d,ch,num,a,g) for name,d in srcs.items()}
        # Portal quotes may be copied from a shared underlying text, so record
        # but never use alone to close a reading.
        link=closest(linked,ch,num,a,g)
        clusters=edit_clusters(a,g);details=[]
        ar_halves=raw_archive_halves(ar)
        alternatives=[]
        if len(ar_halves)==len(halves):
            for (letter,r),h in zip(halves,ar_halves):
                for alt in apparatus_half_matches(r,h):alternatives.append(dict(half=letter,**alt))
        # Verify whole half support separately when a source prints a
        # multi-verse stack or OCR corrupts one half.
        source_whole={n:('ARCHIVE' if x and x[1]==a else 'GRETIL' if x and x[1]==g else None) for n,x in ev.items()}
        for i,j,k,l in clusters:
            votes={n:support(a,g,x[1],i,j,k,l) if x else 'NO_ALIGNED_VERSE' for n,x in ev.items()}
            # Exact entire verse evidence necessarily attests every site.
            for n,z in source_whole.items():
                if z:votes[n]=z
            h_votes,h_evidence=half_evidence(a,g,i,j,k,l,ar_halves,halves,hs,ch,num)
            votes.update(h_votes)
            cp=prose_support(a,g,i,j,k,l,commentary_lines(commentary,ch))
            selection={z for z in votes.values() if z in ('ARCHIVE','GRETIL')}|{z for match in cp.values() for z in match}
            if alternatives and len(ar_halves)==len(halves):
                # An explicitly attested alternative half supports only
                # clustered edits entirely within that half, not other halves.
                offs=0
                for (letter,r) in halves:
                    end=offs+len(normalize(trim_half(r),True))
                    if offs<=k<=l<=end and any(x['half']==letter for x in alternatives):
                        selection.add('ARCHIVE');votes['GRETIL_APPARATUS']='ARCHIVE'
                    offs=end
            details.append(dict(archive_start=i,gretil_start=k,archive_span=a[i:j],gretil_span=g[k:l],
                    support=votes,half_line_evidence=h_evidence,prose_support=cp,linked_quote=support(a,g,link[1],i,j,k,l) if link else 'NO_ALIGNED_QUOTE',
                    status='BOTH' if len(selection)==2 else next(iter(selection)) if selection else 'OPEN'))
        statuses={d['status'] for d in details}
        if a==g:
            decision='VERSE_BOUNDARY_NORMALIZED_AGREEMENT'
        elif 'BOTH' in statuses:
            decision='COMPETING_READINGS_INCOMPLETE' if 'OPEN' in statuses else 'COMPETING_READINGS_ATTESTED'
        elif statuses=={'GRETIL'}:
            decision='GRETIL_CORROBORATED_ALL_SITES'
        elif statuses=={'ARCHIVE'}:
            decision='ARCHIVE_CORROBORATED_ALL_SITES'
        elif 'OPEN' not in statuses and statuses=={'ARCHIVE','GRETIL'}:
            # Each segment attested, but no one whole reading proven.
            decision='ALL_SITES_ATTESTED_MIXED_EDITION'
        else:decision='OPEN_INCOMPLETE_EVIDENCE'
        # A GRETIL apparatus half attests archive, but does not erase GRETIL.
        # Mixed and conflicting readings are not closed as authenticated.
        selected='ARCHIVE' if decision=='ARCHIVE_CORROBORATED_ALL_SITES' else 'GRETIL_EDITION' if decision in ('GRETIL_CORROBORATED_ALL_SITES','VERSE_BOUNDARY_NORMALIZED_AGREEMENT') else 'RETAIN_ALTERNATIVES'
        evidence={n:dict(location=x[2],normalized_sha256=digest(x[1]),similarity_to_archive=round(x[3],6),similarity_to_gretil=round(x[4],6),whole_match=source_whole[n]) if x else {'status':'NO_ALIGNED_NUMBERED_VERSE'} for n,x in ev.items()}
        review.append(dict(verse_id=vid,chapter=ch,prior_decision=record['edition_decision'],decision=decision,selected_edition=selected,
            gretil_verse_only_sha256=digest(g),gretil_prior_sha256=digest(old_g),archive_sha256=digest(a),
            source_evidence=json.dumps(evidence,ensure_ascii=False,separators=(',',':')),apparatus_evidence=json.dumps(alternatives,ensure_ascii=False,separators=(',',':')),
            edit_clusters=json.dumps(details,ensure_ascii=False,separators=(',',':')),
            linked_quote_locus=link[2] if link else '',critical_status='OPEN_NO_MANUSCRIPT_CRITICAL_CERTIFICATION'))
        v['accuracy07_decision']=decision;v['accuracy07_selected_edition']=selected;v['accuracy07_verse_only_sha256']=digest(g)
    for v in vs:
        v.setdefault('accuracy07_decision',v['accuracy06_decision']);v.setdefault('accuracy07_selected_edition',v['accuracy06_selected_witness'])
        v.setdefault('accuracy07_verse_only_sha256','')
        v['accuracy07_critical_status']='OPEN'
    # DictWriter uses first row keys; every row has same keys after setdefault.
    closed={'VERSE_BOUNDARY_NORMALIZED_AGREEMENT','GRETIL_CORROBORATED_ALL_SITES','ARCHIVE_CORROBORATED_ALL_SITES'}
    unresolved=[r for r in review if r['decision'] not in closed]
    write('VERSE_ADJUDICATION_07.csv',review);write('TEXT_REVIEW_QUEUE_07.csv',unresolved);write('MASTER_VERSE_LEDGER.csv',vs)
    summary=dict(reviewed=len(review),decisions=dict(Counter(r['decision'] for r in review)),
        edition_reading_records_resolved=len(review)-len(unresolved),edition_reading_records_open=len(unresolved),
        aligned_numbered_loci={n:sum('location' in json.loads(x['source_evidence'])[n] for x in review) for n in srcs},
        records_with_explicit_edition_apparatus=sum(bool(json.loads(x['apparatus_evidence'])) for x in review),
        all_edit_sites_attested_or_boundary_resolved=sum(not any(y['status']=='OPEN' for y in json.loads(x['edit_clusters'])) for x in review),
        critical_authentication_completed=0,
        witnesses={n:dict(sha256=digest(p.read_text()),url=u) for n,p,u in [
            ('GRETIL',gretil,'https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/html/sa_sUryasiddhAnta.htm'),
            ('MUM_TEXT',mum,'https://www.ebharatisampat.in/pdfs/ebharati-pdf-1621407056Suryasidhanta-text-only.pdf'),
            ('RANGANATHA_DIGITAL',rs,'https://www.sanskrit.nic.in/DigitalBook/S/suryasiddhanta.pdf'),
            ('KAMALAKARA_1991',kam,'https://wilbourhall.org/pdfs/SuryaSiddhanta.pdf'),
            ('HALL_PRINT_TRANSCRIPTION',hall,'https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sUrya-siddhAntaH_saTIkaH_BI/')]},
        qualification='Edition-scoped comparison; Hall and GRETIL Hall witness are related, linked quotes not independent, OCR errors not promoted, alternatives retained.')
    (ROOT/'TEXT_ADJUDICATION_SUMMARY_07.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(summary,ensure_ascii=False,indent=2))
if __name__=='__main__':main(*map(Path,sys.argv[1:]))
