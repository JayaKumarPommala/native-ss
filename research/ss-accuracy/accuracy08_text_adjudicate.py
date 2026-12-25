"""SS08: review the frozen 89 open SS07 records using Shukla 1957
Parameśvara edition OCR, EB typed text, and CSU Raṅganātha e-text.
No OCR conjecture is silently inserted. Printed numbering is retained.
"""
from pathlib import Path
from collections import Counter,defaultdict
import json,re,sys
from accuracy05_text_audit import ROOT,read,write,normalize,digest
from accuracy06_text_adjudicate import numbered_lines,deva_roman,gretil_groups,DIGITS
from accuracy07_text_adjudicate import trim_half,raw_archive_halves,score,support,edit_clusters
# Chapter bounds of the OCR stream, including overlapping facing pages
# at XI/XII. Kept as locators, not presumed printed verse numbers.
SHUKLA=[4149,5335,6225,7205,7645,7928,8226,8627,8931,9169,9406,9698,10925,11363,11732]
EB=[9,168,214,333,406,445,494,553,596,630,683,773,1022,1128,1223]
CSU=[2,47,81,108,125,134,143,153,160,164,168,181,188,195,206]
DEVA=re.compile(r'[\u0904-\u0939]')
NUM=re.compile(r'(?:[।॥]+\s*)?(\d{1,2})\s*[।॥]*\s*$')
SOURCES={
 'SHUKLA_1957_PARAMESVARA_OCR':'https://archive.org/details/suryasiddhanta-shukla',
 'EB_MUM_TYPED':'https://vishvasa.github.io/jyotiSham/observation/history/hindu/prakIrNam/sUryasiddhAntaH/',
 'CSU_RANGANATHA_ETEXT':'https://www.csu-lucknow.edu.in/e-books/suryasiddhant/index.html'}
def roman(x):
    # CSU ASCII colon consistently stands for visarga in Sanskrit.
    return normalize(deva_roman(re.sub(r'(?<=[\u0900-\u097f]):','ः',x)))
def verse_lines(rows,chapter,lo,hi,source,loc_prefix=''):
    """Extract bounded candidate pairs and single lines with explicit numerals.
    Shukla numbering often differs; near-number alignment requires exact or
    high similarity and a unique reading. No prose/footnote candidate."""
    out=[];last=[]
    for n in sorted(rows):
        if not lo<=n<hi:continue
        t=rows[n].strip()
        if not t:continue
        if (not DEVA.search(t) or len(t)>160 or t.startswith(('#','【','[','अथ ','इति ','**','|')) or
            'पाठः' in t or 'पुस्तके' in t or 'पाठ:' in t or 'पाठटः' in t or 'पु०' in t or 'पु°' in t or 'श्लोकेनाह' in t or 'श्लोकद्वयेनाह' in t or t.endswith(('—','--'))):
            last=[];continue
        m=NUM.search(t.translate(DIGITS).strip())
        # Reject prose endings and editorial apparatus. A numbered poetic
        # line must have a danda except in the EB convention.
        if source!='EB_MUM_TYPED' and m and not re.search('[।॥]',t):m=None
        y=roman(t)
        if not 15<=len(y)<=110:
            last=[];continue
        loc=f'{loc_prefix}line {n}'
        if m:
            num=int(m[1])
            if not 1<=num<=100:last=[];continue
            # Existing previous unnumbered line must be adjacent except blank(s).
            # The Shukla OCR may attach the numeral to the first half.
            out.append((chapter,num,y,loc,'HALF'))
            for k,prev,prevloc in last[-2:]:
                if n-k<=4:
                    out.append((chapter,num,prev,prevloc+f' (before printed {num})','HALF'))
                    if n-k<=3:
                        out.append((chapter,num,prev+y,prevloc+f'–{n}','WHOLE'))
            last=[(n,y,loc)]
        else:
            # Prior numbered first half + current unnumbered second half:
            # no guessed re-numbering; attach printed number to group.
            if last and n-last[-1][0]<=3:
                k,prev,ploc=last[-1];prevnum=NUM.search(rows[k].strip().translate(DIGITS))
                if prevnum and (source=='EB_MUM_TYPED' or re.search('[।॥]',rows[k])):
                    num=int(prevnum[1])
                    if 1<=num<=100:
                        out.append((chapter,num,y,loc+f' (after printed {num})','HALF'))
                        out.append((chapter,num,prev+y,ploc+f'–{n}','WHOLE'))
            last.append((n,y,loc));last=last[-2:]
    return out
