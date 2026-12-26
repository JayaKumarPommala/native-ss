"""Static, accessible, mobile-friendly source reader from the committed ledger."""
import csv
from html import escape
import json
from pathlib import Path
import shutil
from reader_data import (verse_context, translation_panel, formula_panel, commentary_panel, TRANSLATIONS)

ROOT=Path(__file__).resolve().parents[1]/'research'/'ss-accuracy'

def rows(name):
    with (ROOT/name).open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))

def build_accuracy(out):
    summary=json.loads((ROOT/'LEDGER_SUMMARY.json').read_text())
    chapters=rows('CHAPTER_STATUS.csv'); verses=rows('MASTER_VERSE_LEDGER.csv'); formulas=rows('MASTER_FORMULA_LEDGER.csv')
    assert len(chapters)==14 and len(verses)==500 and len(formulas)==125
    translations,formula_index,chapter_evidence,reference_index,formula_context,whish,loci=verse_context()
    shutil.copyfile(TRANSLATIONS,out/'data'/'verse_translations.csv')
    shutil.copyfile(Path(__file__).with_name('VERSE_READER.md'),out/'data'/'VERSE_READER.md')
    desk=dict(ids=[v['verse_id'] for v in verses],sides=rows('SIDES_16.csv'),
              lines=rows('LINES_16.csv'),keys=[[r['key'],r['hint']] for r in rows('GRANTHA_KEYS_16.csv')])
    template=Path(__file__).with_name('whish.html').read_text(encoding='utf-8')
    (out/'whish.html').write_text(template.replace('__DATA__',json.dumps(desk).replace('<',r'\u003c')),encoding='utf-8')
    downloads=[(n,label) for n,label in [
        ('MASTER_VERSE_LEDGER.csv','Master verse ledger'),('MASTER_FORMULA_LEDGER.csv','Master formula ledger'),
        ('MASTER_ATOMIC_RULE_LEDGER.csv','Atomic rules'),('PARAMETER_LEDGER.csv','Source parameters'),
        ('SOURCE_ISSUE_LEDGER.csv','Source issues'),('CHAPTER_STATUS.csv','Chapter status'),('LEDGER_SUMMARY.json','Summary JSON'),
        ('ACCURACY20_REPORT.md','Accuracy-20 report'),('SUMMARY_20.json','Independent validation summary'),
        ('CHAPTER_REFERENCE_20.csv','Independent chapter assertions'),('MOTION_REFERENCE_20.csv','Motion comparison'),
        ('STATION_AUDIT_20.csv','Sub-day station audit'),('STATION_SUMMARY_20.json','Station statistics'),
        ('EVENT_REFERENCE_20.csv','Native longitude crossing evidence'),('CONTACT_REFERENCE_20.csv','Contact evidence'),
        ('NATIVE_EVENTS_20.csv','Native syzygy and pāta cases'),('FORMULA_SCOPE_20.csv','125-group scope register'),('LINK_SCOPE_20.csv','Prior flagged-link scope'),
        ('ACCURACY18_REPORT.md','Accuracy-18 report'),('LINK_REVIEW_18.csv','Current operation review'),
        ('FIELD_REVIEW_18.csv','Current field review'),('SOURCE_PROOFS_18.json','Source geometry proofs'),
        ('WHISH_MATERIAL_18.csv','Whish material review'),('WHISH_VERSES_18.csv','Whish authentication queue'),
        ('ACCURACY17_REPORT.md','Accuracy-17 report'),('LINK_REVIEW_17.csv','Operation dispositions'),
        ('FIELD_REVIEW_17.csv','Detailed dispositions'),('WHISH_VERSES_17.csv','Authentication queue'),
        ('GLYPH_VIEWS_17.csv','Multi-view OCR diagnostics'),('LINK_REVIEW_16.csv','26 flagged links'),('FIELD_REVIEW_16.csv','Field review'),
        ('LINES_16.csv','Grantha line bands'),('SIDES_16.csv','Grantha scan sides'),
        ('ACCURACY15_REPORT.md','Accuracy-15 report'),('REFERENCES_15.csv','All sources'),
        ('CHAPTER_EVIDENCE_15.csv','Chapter review'),('WHISH_VERSES_15.csv','Whish verse ledger'),
        ('WHISH_EXCERPTS_15.csv','Catalogue readings'),('FOLIOS_15.csv','Leaf sides'),('CAPTURES_15.csv','Original scans'),
        ('BOUNDARIES_15.csv','1860 day counts'),('OPPOSITION_15.csv','Opposition by meridian'),
        ('ACCURACY14_REPORT.md','Accuracy-14 report'),('REFERENCES_14.csv','Full register'),('WHISH_14.csv','Whish scan index'),
        ('CHAPTER_EVIDENCE_14.csv','Chapter and commentary locations'),('DATE_REVIEW_14.csv','Dated calculations'),
        ('DAY_CHECKS_14.csv','Day counts'),('PHASE_CHECKS_14.csv','Mean longitudes'),
        ('ACCURACY13_REPORT.md','Accuracy-13 report'),('REFERENCES_13.csv','Document register'),('CHAPTER_EVIDENCE_13.csv','Chapter audit'),
        ('CATALOGUE_COLLATION_13.csv','Manuscript variants'),('NEPAL_RECORDS_13.tsv','Nepal records'),('DATE_REVIEW_13.tsv','Date register'),
        ('AYANA_COMPARISON_13.csv','Dated ayana comparison'),('CALENDAR_CONSTRAINTS_13.csv','Conditional angular ranges'),
        ('ACCURACY12_REPORT.md','Manuscript and observation audit'),
        ('CHAPTER_EVIDENCE_12.csv','Evidence by chapter'),('PENN_LINKS_12.csv','Manuscript images by verse'),
        ('PENN_FOLIOS_12.csv','Penn folio map'),('NUMERICAL_EVIDENCE_12.csv','Numerical comparisons'),
        ('OBSERVATION_REVIEW_12.csv','Observation review'),
        ("LOCUS_EVIDENCE_11.csv","Variant locations"),
        ('ACCURACY11_REPORT.md','Accuracy-11 report'),('VERSE_ADJUDICATION_11.csv','Reading adjudication audit'),
        ('TEXT_ADJUDICATION_SUMMARY_11.json','Text adjudication summary'),('TEXT_REVIEW_QUEUE_10.csv','Prior alternatives (V10)'),
        ('CHAPTER_VALIDATION_09.csv','Chapter execution evidence'),('OPERATOR_VALIDATION_09.csv','All operator fixtures'),('CHAPTER_OPERATION_VALIDATION_09.csv','All chapter-operation links'),('ATOMIC_VALIDATION_09.csv','Atomic rule fixtures'),('READING_IMPACT_11.csv','Reading impact register'),('SS_ONLY_BINDING_AUDIT_09.csv','Formula binding audit'),('VALIDATION_15.log','Correctness validation')]]
    context={r['verse_id']:r for r in rows('UNLINKED_VERSE_REVIEW_03.csv')}
    for name,_ in downloads:shutil.copyfile(ROOT/name,out/'data'/('accuracy-'+name))
    impact={r['verse_id']:r['interpretation_gate'] for r in rows('READING_IMPACT_11.csv')}
    readings={r['verse_id']:r for r in rows('VERSE_ADJUDICATION_11.csv')}
    penn={r['verse_id']:r for r in rows('PENN_LINKS_12.csv')}
    refs={r['id']:r for r in rows('REFERENCES_15.csv')}
    variants=rows('CATALOGUE_COLLATION_13.csv')
    def citation(key):
        r=refs[key]
        if not r["url"]:
            return escape(key)
        return f'<a href="{escape(r["url"],quote=True)}">{escape(key)}</a>'
    bibliography=''.join(f'<li>{citation(k)} · {escape(r["document"])} — {escape(r["locator_note"])}</li>' for k,r in refs.items())
    sides={r['candidate_folio']:r for r in rows('FOLIOS_15.csv')}
    excerpts={r['verse_id']:r for r in rows('WHISH_EXCERPTS_15.csv')}
    def scan_link(side):
        r=sides[side]
        return (f'<a href="{escape(r["preview"])}">Leaf {escape(side)} · '
                f'capture {r["capture"]}, {r["half"]}</a>')
    folios=''.join(f'<li>{scan_link(side)}</li>' for side in sides)
    links=[]
    for ch in chapters:
        n=int(ch['chapter']); fname=f'ss-chapter-{n:02d}.html'
        sname,ename=map(escape,(ch['name_sanskrit'],ch['name_english']))
        links.append(f'<a class="chapter-link" href="{fname}"><b>{n}. {sname}</b><span>{ename}</span><small>{ch["verses"]} verses · {ch["accuracy09_operation_links_passed"]} operation links passed · {sum(v["verse_id"] in readings for v in verses if int(v["chapter"])==n)} working readings reviewed</small></a>')
        content=[]
        for v in (v for v in verses if int(v['chapter'])==n):
            vid=escape(v['verse_id']); deva=escape(v['devanagari_display_from_raw_iast']); iast=escape(v['sanskrit_iast_raw']); fs=escape(v['formula_ids'] or 'Not explicitly linked in recovered corpus'); status=escape(v['accuracy11_decision'].replace('_',' ').title()); topic=escape(v['topic']); note=escape(v['corpus_reading_note']); correction=escape(v['sanskrit_iast_corpus_correction']); loc=escape(v['independent_witness_location'])
            if v['verse_id'] in impact:note += (' · ' if note else '')+escape(impact[v['verse_id']])
            cx=context.get(v['verse_id'])
            if cx:
                fs=escape('Originally unlinked; '+(cx['supplemental_formula_ids'] or 'context only'))
                note += (' · ' if note else '')+escape(cx['review_note'])
            selection = ''
            if vid in readings:
                r = readings[vid]
                selection = (f'<p><strong>Selected Sanskrit contexts</strong></p>'
                             f'<p>{escape(r["selected_contexts"])}</p><p>{escape(r["reason"])}</p>')
            if vid in penn:
                m=penn[vid]
                selection += (f'<p><a href="{escape(m["image"])}">Penn Ms. Coll. 390 Item 1817, fol. {escape(m["folio"])}</a>'
                              f' · {escape(m["reading"])} · {escape(m["assessment"])}</p>')
            if vid in excerpts:
                record=excerpts[vid]
                selection += (f'<p>Whish catalogue · {citation("WC")} · {escape(record["source"])} · '
                              f'{escape(record["comparison"])} Candidate location · {scan_link(record["side"])}</p>')
            for item in variants:
                if item['verse_id']==vid:
                    sources=' · '.join(citation(k) for k in item['reference_ids'].split())
                    selection += (f'<p>Catalogue excerpt · {sources} · {escape(item["locator"])} · '
                                  f'{escape(item["reading"])} · {escape(item["assessment"])}</p>')
            apparatus=(f'<p class="footnote">{status} · {loc} · Prior edition decision {escape(v["accuracy10_selected_edition"])}</p>{selection}'
                       +(f'<p>Archive correction: <span lang="sa-Latn">{correction}</span></p>' if correction else '')
                       +(f'<p class="footnote">{note}</p>' if note else ''))
            content.append(f'<article class="verse" id="{vid}" data-verse-id="{vid}" data-chapters="{n}"><h2>{vid} · {topic}</h2>'
                           f'<div class="verse-manuscript"><p class="sanskrit" lang="sa-Deva">{deva}</p><p class="iast" lang="sa-Latn">{iast}</p></div>'
                           +translation_panel(translations[vid])+formula_panel(v,formula_index,formula_context)
                           +commentary_panel(v,chapter_evidence,reference_index,whish,loci,apparatus)+'</article>')
        prev=f'<a href="ss-chapter-{n-1:02d}.html">Previous chapter</a>' if n>1 else ''
        nxt=f'<a href="ss-chapter-{n+1:02d}.html">Next chapter</a>' if n<14 else ''
        doc=f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{n}. {sname} · Native SS</title><link rel="stylesheet" href="style.css"></head><body><header><div class="wrap"><nav><a href="index.html#corpus">Sanskrit verses</a><div>{prev}{nxt}</div></nav><div class="hero"><h1>{n}. {sname}</h1><p>{ename} · {ch['verses']} verses</p></div></div></header><main class="wrap reader"><p class="panel">Sanskrit IAST is the recovered corpus; Devanagari is mechanically transliterated. No chapter is critically certified. The full verse preserves the archive. Every verse has an English reading, linked formula register and commentary evidence. Burgess OCR is provisional; scan-damaged locations use explicitly labeled working translations from the retained Sanskrit. The apparatus retains the alternatives. <a href="https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/html/sa_sUryasiddhAnta.htm">Numbered text witness (GRETIL, Yano 2020)</a>.</p>{''.join(content)}<div class="chapter-nav">{prev}<a href="index.html#corpus">All 14 chapters</a>{nxt}</div></main><footer><div class="wrap">Native SS · Precision and accuracy ledger</div></footer></body></html>'''
        (out/fname).write_text(doc,encoding='utf-8')
    dls=' · '.join(f'<a href="data/accuracy-{name}">{escape(label)}</a>' for name,label in downloads)
    independent=json.loads((ROOT/'SUMMARY_20.json').read_text())
    stations=json.loads((ROOT/'STATION_SUMMARY_20.json').read_text())
    matches=sum(v for k,v in summary['collation'].items() if 'MATCH_NORMALIZED' in k)
    scope=summary['formula_scope']; exact=scope['EXACT_DECLARED_ARITHMETIC']; proc=scope['DECLARED_PROCEDURE']; partial=scope.get('TEXTUAL_CONSTRUCTION',0)
    return f'''<section id="accuracy" class="section"><h2>Precision and accuracy</h2><p><a href="whish.html">Open Whish 12 transcription desk</a></p><p>500 Sanskrit verse records · 125 formula groups · 40 atomic rules · 171 parameters.</p><div class="panel"><h3>Independent SS calculations</h3><p>{independent["chapter_reference_assertions"]} representative arithmetic assertions across all 14 chapters; {independent["motion_samples"]} derivative comparisons; {stations["transitions"]} sampled station transitions, including {stations["knot_sign_changes"]} table-segment changes. {independent["event_crossings"]} independently checked longitude/station brackets and {independent["native_events"]} native syzygy/pāta cases. Independent empirical observations: 0. Physical and manuscript certification remain open.</p></div><div class="grid"><div class="panel"><h3>Formula implementation</h3><ul><li>{exact} exact declared arithmetic groups</li><li>{proc} declared-input procedures</li><li>{partial} partially specified textual constructions</li></ul><p>All 14 chapter routes execute 125 groups through 145 operations, with {summary['source_v9_validation']['chapter_operation_link_passes']} chapter-operation fixture passes and {summary['source_v9_validation']['atomic_rule_fixture_passes']} atomic-rule checks. Declared inputs and prior physical and boundary limits remain; independent sky accuracy is not certified.</p></div><div class="panel"><h3>Sanskrit and commentary evidence</h3><p>{summary['source_v11_text']['working_selections']} working readings across {summary['source_v11_text']['sites']} disputed sites. The other 426 records retain prior normalized agreements or edition decisions. Direct image checks cover {len(penn)} passages in I–IV. All chapters remain open for critical authentication and independent observation.</p><p>Corroboration of digitized editions and commentary is not independent manuscript authentication.</p></div><div class="panel"><h3>Evidence and downloads</h3><p class="accuracy-downloads">{dls}</p></div></div><p>{citation("W")} · Whish MS 12, both volumes (178 MB PDF). All 304 PDF pages are indexed. Six verses have catalogue comparisons. No chapter has full manuscript or observational certification.</p><details id="whish"><summary>Whish 12(1) · 44 candidate leaf sides</summary><p>Open each image and use the indicated half. The proposed order runs backwards through the scan. The catalogue records an additional passage after XIV.27 on 21v. Its numbering remains open.</p><ol>{folios}</ol></details><details id="references"><summary>Documents and manuscript references ({len(refs)})</summary><ol>{bibliography}</ol></details><h3 class="reader-heading">Sanskrit chapter reader</h3><div class="chapter-list">{''.join(links)}</div></section>'''
