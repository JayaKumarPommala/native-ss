"""Build the working apparatus. Preserve the historical collation and raw readings."""
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

from accuracy10_text import ROOT, read, write, digest, normalize, numbered_lines, roman
from accuracy10_text import sources, gretil_groups, trim_half

# A and G select archive and GRETIL spans respectively, in site order.
# W selects the entire cited witness window, never a mechanical substring patch.
POLICY = """
GA AG WG GA AG AG GGA GA GA GG
AA GW W GA GA GGW WG WAA GWA GAW GW AGG GGG
AG G AG AG G GA
AA G GGG A AA GAG
W GA G
GG GAGW
A GA
A
GGG GA W
GA GGGA GA
W GA AG GA AG
W AAG W GA WGA W AGG GWA GGWG G G A W AG AG
AG GG AG
GG GA
""".split()
FILES = {'H': sources['Hall'][0], 'R': sources['Ranganatha'][0],
         'G': 'native_ss_gretil_retrieved.txt'}


def build(root):
    hashes = json.loads((ROOT/'TEXT_ADJUDICATION_SUMMARY_10.json').read_text())['extract_sha256']
    for path in FILES.values():
        if hashlib.sha256((root/path).read_bytes()).hexdigest() != hashes[path]:
            raise ValueError('Extract changed '+path)
    rows = {k: numbered_lines(root/path) for k,path in FILES.items()}
    raw = gretil_groups(root/FILES['G'])
    master = read('MASTER_VERSE_LEDGER.csv')
    by_id = {r['verse_id']:r for r in master}
    queue = read('TEXT_REVIEW_QUEUE_10.csv')
    choices = (ROOT/'READING_CHOICES_11.txt').read_text().splitlines()
    sites, records = [], []
    for r,line,policy in zip(queue,choices,POLICY,strict=True):
        fields,reason = line.split(' | ')
        number,*refs = fields.split()
        vid = 'SS.'+number
        if vid != r['verse_id']:
            raise ValueError(vid)
        v = by_id[vid]
        archive = normalize(v['sanskrit_iast_corpus_correction'] or v['sanskrit_iast_raw'])
        gretil = ''.join(normalize(trim_half(t),True) for _,t in raw[vid])
        if (digest(archive),digest(gretil)) != (r['archive_sha256'],r['gretil_sha256']):
            raise ValueError('Reference changed '+vid)
        selected = []
        for i,(d,ref,pick) in enumerate(zip(json.loads(r['variant_sites']),refs,policy,strict=True),1):
            pieces,locations,proof = [],[],[]
            for part in ref.split('+'):
                key,token = part.split(':')
                if key=='G':
                    source = gretil
                    loc = 'GRETIL '+number
                else:
                    source = roman(rows[key[0]][int(key[1:])])
                    loc = {'H':'Hall','R':'Ranganatha'}[key[0]]+' L'+key[1:]
                if source.count(token)!=1:
                    raise ValueError((vid,loc,token))
                pieces.append(token)
                locations.append(loc)
                proof.append(digest(source))
            window = ''.join(pieces)
            if pick!='W':
                side = {'A':'archive','G':'gretil'}[pick]
                span = d[side+'_span']
                start = d[side+'_start']
                base = archive if pick=='A' else gretil
                # Require both flanks for omissions. At a half-verse boundary
                # a terminal visarga can have its next word on another line.
                end = start+len(span)
                context = base[max(0,start-1):end+1]
                if (vid,i) in {('SS.1.58',1),('SS.11.2',2)}:
                    context = base[start-2:end]
                if base[start:end] != span or context not in window:
                    raise ValueError((vid,i,side,span,window))
            else:
                span = window
            location = ' + '.join(locations)
            selected.append(window+' ('+location+')')
            sites.append(dict(verse_id=vid,site=i,archive=d['archive_span'],gretil=d['gretil_span'],
                              previous_evidence=d['status'],selection=pick,selected_span_or_window=span,
                              normalized_context=window,locator=location,source_sha256=';'.join(proof),
                              critical_status='OPEN'))
        records.append(dict(verse_id=vid,chapter=r['chapter'],topic=r['topic'],formula_ids=r['formula_ids'],
                            prior_decision=r['decision'],site_count=len(policy),choices=policy,
                            selected_contexts=' · '.join(selected),reason=reason,
                            decision='WORKING_READING_SELECTED',critical_status='OPEN'))
    if len(records)!=74 or len(sites)!=150:
        raise ValueError('Incomplete review')
    write('LOCUS_EVIDENCE_11.csv',sites)
    write('VERSE_ADJUDICATION_11.csv',records)
    decisions = {r['verse_id']:r for r in records}
    for v in master:
        r = decisions.get(v['verse_id'])
        v['accuracy11_decision'] = r['decision'] if r else v['accuracy10_decision']
        v['accuracy11_selected_contexts'] = r['selected_contexts'] if r else ''
    write('MASTER_VERSE_LEDGER.csv',master)
    chapters = read('CHAPTER_STATUS.csv')
    for ch in chapters:
        ch['accuracy11_working_selections'] = sum(r['chapter']==ch['chapter'] for r in records)
        ch['accuracy11_unselected'] = int(ch['accuracy10_open_edition_readings'])-ch['accuracy11_working_selections']
        if ch['accuracy11_unselected']:
            raise ValueError(ch['chapter'])
    write('CHAPTER_STATUS.csv',chapters)
    impact = [r for r in read('READING_IMPACT_10.csv') if r['verse_id'] in decisions]
    for r in impact:
        r['working_selection'] = decisions[r['verse_id']]['selected_contexts']
    write('READING_IMPACT_11.csv',impact)
    summary = dict(reviewed=len(records),sites=len(sites),working_selections=len(decisions),
                   unselected=len(queue)-len(decisions),critical_certified=0,
                   prior_incomplete_sites=sum(s['previous_evidence']=='OPEN' for s in sites),
                   site_choices=dict(Counter(s['selection'] for s in sites)),
                   sources={k:dict(path=p,sha256=hashes[p]) for k,p in FILES.items()})
    (ROOT/'TEXT_ADJUDICATION_SUMMARY_11.json').write_text(json.dumps(summary,indent=2)+'\n')
    path = ROOT/'LEDGER_SUMMARY.json'
    ledger = json.loads(path.read_text())
    ledger['source_v11_text'] = summary
    path.write_text(json.dumps(ledger,ensure_ascii=False,indent=2)+'\n')


if __name__=='__main__':
    build(Path(sys.argv[1]))
