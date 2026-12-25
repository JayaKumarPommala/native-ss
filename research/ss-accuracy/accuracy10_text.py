"""Compare individual loci against continuous text from named SS editions."""
import json, re, sys
from pathlib import Path
from collections import Counter
from accuracy05_text_audit import read,write,digest,normalize,ROOT
from accuracy06_text_adjudicate import numbered_lines,gretil_groups,STARTS
from accuracy07_text_adjudicate import HALL,KAM,trim_half
from accuracy08_text_adjudicate import SHUKLA,roman
from accuracy09_text_adjudicate import STARTS as KAP
sources={'Ranganatha':('ss06/ranganatha_print.txt',STARTS['RANGANATHA_PRINT']),
         'Hall':('ss07/hall_print.txt',HALL),'Kamalakara':('ss07/kamalakara_print.txt',KAM),
         'Paramesvara':('ss08/shukla_ocr.txt',SHUKLA),'Kapilesvara':('ss09/kap_ocr.txt',KAP),
         'MUM':('ss06/ebharati.txt',STARTS['MUM_TEXT'])}
def streams(root):
    out={}
    for name,(filename,starts) in sources.items():
        rows=numbered_lines(root/filename)
        for ch,(lo,hi) in enumerate(zip(starts,starts[1:]),1):
            out[ch,name]=[(n,roman(re.sub('<[^>]*>','',rows[n]))) for n in range(lo,hi) if n in rows and re.search('[क-ह]',rows[n])]
    return out
def main(root):
    data=streams(root)
    raw=gretil_groups(root/'native_ss_gretil_retrieved.txt')
    vs={x['verse_id']:x for x in read('MASTER_VERSE_LEDGER.csv')}
    audit=[]
    for r in read('TEXT_REVIEW_QUEUE_09.csv'):
        vid=r['verse_id'];c=int(r['chapter']);v=vs[vid]
        a=normalize(v['sanskrit_iast_corpus_correction'] or v['sanskrit_iast_raw'])
        g=''.join(normalize(trim_half(t),True) for _,t in raw[vid])
        assert (digest(a),digest(g))==(r['archive_sha256'],r['gretil_sha256'])
        for idx,d in enumerate(json.loads(r['variant_sites']),1):
            hits={}
            for label,t,other,start,span in [('archive',a,g,d['archive_start'],d['archive_span']),('gretil',g,a,d['gretil_start'],d['gretil_span'])]:
                end=start+len(span)
                for name in sources:
                    matches=[]
                    for n,x in data.get((c,name),[]):
                        for size in (16,12,10,8,7,6):
                            piece=t[max(0,start-size):end+size]
                            if len(piece)<14 or piece in other or piece not in x or t.count(piece)!=1:continue
                            if start<6 and not x.startswith(piece):continue
                            if len(t)-end<6 and not x.endswith(piece):continue
                            matches.append([n,len(piece),digest(piece)]);break
                    if matches:hits.setdefault(label,{})[name]=matches
            # Short readings require a verse-specific, inspected anchor.
            for side,name,n,token in short.get((vid,idx),[]):
                line=dict(data[c,name])[n]
                assert token in line and token in (a if side=='archive' else g)
                assert token not in (g if side=='archive' else a)
                hits.setdefault(side,{})[name]=[[n,len(token),digest(token)]]
            audit.append(dict(verse_id=vid,chapter=c,site=idx,prior=d['status'],archive=d['archive_span'],gretil=d['gretil_span'],evidence=json.dumps(hits,separators=(',',':'))))
    write('LOCUS_EVIDENCE_10.csv',audit)
    adjudicate(root,audit,vs)


# Manually inspected line anchors. Other substring matches are leads only.
short = {
    ('SS.1.33',2): [('gretil','Paramesvara',4631,'idasrakā')],
    ('SS.10.10',1): [('archive','Hall',2961,'datvār'),
                      ('archive','MUM',1280,'datvār'),
                      ('gretil','Ranganatha',2587,'dattvār')],
}
anchors = {
    ('SS.1.33',2): ('gretil','Paramesvara',4631),
    ('SS.10.10',1): ('archive','MUM',1280),
    ('SS.2.22',2): ('archive','Hall',869),
    ('SS.3.35',2): ('archive','Ranganatha',1373),
    ('SS.5.10',1): ('gretil','MUM',852),
    ('SS.6.4',2): ('gretil','MUM',907),
    ('SS.12.32',3): ('archive','Hall',3477),
    ('SS.12.56',1): ('gretil','Hall',3635),
}


