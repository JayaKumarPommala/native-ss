"""SS09: add Kapileśvara's Tattvāmṛta OCR and audit derivative Yano transcription.
Re-use frozen V8 edit clusters, require explicit numbered verse alignment and
exact local anchors. No OCR guesses or majority votes over related editions.
"""
from pathlib import Path
from collections import Counter
import argparse,json,re
from accuracy05_text_audit import ROOT,read,write,normalize,digest
from accuracy06_text_adjudicate import numbered_lines,gretil_groups,DIGITS
from accuracy07_text_adjudicate import trim_half,raw_archive_halves,edit_clusters,score
from accuracy08_text_adjudicate import verse_lines,ranked,loc_from_hit,site_vote,roman
KAP_URL='https://archive.org/details/WaEz_surya-siddhanta-of-pt.-shri-kapileshwar-shastri-144-kashi-sanskrit-series'
WIKI_URL='https://sa.wikisource.org/wiki/सूर्यसिद्धान्तः'
GRETIL_URL='https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/html/sa_sUryasiddhAnta.htm'
STARTS=[1677,4447,7386,9794,11734,12598,13097,14004,14501,14938,15356,15939,17819,18216,19043]
def wiki_groups(path,ch):
    rows=numbered_lines(path);out={};pending=[];loc=[]
    pat=re.compile(r'\b(\d{1,2})\.(\d{1,2})\s*[।॥]+\s*$')
    for n,t in sorted(rows.items()):
        if not re.search('[\u0904-\u0939]',t) or t.startswith(('#','【','"【','[')):continue
        m=pat.search(t.translate(DIGITS))
        # Remove displayed sigla, never substitute in the derivative text.
        clean=re.sub(r'\([^)]*\)','',t)
        clean=re.sub(r'\d+\.\d+','',clean.translate(DIGITS))
        if t.endswith('।') or t.endswith('॥') or t.endswith(')') or m:
            pending.append(roman(clean));loc.append(n)
        else:pending=[];loc=[];continue
        if m:
            if int(m[1])==ch and len(pending)>=2:
                out[int(m[2])]=(''.join(pending[-2:]),f'chapter {ch}, lines {loc[-2]}–{loc[-1]}')
            pending=[];loc=[]
    return out