def build_sources(shukla,eb,csu):
    out=defaultdict(list)
    for name,path,starts in [('SHUKLA_1957_PARAMESVARA_OCR',shukla,SHUKLA),('EB_MUM_TYPED',eb,EB)]:
        rows=numbered_lines(path)
        for ch,(lo,hi) in enumerate(zip(starts,starts[1:]),1):
            if name.startswith('SHUKLA') and ch==11:hi=9739
            out[name].extend(verse_lines(rows,ch,lo,hi,name))
    pages=defaultdict(dict)
    for line in csu.read_text().splitlines():
        m=re.match(r'^(\d+) L(\d+): (.*)$',line)
        if m:pages[int(m[1])][int(m[2])]=m[3]
    for ch,(lo,hi) in enumerate(zip(CSU,CSU[1:]),1):
        for page,rows in pages.items():
            if lo<=page<hi:out['CSU_RANGANATHA_ETEXT'].extend(verse_lines(rows,ch,0,10000,'CSU_RANGANATHA_ETEXT',f'p{page}.html '))
    return out
def ranked(rows,ch,num,a,g,kind):
    hits=[]
    for c,n,x,loc,t in rows:
        if c!=ch or abs(num-n)>3 or t!=kind:continue
        sa,sg=score(a,x),score(g,x);z=max(sa,sg)
        if z>=.77:hits.append((z,x,loc,n,sa,sg))
    hits.sort(reverse=True)
    if not hits:return None
    first=hits[0]
    # Multiple copies of same candidate are not conflicts; differently
    # worded nearly tied candidates are unselected rather than combined.
    second=next((x for x in hits[1:] if x[1]!=first[1]),None)
    if second and first[0]<1 and first[0]-second[0]<.035:return None
    return first
def loc_from_hit(hit):
    if not hit:return {'status':'NO_UNIQUE_ALIGNED_LOCUS'}
    z,x,loc,n,sa,sg=hit
    return dict(location=loc,printed_verse_number=n,similarity=round(z,6),archive_similarity=round(sa,6),gretil_similarity=round(sg,6),sha256=digest(x))
def site_vote(a,g,x,cluster):
    _,i,j,k,l=cluster
    if x==a:return 'ARCHIVE'
    if x==g:return 'GRETIL'
    return support(a,g,x,i,j,k,l)