def adjudicate(root,audit,vs):
    import hashlib
    hits={(x['verse_id'],x['site']):json.loads(x['evidence']) for x in audit}
    records=read('TEXT_REVIEW_QUEUE_09.csv')
    decisions={}
    for r in records:
        vid=r['verse_id']
        details=json.loads(r['variant_sites'])
        for i,d in enumerate(details,1):
            d['status09']=d['status']
            if (vid,i) in anchors:
                side,name,line=anchors[vid,i]
                assert any(m[0]==line for m in hits[vid,i][side][name])
                d['anchor10']=[side,name,line]
                if (vid,i)==('SS.10.10',1):
                    d['status']='BOTH'
                    d['alternative10']=['gretil','Ranganatha',2587]
                else:
                    d['status']=side.upper() if d['status']=='OPEN' else 'BOTH'
        states={d['status'] for d in details}
        r['prior_decision']=r['decision']
        if states=={'GRETIL'}:
            r.update(decision='GRETIL_CORROBORATED_ALL_SITES',selected_edition='GRETIL_EDITION')
        elif 'OPEN' not in states:
            r['decision']='COMPETING_READINGS_ATTESTED' if 'BOTH' in states else 'ALL_SITES_ATTESTED_MIXED_EDITION'
        r['variant_sites']=json.dumps(details,ensure_ascii=False,separators=(',',':'))
        decisions[vid]=r
    queue=[r for r in records if r['selected_edition']=='RETAIN_ALTERNATIVES']
    pending={r['verse_id'] for r in queue}
    assert set(decisions)-pending=={'SS.1.33','SS.5.10'}
    for vid,v in vs.items():
        r=decisions.get(vid,{})
        v.update(accuracy10_decision=r.get('decision',v['accuracy09_decision']),
                 accuracy10_selected_edition=r.get('selected_edition',v['accuracy09_selected_edition']),
                 accuracy10_critical_status='OPEN')
    write('MASTER_VERSE_LEDGER.csv',list(vs.values()))
    write('VERSE_ADJUDICATION_10.csv',records)
    write('TEXT_REVIEW_QUEUE_10.csv',queue)
    impact=[]
    for r in read('READING_IMPACT_09.csv'):
        if r['verse_id'] in decisions:
            r['edition_decision']=decisions[r['verse_id']]['decision']
            impact.append(r)
    write('READING_IMPACT_10.csv',impact)
    chapters=read('CHAPTER_STATUS.csv')
    for ch in chapters:
        rows=[r for r in records if r['chapter']==ch['chapter']]
        ch['accuracy10_verse_decisions']=len(rows)
        ch['accuracy10_open_edition_readings']=sum(r['verse_id'] in pending for r in rows)
    write('CHAPTER_STATUS.csv',chapters)
    formulas=read('MASTER_FORMULA_LEDGER.csv')
    for f in formulas:
        f['accuracy10_open_text_refs']=';'.join(v for v in f['accuracy09_open_text_refs'].split(';') if v in pending)
    write('MASTER_FORMULA_LEDGER.csv',formulas)
    files=[v[0] for v in sources.values()]+['native_ss_gretil_retrieved.txt']
    summary=dict(reviewed=len(records),resolved=len(records)-len(queue),open=len(queue),
                 decisions=dict(Counter(r['decision'] for r in records)),sites=len(audit),
                 newly_attested_sites=sum(x['prior']=='OPEN' and (x['verse_id'],x['site']) in anchors for x in audit),
                 all_sites_attested=sum('INCOMPLETE' not in r['decision'] for r in records),
                 critical_certified=0,extract_sha256={p:hashlib.sha256((root/p).read_bytes()).hexdigest() for p in files})
    (ROOT/'TEXT_ADJUDICATION_SUMMARY_10.json').write_text(json.dumps(summary,indent=2)+'\n')
    path=ROOT/'LEDGER_SUMMARY.json'
    ledger=json.loads(path.read_text())
    ledger['source_v10_text']=summary
    path.write_text(json.dumps(ledger,ensure_ascii=False,indent=2)+'\n')
    print(summary['decisions'])


if __name__=='__main__':
    main(Path(sys.argv[1]))
