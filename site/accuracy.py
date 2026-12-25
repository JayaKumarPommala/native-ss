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
    downloads=[('MASTER_VERSE_LEDGER.csv','Master verse ledger'),('MASTER_FORMULA_LEDGER.csv','Master formula ledger'),('MASTER_ATOMIC_RULE_LEDGER.csv','Atomic rules'),('PARAMETER_LEDGER.csv','Source parameters'),('SOURCE_ISSUE_LEDGER.csv','Source issues'),('CHAPTER_STATUS.csv','Chapter status'),('LEDGER_SUMMARY.json','Summary JSON'),('ARCHIVE_PARITY.json','Archive parity'),('REFERENCE_DIAGNOSTICS.json','Accuracy diagnostics'),('README.md','Research report'),('SOURCE_READING_ADJUDICATION.md','Selected reading adjudications'),('VALIDATION.log','Accuracy-01 correctness log'),('VALIDATION_02.log','Accuracy-02 correctness log'),('ACCURACY02_REPORT.md','Accuracy-02 research report'),('SOURCE_RULE_DECISION_LEDGER.csv','Source decision register'),('TEXT_REVIEW_QUEUE.csv','Unresolved text readings'),('SINE_RECURRENCE_02.json','Commentary jyā recurrence'),('ACCURACY02_SENSITIVITY.json','Epoch and sine sensitivity')]
    downloads += [('ACCURACY03_REPORT.md','Accuracy-03 research report'),('VALIDATION_03.log','Accuracy-03 correctness log'),('ARCHIVE_PARITY_03.json','R94 callback and workflow parity'),('ARCHIVE_PARITY_RECHECK_03.json','Recovered operator recheck'),('HISTORICAL_WORKED_03.json','1860 worked example and epoch comparison'),('PROFILE_COMPARISON_03.json','Same-phase planetary comparison'),('UNLINKED_VERSE_REVIEW_03.csv','Originally unlinked verse review')]
    downloads += [('ACCURACY04_REPORT.md','Accuracy-04 SS-only research report'),('VALIDATION_04.log','Accuracy-04 correctness log'),('SS_ONLY_BINDING_AUDIT_04.csv','SS-only formula binding audit')]
    context={r['verse_id']:r for r in rows('UNLINKED_VERSE_REVIEW_03.csv')}
    for name,_ in downloads:shutil.copyfile(ROOT/name,out/'data'/('accuracy-'+name))
    links=[]
    for ch in chapters:
        n=int(ch['chapter']); fname=f'ss-chapter-{n:02d}.html'
        sname,ename=map(escape,(ch['name_sanskrit'],ch['name_english']))
        links.append(f'<a class="chapter-link" href="{fname}"><b>{n}. {sname}</b><span>{ename}</span><small>{ch["verses"]} verses · {ch["normalized_text_matches"]} normalized matches · {ch["verse_review_required"]} to review</small></a>')
        content=[]
        for v in (v for v in verses if int(v['chapter'])==n):
            vid=escape(v['verse_id']); deva=escape(v['devanagari_display_from_raw_iast']); iast=escape(v['sanskrit_iast_raw']); fs=escape(v['formula_ids'] or 'Not explicitly linked in recovered corpus'); status=escape(v['collation_status'].replace('_',' ').title()); topic=escape(v['topic']); note=escape(v['corpus_reading_note']); correction=escape(v['sanskrit_iast_corpus_correction']); loc=escape(v['independent_witness_location'])
            cx=context.get(v['verse_id'])
            if cx:
                fs=escape('Originally unlinked; '+(cx['supplemental_formula_ids'] or 'context only'))
                note += (' · ' if note else '')+escape(cx['review_note'])
            content.append(f'<article class="verse" id="{vid}"><h2>{vid} · {topic}</h2><p class="sanskrit" lang="sa-Deva">{deva}</p><p class="iast" lang="sa-Latn">{iast}</p><p class="footnote">{status} · {loc}</p><p class="footnote">Formula register: {fs}</p>'+ (f'<p>Archive correction: <span lang="sa-Latn">{correction}</span></p>' if correction else '')+(f'<p class="footnote">{note}</p>' if note else '')+'</article>')
        prev=f'<a href="ss-chapter-{n-1:02d}.html">Previous chapter</a>' if n>1 else ''
        nxt=f'<a href="ss-chapter-{n+1:02d}.html">Next chapter</a>' if n<14 else ''
        doc=f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{n}. {sname} · Native SS</title><link rel="stylesheet" href="style.css"></head><body><header><div class="wrap"><nav><a href="index.html#accuracy">Source ledger</a><div>{prev}{nxt}</div></nav><div class="hero"><h1>{n}. {sname}</h1><p>{ename} · {ch['verses']} verses</p></div></div></header><main class="wrap reader"><p class="panel">Sanskrit IAST is the recovered corpus; Devanagari is mechanically transliterated. No chapter is critically certified. Differences are retained rather than silently corrected. <a href="https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/html/sa_sUryasiddhAnta.htm">Independent witness (GRETIL, Yano 2020)</a>.</p>{''.join(content)}<div class="chapter-nav">{prev}<a href="index.html#accuracy">All 14 chapters</a>{nxt}</div></main><footer><div class="wrap">Native SS · Precision and accuracy ledger</div></footer></body></html>'''
        (out/fname).write_text(doc,encoding='utf-8')
    dls=' · '.join(f'<a href="data/accuracy-{name}">{escape(label)}</a>' for name,label in downloads)
    matches=sum(v for k,v in summary['collation'].items() if 'MATCH_NORMALIZED' in k)
    scope=summary['formula_scope']; exact=scope.get('EXACT_DECLARED_ARITHMETIC',0);partial=scope.get('PARTIAL_EXECUTABLE_BINDING',0);candidate=scope.get('RECOVERED_CANDIDATE_NOT_PROMOTED',0);missing=scope.get('OPEN_NO_VERIFIED_BINDING',0)
    return f'''<section id="accuracy" class="section"><h2>Precision and accuracy · All 14 chapters</h2><p>500 Sanskrit verses with source-level comparisons, 125 formula groups, 40 atomic rules and 171 parameters. {matches} normalized text agreements; {500-matches} readings require review. No chapter is fully certified. The baseline and prior benchmark evidence remain unchanged.</p><div class="grid"><div class="panel"><h3>Formula implementation scope</h3><ul><li>{exact} exact declared arithmetic or discrete classification</li><li>{partial} partial executable bindings</li><li>{candidate} unpromoted candidates</li><li>{missing} without verified binding</li></ul><p class="footnote">All 125 await full textual and numerical certification.</p></div><div class="panel"><h3>Evidence and downloads</h3><p class="accuracy-downloads">{dls}</p></div></div><div class="panel" style="margin-top:14px"><h3>Raṅganātha’s jyā recurrence</h3><p>Seven rounding exceptions reproduce all 24 nonzero ICRE and R94 entries, including 3177 and 3409; V4 retains 3179 and 3401. The independently isolated table change is much smaller than the epoch-origin effect on the Moon. <a href="data/accuracy-SINE_RECURRENCE_02.json">Exact recurrence trace</a> · <a href="data/accuracy-ACCURACY02_SENSITIVITY.json">Sensitivity evidence</a>.</p></div><div class="panel" style="margin-top:14px"><h3>Native epoch and R94 source workflows</h3><p>Accuracy-03 historical result: 58 exact declared groups, 67 partial; all 40 atomic R94 rules accessible with declared dependencies. The 1860 worked day count and eleven Kṛta-end slow-point positions match exactly. <a href="data/accuracy-HISTORICAL_WORKED_03.json">Historical evidence</a> · <a href="data/accuracy-ARCHIVE_PARITY_03.json">Recovered workflow parity</a> · <a href="data/accuracy-UNLINKED_VERSE_REVIEW_03.csv">67 originally unlinked verse reviews</a>.</p></div><div class="panel" style="margin-top:14px"><h3>SS-ACCURACY-04 · SS-only</h3><p>{summary["source_v4_formula_groups_bound"]} formula groups mapped to {summary["source_v4_operations"]} named SS-only operations. {exact} exact declared arithmetic groups and {partial} partial bindings. No ICRE computation in the new path; historical routes are archived. <a href="data/accuracy-SS_ONLY_BINDING_AUDIT_04.csv">SS-only audit</a> · <a href="data/accuracy-ACCURACY04_REPORT.md">Report and limitations</a>.</p></div><h3 class="reader-heading">Sanskrit chapter reader</h3><div class="chapter-list">{''.join(links)}</div></section>'''