def main(gretil,shukla,eb,csu):
    old=read('TEXT_REVIEW_QUEUE_07.csv');assert len(old)==89
    verses=read('MASTER_VERSE_LEDGER.csv');by={x['verse_id']:x for x in verses}
    raw=gretil_groups(gretil);raw['SS.2.34'].append(raw['SS.3.34'].pop(0))
    sources=build_sources(shukla,eb,csu);records=[];sh_rows=numbered_lines(shukla)
    for r in old:
        vid=r['verse_id'];v=by[vid];ch,num=int(v['chapter']),int(v['verse'])
        ar=v['sanskrit_iast_corpus_correction'] or v['sanskrit_iast_raw'];a=normalize(ar)
        gh=[normalize(trim_half(x[1]),True) for x in raw[vid]];g=''.join(gh)
        ah=[normalize(x) for x in raw_archive_halves(ar)]
        assert digest(a)==r['archive_sha256'] and digest(g)==r['gretil_verse_only_sha256'],vid
        # Frozen previous cluster evidence reproduced exactly.
        clusters=[(None,*z) for z in edit_clusters(a,g)]
        prior=json.loads(r['edit_clusters'])
        assert len(prior)==len(clusters)
        ev={};hits={};hh={}
        for name,rows in sources.items():
            whole=ranked(rows,ch,num,a,g,'WHOLE')
            hits[name]=whole
            half=[ranked(rows,ch,num,x,y,'HALF') for x,y in zip(ah,gh)] if len(ah)==len(gh) else []
            # Half choices must be from distinct line locators; otherwise
            # apparent corroboration of both halves could be duplicated.
            if len({x[2] for x in half if x})!=sum(x is not None for x in half):half=[]
            hh[name]=half
            ev[name]={'whole':loc_from_hit(whole),'halves':[loc_from_hit(x) for x in half],
                      'whole_exact':'ARCHIVE' if whole and whole[1]==a else 'GRETIL' if whole and whole[1]==g else None}
        details=[]
        for c,prev in zip(clusters,prior):
            _,i,j,k,l=c
            assert (i,k,a[i:j],g[k:l])==(prev['archive_start'],prev['gretil_start'],prev['archive_span'],prev['gretil_span'])
            votes={}
            for name,whole in hits.items():
                vv=site_vote(a,g,whole[1],c) if whole else 'UNALIGNED'
                if vv not in ('ARCHIVE','GRETIL') and hh[name]:
                    oa=og=0
                    for x,y,h in zip(ah,gh,hh[name]):
                        ea,eg=oa+len(x),og+len(y)
                        if h and oa<=i<=j<=ea and og<=k<=l<=eg:
                            vv=site_vote(x,y,h[1],(None,i-oa,j-oa,k-og,l-og));break
                        oa,og=ea,eg
                votes[name]=vv
            combined={z for z in votes.values() if z in ('ARCHIVE','GRETIL')}
            if prev['status']=='BOTH':combined|={'ARCHIVE','GRETIL'}
            elif prev['status'] in ('ARCHIVE','GRETIL'):combined.add(prev['status'])
            state='BOTH' if len(combined)==2 else next(iter(combined)) if combined else 'OPEN'
            details.append(dict(archive_start=i,gretil_start=k,archive_span=a[i:j],gretil_span=g[k:l],
                         prior_status=prev['status'],new_evidence=votes,status=state))
        # New whole-edition support is recorded even if competing reading
        # survives; never claim one authorial reading on that basis.
        states={x['status'] for x in details};selected='RETAIN_ALTERNATIVES'
        if states=={'ARCHIVE'}:decision='ARCHIVE_CORROBORATED_ALL_SITES';selected='ARCHIVE'
        elif states=={'GRETIL'}:decision='GRETIL_CORROBORATED_ALL_SITES';selected='GRETIL_EDITION'
        elif 'OPEN' in states:decision='COMPETING_READINGS_INCOMPLETE' if 'BOTH' in states else 'OPEN_INCOMPLETE_EVIDENCE'
        elif 'BOTH' in states:decision='COMPETING_READINGS_ATTESTED'
        else:decision='ALL_SITES_ATTESTED_MIXED_EDITION'
        sh=ev['SHUKLA_1957_PARAMESVARA_OCR']
        # Explicit manuscript apparatus can be relevant even when its
        # locus association is uncertain in two-column OCR. Record only
        # long exact alternate phrases near the independently aligned
        # location; never use the apparatus as a vote without a clear
        # footnote linkage. Retain manuscript sigla as printed.
        apparatus=[]
        loc=sh['whole'].get('location','')
        if not loc:loc=next((h.get('location','') for h in sh['halves'] if h.get('location')), '')
        lm=re.search(r'line (\d+)',loc)
        if lm:
            pos=int(lm[1])
            for n in range(pos-85,pos+86):
                t=sh_rows.get(n,'')
                if not re.search(r'(पाठ|पुस्तक|पु[०°])',t):continue
                for d in details:
                    for label,span in [('ARCHIVE',d['archive_span']),('GRETIL',d['gretil_span'])]:
                        if len(span)>=10 and span in roman(t):
                            apparatus.append(dict(line=n,side=label,span_sha256=digest(span),status='POSSIBLE_APPARATUS_LOCUS_UNVERIFIED'))
        records.append(dict(verse_id=vid,chapter=ch,prior_decision=r['decision'],decision=decision,
            selected_edition=selected,source_evidence=json.dumps(ev,ensure_ascii=False,separators=(',',':')),
            variant_sites=json.dumps(details,ensure_ascii=False,separators=(',',':')),
            potential_apparatus=json.dumps(apparatus,ensure_ascii=False,separators=(',',':')),
            archive_sha256=digest(a),gretil_sha256=digest(g),critical_status='OPEN_MANUSCRIPT_CRITICAL'))
        v.update(accuracy08_decision=decision,accuracy08_selected_edition=selected,accuracy08_shukla_exact_whole=sh['whole_exact'] or '',
                 accuracy08_critical_status='OPEN')
    for v in verses:
        v.setdefault('accuracy08_decision',v['accuracy07_decision']);v.setdefault('accuracy08_selected_edition',v['accuracy07_selected_edition'])
        v.setdefault('accuracy08_shukla_exact_whole','');v.setdefault('accuracy08_critical_status','OPEN')
    closed={'ARCHIVE_CORROBORATED_ALL_SITES','GRETIL_CORROBORATED_ALL_SITES'}
    queue=[r for r in records if r['decision'] not in closed]
    # Keep all former evidence and source checks; V8 is additive.
    write('VERSE_ADJUDICATION_08.csv',records);write('TEXT_REVIEW_QUEUE_08.csv',queue);write('MASTER_VERSE_LEDGER.csv',verses)
    summary=dict(reviewed=len(records),decisions=dict(Counter(r['decision'] for r in records)),
        resolved=len(records)-len(queue),open=len(queue),all_sites_attested=sum(not any(x['status']=='OPEN' for x in json.loads(r['variant_sites'])) for r in records),
        newly_attested_sites=sum(x['prior_status']=='OPEN' and x['status']!='OPEN' for r in records for x in json.loads(r['variant_sites'])),
        source_alignment={n:sum(any(h.get('location') for h in [json.loads(r['source_evidence'])[n]['whole'],*json.loads(r['source_evidence'])[n]['halves']]) for r in records) for n in sources},
        whole_exact={n:sum(bool(json.loads(r['source_evidence'])[n]['whole_exact']) for r in records) for n in sources},
        source_extracts={n:{'source_url':SOURCES[n],'sha256':digest(p.read_text())} for n,p in zip(SOURCES,[shukla,eb,csu])},
        critical_certified=0,qualification='Edition evidence only. Related EB/CSU lineages are not independent manuscripts; OCR and unlinked apparatus are not used to choose an authorial reading.')
    (ROOT/'TEXT_ADJUDICATION_SUMMARY_08.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(summary,ensure_ascii=False,indent=2))
if __name__=='__main__':main(*map(Path,sys.argv[1:]))
