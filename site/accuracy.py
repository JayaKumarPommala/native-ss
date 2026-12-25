"""Static, accessible, mobile-friendly source reader from the committed ledger."""
import csv
from html import escape
import json
from pathlib import Path
import shutil

ROOT=Path(__file__).resolve().parents[1]/'research'/'ss-accuracy'

def rows(name):
    with (ROOT/name).open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))

def build_accuracy(out):
    summary=json.loads((ROOT/'LEDGER_SUMMARY.json').read_text())
    chapters=rows('CHAPTER_STATUS.csv'); verses=rows('MASTER_VERSE_LEDGER.csv'); formulas=rows('MASTER_FORMULA_LEDGER.csv')
    assert len(chapters)==14 and len(verses)==500 and len(formulas)==125
    downloads=[(n,label) for n,label in [
        ('MASTER_VERSE_LEDGER.csv','Master verse ledger'),('MASTER_FORMULA_LEDGER.csv','Master formula ledger'),
        ('MASTER_ATOMIC_RULE_LEDGER.csv','Atomic rules'),('PARAMETER_LEDGER.csv','Source parameters'),
        ('SOURCE_ISSUE_LEDGER.csv','Source issues'),('CHAPTER_STATUS.csv','Chapter status'),('LEDGER_SUMMARY.json','Summary JSON'),
        ("LOCUS_EVIDENCE_10.csv","Variant locations"),
        ('ACCURACY10_REPORT.md','Accuracy-10 report'),('VERSE_ADJUDICATION_10.csv','Reading adjudication audit'),
        ('TEXT_ADJUDICATION_SUMMARY_10.json','Text adjudication summary'),('TEXT_REVIEW_QUEUE_10.csv','Unresolved text readings'),
        ('CHAPTER_VALIDATION_09.csv','Chapter execution evidence'),('OPERATOR_VALIDATION_09.csv','All operator fixtures'),('CHAPTER_OPERATION_VALIDATION_09.csv','All chapter-operation links'),('ATOMIC_VALIDATION_09.csv','Atomic rule fixtures'),('READING_IMPACT_10.csv','Reading impact register'),('SS_ONLY_BINDING_AUDIT_09.csv','Formula binding audit'),('VALIDATION_10.log','Correctness validation')]]
    context={r['verse_id']:r for r in rows('UNLINKED_VERSE_REVIEW_03.csv')}
    for name,_ in downloads:shutil.copyfile(ROOT/name,out/'data'/('accuracy-'+name))
    impact={r['verse_id']:r['interpretation_gate'] for r in rows('READING_IMPACT_10.csv')}
    open_verses={r['verse_id'] for r in rows('TEXT_REVIEW_QUEUE_10.csv')}
    links=[]
    for ch in chapters:
        n=int(ch['chapter']); fname=f'ss-chapter-{n:02d}.html'
        sname,ename=map(escape,(ch['name_sanskrit'],ch['name_english']))
        links.append(f'<a class="chapter-link" href="{fname}"><b>{n}. {sname}</b><span>{ename}</span><small>{ch["verses"]} verses · {ch["accuracy09_operation_links_passed"]} operation links passed · {sum(v["verse_id"] in open_verses for v in verses if int(v["chapter"])==n)} open edition readings</small></a>')
        content=[]
        for v in (v for v in verses if int(v['chapter'])==n):
            vid=escape(v['verse_id']); deva=escape(v['devanagari_display_from_raw_iast']); iast=escape(v['sanskrit_iast_raw']); fs=escape(v['formula_ids'] or 'Not explicitly linked in recovered corpus'); status=escape(v['accuracy10_decision'].replace('_',' ').title()); topic=escape(v['topic']); note=escape(v['corpus_reading_note']); correction=escape(v['sanskrit_iast_corpus_correction']); loc=escape(v['independent_witness_location'])
            if v['verse_id'] in impact:note += (' · ' if note else '')+escape(impact[v['verse_id']])
            cx=context.get(v['verse_id'])
            if cx:
                fs=escape('Originally unlinked; '+(cx['supplemental_formula_ids'] or 'context only'))
                note += (' · ' if note else '')+escape(cx['review_note'])
            content.append(f'<article class="verse" id="{vid}"><h2>{vid} · {topic}</h2><p class="sanskrit" lang="sa-Deva">{deva}</p><p class="iast" lang="sa-Latn">{iast}</p><p class="footnote">{status} · {loc} · {escape(v["accuracy10_selected_edition"])} edition decision</p><p class="footnote">Formula register: {fs}</p>'+ (f'<p>Archive correction: <span lang="sa-Latn">{correction}</span></p>' if correction else '')+(f'<p class="footnote">{note}</p>' if note else '')+'</article>')
        prev=f'<a href="ss-chapter-{n-1:02d}.html">Previous chapter</a>' if n>1 else ''
        nxt=f'<a href="ss-chapter-{n+1:02d}.html">Next chapter</a>' if n<14 else ''
        doc=f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{n}. {sname} · Native SS</title><link rel="stylesheet" href="style.css"></head><body><header><div class="wrap"><nav><a href="index.html#accuracy">Source ledger</a><div>{prev}{nxt}</div></nav><div class="hero"><h1>{n}. {sname}</h1><p>{ename} · {ch['verses']} verses</p></div></div></header><main class="wrap reader"><p class="panel">Sanskrit IAST is the recovered corpus; Devanagari is mechanically transliterated. No chapter is critically certified. The displayed verse is archival, not the V9 selected edition; see the reading ledger for decisions. Differences are retained rather than silently corrected. <a href="https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/html/sa_sUryasiddhAnta.htm">Numbered text witness (GRETIL, Yano 2020)</a>.</p>{''.join(content)}<div class="chapter-nav">{prev}<a href="index.html#accuracy">All 14 chapters</a>{nxt}</div></main><footer><div class="wrap">Native SS · Precision and accuracy ledger</div></footer></body></html>'''
        (out/fname).write_text(doc,encoding='utf-8')
    dls=' · '.join(f'<a href="data/accuracy-{name}">{escape(label)}</a>' for name,label in downloads)
    matches=sum(v for k,v in summary['collation'].items() if 'MATCH_NORMALIZED' in k)
    scope=summary['formula_scope']; exact=scope['EXACT_DECLARED_ARITHMETIC']; proc=scope['DECLARED_PROCEDURE']; partial=scope.get('TEXTUAL_CONSTRUCTION',0)
    return f'''<section id="accuracy" class="section"><h2>Precision and accuracy</h2><p>500 Sanskrit verse records · 125 formula groups · 40 atomic rules · 171 parameters.</p><div class="grid"><div class="panel"><h3>Formula implementation</h3><ul><li>{exact} exact declared arithmetic groups</li><li>{proc} declared-input procedures</li><li>{partial} partially specified textual constructions</li></ul><p>All 14 chapter routes execute 125 groups through 145 operations, with {summary['source_v9_validation']['chapter_operation_link_passes']} chapter-operation fixture passes and {summary['source_v9_validation']['atomic_rule_fixture_passes']} atomic-rule checks. Declared inputs and prior physical and boundary limits remain; independent sky accuracy is not certified.</p></div><div class="panel"><h3>Sanskrit and commentary evidence</h3><p>{matches} prior normalized received-text agreements; 76 V9 open records re-reviewed; {summary['source_v10_text']['resolved']} edition-scoped decisions; {summary['source_v10_text']['open']} open. {summary['source_v10_text']['all_sites_attested']} records have all edit sites attested, including competing readings.</p><p>Corroboration of digitized editions and commentary is not independent manuscript authentication.</p></div><div class="panel"><h3>Evidence and downloads</h3><p class="accuracy-downloads">{dls}</p></div></div><h3 class="reader-heading">Sanskrit chapter reader</h3><div class="chapter-list">{''.join(links)}</div></section>'''