def main(gretil,kap,wikidir):
    verses=read('MASTER_VERSE_LEDGER.csv');by={v['verse_id']:v for v in verses}
    prev=read('TEXT_REVIEW_QUEUE_08.csv');assert len(prev)==77
    raw=gretil_groups(gretil);raw['SS.2.34'].append(raw['SS.3.34'].pop(0))
    rows=numbered_lines(kap);cands=[]
    for ch,(lo,hi) in enumerate(zip(STARTS,STARTS[1:]),1):
        cands.extend(verse_lines(rows,ch,lo,hi,'KAPILESVARA_TATTVAMRTA_OCR'))
    wiki={ch:wiki_groups(wikidir/f'wiki{ch}.txt',ch) for ch in range(1,15)}
    records=[]
    for old in prev:
        vid=old['verse_id'];v=by[vid];ch,num=int(v['chapter']),int(v['verse'])
        ar=v['sanskrit_iast_corpus_correction'] or v['sanskrit_iast_raw'];a=normalize(ar)
        gh=[normalize(trim_half(x[1]),True) for x in raw[vid]];g=''.join(gh)
        ah=[normalize(x) for x in raw_archive_halves(ar)]
        assert digest(a)==old['archive_sha256'] and digest(g)==old['gretil_sha256'],vid
        # Require exact printed number in this additional edition. An
        # unnumbered OCR fragment is a locator, not a reading decision.
        cand=[r for r in cands if r[0]==ch and r[1]==num]
        whole=ranked(cand,ch,num,a,g,'WHOLE')
        half=[ranked(cand,ch,num,x,y,'HALF') for x,y in zip(ah,gh)] if len(ah)==len(gh) else []
        if len({x[2] for x in half if x})!=sum(x is not None for x in half):half=[]
        wx=wiki[ch].get(num)
        wk=None if not wx else dict(location=wx[1],sha256=digest(wx[0]),archive_similarity=round(score(a,wx[0]),6),gretil_similarity=round(score(g,wx[0]),6),status='DERIVATIVE_YANO_NO_VOTE')
        # Record exact printed apparatus provenance. Do not replace a
        # star-marked passage based on guessed lemma boundaries.
        apparatus=[]
        for label,t in raw[vid]:
            for m in re.finditer(r'\(([^)]*)\)',t):
                # Ignore number glosses.
                if re.search(r'[a-zāīūṛṅñṭḍṇśṣḥṃ]',m[1],re.I) and not re.fullmatch(r'[\d, .]+',m[1]):
                    apparatus.append(dict(half=label,siglum_and_note_sha256=digest(m[1]),location=vid+' '+label,explicit_siglum=(m[1].split()[0] if m[1].split()[0] in ('B','C','D','ḍ') else 'UNLABELLED'),state='APPARATUS_LOCATED_NOT_RECONSTRUCTED'))
        details=[]
        for (i,j,k,l),p in zip(edit_clusters(a,g),json.loads(old['variant_sites']),strict=True):
            assert (i,k,a[i:j],g[k:l])==(p['archive_start'],p['gretil_start'],p['archive_span'],p['gretil_span'])
            vote=site_vote(a,g,whole[1],(None,i,j,k,l)) if whole else 'UNALIGNED'
            if vote not in ('ARCHIVE','GRETIL') and half:
                oa=og=0
                for x,y,h in zip(ah,gh,half):
                    ea,eg=oa+len(x),og+len(y)
                    if h and oa<=i<=j<=ea and og<=k<=l<=eg:
                        vote=site_vote(x,y,h[1],(None,i-oa,j-oa,k-og,l-og));break
                    oa,og=ea,eg
            existing={'ARCHIVE','GRETIL'} if p['status']=='BOTH' else {p['status']} if p['status']!='OPEN' else set()
            if vote in ('ARCHIVE','GRETIL'):existing.add(vote)
            state='BOTH' if len(existing)==2 else next(iter(existing)) if existing else 'OPEN'
            details.append(dict(archive_start=i,gretil_start=k,archive_span=a[i:j],gretil_span=g[k:l],prior_status=p['status'],kapilesvara_vote=vote,status=state))
        states={x['status'] for x in details};selected='RETAIN_ALTERNATIVES'
        if states=={'ARCHIVE'}:decision='ARCHIVE_CORROBORATED_ALL_SITES';selected='ARCHIVE'
        elif states=={'GRETIL'}:decision='GRETIL_CORROBORATED_ALL_SITES';selected='GRETIL_EDITION'
        elif 'OPEN' in states:decision='COMPETING_READINGS_INCOMPLETE' if 'BOTH' in states else 'OPEN_INCOMPLETE_EVIDENCE'
        elif 'BOTH' in states:decision='COMPETING_READINGS_ATTESTED'
        else:decision='ALL_SITES_ATTESTED_MIXED_EDITION'
        evidence=dict(whole=loc_from_hit(whole),halves=[loc_from_hit(x) for x in half],whole_exact='ARCHIVE' if whole and whole[1]==a else 'GRETIL' if whole and whole[1]==g else None)
        records.append(dict(verse_id=vid,chapter=ch,topic=v['topic'],formula_ids=v['formula_ids'],prior_decision=old['decision'],decision=decision,selected_edition=selected,
            kapilesvara_evidence=json.dumps(evidence,ensure_ascii=False,separators=(',',':')),
            wiki_derivative=json.dumps(wk,ensure_ascii=False,separators=(',',':')),
            gretil_apparatus=json.dumps(apparatus,ensure_ascii=False,separators=(',',':')),
            variant_sites=json.dumps(details,ensure_ascii=False,separators=(',',':')),
            archive_sha256=digest(a),gretil_sha256=digest(g),critical_status='OPEN_MANUSCRIPT_CRITICAL'))
        v.update(accuracy09_decision=decision,accuracy09_selected_edition=selected,accuracy09_critical_status='OPEN')
    for v in verses:
        if v['verse_id'] not in {x['verse_id'] for x in records}:
            v.update(accuracy09_decision=v['accuracy08_decision'],accuracy09_selected_edition=v['accuracy08_selected_edition'],accuracy09_critical_status='OPEN')
    closed={'ARCHIVE_CORROBORATED_ALL_SITES','GRETIL_CORROBORATED_ALL_SITES'}
    queue=[r for r in records if r['decision'] not in closed]
    write('VERSE_ADJUDICATION_09.csv',records);write('TEXT_REVIEW_QUEUE_09.csv',queue);write('MASTER_VERSE_LEDGER.csv',verses)
    ss=dict(reviewed=len(records),resolved=len(records)-len(queue),open=len(queue),
        decisions=dict(Counter(r['decision'] for r in records)),
        all_sites_attested=sum(all(x['status']!='OPEN' for x in json.loads(r['variant_sites'])) for r in records),
        newly_attested_sites=sum(x['prior_status']=='OPEN' and x['status']!='OPEN' for r in records for x in json.loads(r['variant_sites'])),
        kapilesvara_aligned=sum(any(x.get('location') for x in [json.loads(r['kapilesvara_evidence'])['whole'],*json.loads(r['kapilesvara_evidence'])['halves']]) for r in records),
        kapilesvara_whole_exact=sum(bool(json.loads(r['kapilesvara_evidence'])['whole_exact']) for r in records),
        wiki_numbered_derivative=sum(json.loads(r['wiki_derivative']) is not None for r in records),
        gretil_apparatus_records=sum(bool(json.loads(r['gretil_apparatus'])) for r in records),
        sources={'KAPILESVARA_TATTVAMRTA_OCR':{'url':KAP_URL,'sha256':digest(kap.read_text()),'indexed_lines':len(rows)},'WIKISOURCE_YANO_DERIVATIVE':{'url':WIKI_URL,'sha256_by_chapter':{str(ch):digest((wikidir/f'wiki{ch}.txt').read_text()) for ch in range(1,15)}},'GRETIL_APPARATUS':{'url':GRETIL_URL,'sha256':digest(gretil.read_text())}},
        critical_certified=0,qualification='Only edition-level evidence, not authenticated authorial/manuscript text. Apparatus locators and derivative transcription are non-voting. A prior attested competing variant cannot be erased.')
    (ROOT/'TEXT_ADJUDICATION_SUMMARY_09.json').write_text(json.dumps(ss,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(ss,ensure_ascii=False,indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('gretil',type=Path);p.add_argument('kap',type=Path);p.add_argument('wiki_dir',type=Path);a=p.parse_args();main(a.gretil,a.kap,a.wiki_dir)
