"""Build the SS research atlas from the same committed evidence as the chapter reader."""
import csv
import json
import re
import shutil
from html import escape
from pathlib import Path
from urllib.parse import quote, urlsplit
from collections import Counter
from issue_ledger import build_issues
import commentaries
from obliquity_atlas import GROUP as OBLIQUITY_GROUP, ITEMS as OBLIQUITY_ITEMS, build_pages as build_obliquity_pages
from reader_data import (reference_class, equation_html, REFERENCE_PUBLIC_ALTERNATE, TRANSLATIONS, records)

ROOT = Path(__file__).resolve().parents[1]
LEDGER = ROOT / 'research' / 'ss-accuracy'
REPO = 'https://github.com/JayaKumarPommala/native-ss'
BRANCH = 'feature/native-ss-engine-optimization'
BLOB = f'{REPO}/blob/{BRANCH}/'

def rows(name):
    with (LEDGER / name).open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))

def json_data(name):
    return json.loads((LEDGER / name).read_text(encoding='utf-8'))

def e(value):
    return escape(str(value), quote=True)

def human(value):
    return str(value).replace('_', ' ').capitalize()

def num(value):
    return f'{int(value):,}'

def link(url, label):
    return f'<a href="{e(url)}">{e(label)}</a>'

def verse_links(text):
    return ' · '.join(link('#' + s, s) if re.fullmatch(r'SS\.\d+\.\d+', s) else e(s)
                      for s in re.split(r';\s*', text) if s)

def page(key, title, content, intro='', group=''):
    return (f'<section class="atlas-page" id="{e(key)}" data-title="{e(title)}" data-group="{e(group)}">'
            f'<div class="page-heading"><h1>{e(title)}</h1>'
            + (f'<p>{e(intro)}</p>' if intro else '') + '</div>' + content + '</section>')

def panel(title, content, cls=''):
    return f'<article class="atlas-panel {cls}"><h2>{e(title)}</h2>{content}</article>'

def metric(value, label):
    return f'<div class="atlas-metric"><strong>{e(value)}</strong><span>{e(label)}</span></div>'

def navcard(title, desc, href, tagline, symbol):
    return (f'<a class="topic-card" href="{e(href)}"><span class="topic-icon" aria-hidden="true">{e(symbol)}</span>'
            f'<h3>{e(title)}</h3><p>{e(desc)}</p><div class="card-foot"><span>{e(tagline)}</span><span aria-hidden="true">↗</span></div></a>')

def callout(title, message):
    return f'<aside class="atlas-callout"><strong>{e(title)}</strong><p>{e(message)}</p></aside>'

def filter_form(target, label, count, options=None):
    select = ''
    if options:
        select = f'<label for="{target}-select">Chapter</label><select id="{target}-select" data-chapter-for="{target}"><option value="">All chapters</option>' + ''.join(f'<option value="{i}">{i}. {e(n)}</option>' for i,n in options) + '</select>'
    return (f'<div class="filter-bar"><div><label for="{target}-query">{e(label)}</label><input type="search" id="{target}-query" data-filter-for="{target}" placeholder="Type to filter records…"></div>{select}'
            f'<span class="result-count" data-count-for="{target}" role="status">{count:,} records</span></div>')

def row_fields(row, fields):
    items=[]
    for key,label in fields:
        if row.get(key):
            value = verse_links(row[key]) if key=='verse_ids' else e(row[key])
            items.append(f'<dt>{e(label)}</dt><dd>{value}</dd>')
    return '<dl class="record-fields">'+''.join(items)+'</dl>'

def report_url(path, target):
    # The audit reports are committed project documentation; resolve their relative links
    # against the corresponding source path, never emit executable links.
    if target.startswith('#'):
        return target
    parsed=urlsplit(target)
    if parsed.scheme:
        return target if parsed.scheme in ('https','http') else '#'
    if parsed.netloc:
        return '#'
    from posixpath import normpath
    base=path.relative_to(ROOT).parent.as_posix()
    return BLOB+quote(normpath(base+'/'+parsed.path), safe='/')+('#'+parsed.fragment if parsed.fragment else '')

def inline(text, path):
    # Escape source text first; render only the explicitly supported Markdown spans.
    chunks=[]
    pattern=r'(`[^`\n]+`|\[[^\]\n]+\]\([^)\n]+\)|\*\*[^*\n]+\*\*)'
    for i,part in enumerate(re.split(pattern,text)):
        if i%2==0: chunks.append(e(part))
        elif part.startswith('`'): chunks.append('<code>'+e(part[1:-1])+'</code>')
        elif part.startswith('**'): chunks.append('<strong>'+e(part[2:-2])+'</strong>')
        else:
            m=re.fullmatch(r'\[([^\]]+)\]\(([^)]+)\)',part)
            chunks.append(link(report_url(path,m[2]),m[1]) if m else e(part))
    return ''.join(chunks)

def markdown(path):
    """Small safe renderer for the repo's Markdown subset; original remains downloadable."""
    lines=path.read_text(encoding='utf-8').splitlines()
    out=[]; i=0
    while i<len(lines):
        line=lines[i]
        if not line.strip(): i+=1; continue
        if line.startswith('```'):
            i+=1; block=[]
            while i<len(lines) and not lines[i].startswith('```'):
                block.append(lines[i]);i+=1
            out.append('<pre><code>'+e('\n'.join(block))+'</code></pre>');i+=1;continue
        m=re.match(r'^(#{1,6})\s+(.+)',line)
        if m:
            level=min(6,len(m[1])+2)
            out.append(f'<h{level}>{inline(m[2],path)}</h{level}>');i+=1;continue
        if line.startswith('|') and i+1<len(lines) and re.match(r'^\|\s*:?-+',lines[i+1]):
            split=lambda x:[p.strip() for p in x.strip().strip('|').split('|')]
            headers=split(line);i+=2; tr=[]
            while i<len(lines) and lines[i].startswith('|'):
                cols=split(lines[i])
                tr.append('<tr>'+''.join(f'<td data-label="{e(headers[k] if k<len(headers) else "")}">{inline(v,path)}</td>' for k,v in enumerate(cols))+'</tr>');i+=1
            out.append('<div class="table-wrap"><table><thead><tr>'+''.join('<th scope="col">'+inline(h,path)+'</th>' for h in headers)+'</tr></thead><tbody>'+''.join(tr)+'</tbody></table></div>')
            continue
        if re.match(r'^\s*[-*]\s+',line):
            li=[]
            while i<len(lines) and re.match(r'^\s*[-*]\s+',lines[i]):
                item=re.sub(r'^\s*[-*]\s+','',lines[i]);i+=1
                while i<len(lines) and lines[i].startswith('  ') and not re.match(r'^\s*[-*]\s+',lines[i]):
                    item+=' '+lines[i].strip();i+=1
                li.append('<li>'+inline(item,path)+'</li>')
            out.append('<ul>'+''.join(li)+'</ul>');continue
        if line.startswith('>'):
            q=[]
            while i<len(lines) and lines[i].startswith('>'):
                q.append(inline(lines[i][1:].strip(),path));i+=1
            out.append('<blockquote>'+'<br>'.join(q)+'</blockquote>');continue
        p=[line];i+=1
        while i<len(lines) and lines[i].strip() and not re.match(r'^(#|\x60\x60\x60|\||>|\s*[-*]\s+)',lines[i]):
            p.append(lines[i]);i+=1
        out.append('<p>'+inline(' '.join(p),path)+'</p>')
    return ''.join(out)

def report_block(path, title):
    return (f'<details class="report"><summary>{e(title)}</summary><div class="report-body">'
            f'<p class="muted">{link(BLOB+path.relative_to(ROOT).as_posix(),"Original Markdown on GitHub")}</p>'
            + markdown(path) + '</div></details>')

def build_atlas(out, accuracy_html):
    summary=json_data('LEDGER_SUMMARY.json')
    stats=json_data('SUMMARY_20.json')
    stations=json_data('STATION_SUMMARY_20.json')
    chapters=rows('CHAPTER_STATUS.csv'); formulas=rows('MASTER_FORMULA_LEDGER.csv')
    atoms=rows('MASTER_ATOMIC_RULE_LEDGER.csv'); params=rows('PARAMETER_LEDGER.csv')
    refs=rows('REFERENCES_15.csv')
    expected=(14,500,125,40,171)
    assert (len(chapters),sum(int(c['verses']) for c in chapters),len(formulas),len(atoms),len(params))==expected
    validate=summary['source_v9_validation']
    chapter_options=[(i+1,c['name_sanskrit']) for i,c in enumerate(chapters)]
    groups=[
        ('Start here',[('overview','Overview'),('foundation','Mathematical foundation'),('architecture','Engine & architecture'),('geometry','Celestial geometry')]),
        (OBLIQUITY_GROUP, OBLIQUITY_ITEMS),
        ('Interactive workflows',[('clock','Sector clock'),('birth','Birth date & time search'),('time','Historical date & time zones'),('examples','JSON requests & CLI')]),
        ('Formulas',[('formulas','All formulas by chapter')]+[(f'formulas-chapter-{int(c["chapter"]):02d}',c['chapter']+'. '+c['name_sanskrit']) for c in chapters]+[('atomic','Atomic rules'),('parameters','Source parameters')]),
        ('Sanskrit verses',[('corpus','All 500 verses by chapter')]+[(f'chapter-{int(c["chapter"]):02d}',c['chapter']+'. '+c['name_sanskrit']) for c in chapters]+[('manuscript','Whish MS 12 & textual review')]),
        (commentaries.GROUP, commentaries.ITEMS),
        ('Research & validation',[('issues','Issue ledger'),('accuracy','Accuracy & validation'),('benchmarks','Historical benchmarks'),('diagnostics','Diagnostics & failure analysis'),('research','Research audit reports')]),
        ('References',[('library','Source documents & audit status'),('reference-gaps','Unavailable & incomplete sources'),('reference-downloads','Evidence & data downloads'),('repository','Repository & reproduction')])]
    pages=[]
    overview_cards=[
        ('Commentaries','Read the Sanskrit glosses, trace Kali day zero and compare dated eclipses.','#commentaries','Text and chronology','क'),
        ('Kāntipura · Viṣṭi at sunrise','Check the 11-minute gap between the change of karaṇa and the copying watch. Compare dated commentary manuscripts.','#kantipura','Commentaries','◴'),
        ('Issue ledger','Search fixes and open questions by source, cause and result. Compare solar readings from 1400 to 2026.','#issues','Research & validation','☷'),
        ('Mathematical foundation','Epoch, revolution counts, ahargaṇa and native jyā arithmetic.','#foundation','SS I–III','∑'),
        ('Sector clock','Rotate Earth-centered graha needles and inspect stellar alignments.','#clock','Interactive','◉'),
        ('Celestial geometry','Graha-kakṣā, śīghrocca, vikṣepa and obliquity derived from SS.','#geometry','Native rules','△'),
        ('Obliquity','Astronomer-by-astronomer source values, observations, derivations and Swiss comparison.','#obliquity','Historical & physical research','ε'),
        ('Formulas by chapter','Read all source formulas grouped into the fourteen chapters, with their expressions, inputs, outputs and evidence.','#formulas',num(len(formulas))+' unique formulas','≡'),
        ('Sanskrit verses','Read every indexed verse with Devanagari, IAST, English translation, linked formulas and commentary evidence.','#corpus','500 records','अ'),
        ('Birth workflow','Full and partial observation JSON, phase families and inverse search.','#birth','23-constraint example','⌚'),
        ('Manuscript research','Whish MS 12 transcription, retained variants and catalogue evidence.','#manuscript','Textual evidence','▤'),
        ('Accuracy & validation','Independent source arithmetic, chapter coverage and validation limits.','#accuracy',num(stats['chapter_reference_assertions'])+' assertions','✓'),
        ('Historical benchmarks','Archived end-to-end timings and exact output parity.','#benchmarks','OPT02–04','◷'),
        ('Diagnostics','Logger events, exclusion counts, failure classifications and reproducibility.','#diagnostics','Trace & replay','⚙'),
        ('References','Source editions, audited evidence, unavailable manuscripts and data downloads.','#library',num(len(refs))+' references','▣')]
    pages.append(f'''<section class="atlas-page" id="overview" data-title="Overview" data-group="Start here">
    <div class="atlas-hero"><div class="hero-copy"><p class="eyebrow">Sūrya Siddhānta · Research atlas</p><h1>Native Sūrya Siddhānta</h1><p>Explore the fourteen chapters, original Sanskrit computational rules, native planetary clocks, source-derived geometry, inverse birth workflow and reproducible accuracy research. Navigate every section from this homepage.</p><div class="hero-actions"><a class="action primary" href="#clock">Open sector clock</a><a class="action outline" href="#corpus">Read Sanskrit chapters</a></div></div><div class="hero-sky" aria-hidden="true"><span class="hero-orbit a"></span><span class="hero-orbit b"></span><span class="hero-orbit c"></span><span class="hero-earth"></span><i class="hero-sun"></i><i class="hero-moon"></i><i class="hero-planet"></i></div></div>
    <div class="atlas-metrics">{''.join(metric(num(v),label) for v,label in zip(expected,['Chapters','Sanskrit verse records','Formula groups','Atomic rules','Source parameters']))}</div>
    <div class="section-heading"><h2>Explore the research</h2><p>Source-first mathematics, executable workflows, and separate evidence gates.</p></div>
    <div class="topic-grid">{''.join(navcard(*c) for c in overview_cards)}</div>
    {callout('Model scope','Only Sūrya Siddhānta and its commentary tradition are used for the native astronomical model. Comparative historical and external physical obliquity research are separately labeled. The baseline and constants are unchanged. Declared-input execution and independent source arithmetic are not empirical astronomical accuracy or complete manuscript authentication.')}
    </section>''')
    pages.extend(commentaries.build_pages(out, rows, page, panel, metric, link, callout, verse_links, navcard))
    pages.append(page('issues','Issue ledger',build_issues(ROOT,out,rows,link,BLOB,metric,verse_links,report_block),
                      'Trace fixes, source readings and unresolved questions to their evidence.','Research & validation'))
    foundation = '''<div class="atlas-metrics">'''+metric('4,320,000','Solar years / mahāyuga')+metric('1,577,917,828','Civil days / mahāyuga')+metric('3,438','Trijyā radius')+metric('24°','SS tabular obliquity')+'''</div>
    <div class="two-col">'''+panel('Native epoch & phase','<p>Chapter I separates the creation interval, the Kali origin, the phase of the lunar apsis and the signed revolutions of the node. Signed fractional civil days are preserved.</p><div class="equation">λ(t) = (λ₀ + 360 × R × t/P) mod 360</div><p>P = 1,577,917,828 civil days per mahāyuga. Kalpa references use 1,000 times that period. R and λ₀ are source-specific, not fitted.</p>')+panel('Native trigonometry','<p>SS II.17–22 and II.32–33 define the jyā table and inverse arc recovery; GRETIL number words and Raṅganātha recurrence remain separate witnesses.</p><div class="equation">ε = 22°30′ + (1397 − 1315)/(1520 − 1315) × 3°45′ = 24°</div><p>Continuous arcsin of 1397/3438 is 23.9751819037°. It is an alternate interpretation, not a tilt derived from an epoch.</p>')+'''</div>'''
    foundation+=report_block(LEDGER/'NATIVE_EPOCH_AUDIT_V1.md','Complete native epoch & phase audit')
    pages.append(page('foundation','Mathematical foundation',foundation,'Original time units, revolutions, phases and the two named jyā witnesses.','Start here'))
    architecture = panel('Execution pipeline','<div class="pipeline atlas-pipeline">'+''.join(f'<div class="step"><b>{e(x)}</b><small>{e(y)}</small></div>' for x,y in [('Input','Witness, time, location and explicit observations'),('Native phase','Signed civil days and exact revolution fractions'),('Corrections','Manda, śīghra, node and vikṣepa'),('Projection','Declared longitude frame and geometry'),('Validation','Replay, bounds, status and JSON outputs')])+'</div><p>The full engine is Python/native source code; the static site runs a separate tested JavaScript screen. Existing baseline and data are frozen.</p>')
    architecture+=panel('Source profiles','<p>The chapter API distinguishes declared arithmetic, declared-input procedures, and independent evidence. <code>chapter_manifest</code>, <code>chapter_execute</code> and <code>engine_execute</code> use explicit dependencies; V20 adds independent source-motion and event procedures.</p><pre><code>'+e('{"mode":"source_accuracy","profile":"SS_SOURCE_RULES_V9","operation":"eclipse_magnitude","arguments":{"eclipsed_arcmin":"32","occulter_arcmin":"80","latitude_arcmin":"24"}}')+'</code></pre><p>'+link(BLOB+'optimized/ss_accuracy/api.py','Source accuracy API')+' · '+link(BLOB+'optimized/solver_v4.py','JSON entry point')+'</p>')
    architecture+=panel('Implementation register',f'<div class="atlas-metrics">{metric(num(validate["api_operators"]),"V9 API operators")}{metric(num(validate["chapter_operation_link_passes"]),"Chapter-operation fixture passes")}{metric(num(validate["atomic_rule_fixture_passes"]),"Atomic route checks")}</div><p>All 125 source groups have executable bindings, with declared inputs. Textual and observational certification remain distinct.</p><p>{link("#formulas","Browse all formula groups")}</p>')
    pages.append(page('architecture','Engine & architecture',architecture,'Native computation separated from input conversion, geometry and evidence tests.','Start here'))
    geometry = '''<div class="two-col">'''+panel('Obliquity & reference frame','<p class="sanskrit" lang="sa">परमापक्रमज्या तु सप्तरन्ध्रगुणेन्दवः ।<br>तद्गुणा ज्या त्रिजीवाप्ता तच्चापं क्रान्तिरुच्यते ॥ २८ ॥</p><p>SS II.28 fixes the maximum declination jyā. The tabular mode gives exactly 24°. The alternate 23.9751819° mode is explicit.</p><p>SS III.9–12 ayana depends on elapsed native time; tilt does not. The two supported signs remain explicit.</p>')+panel('Graha-kakṣā & true longitude','<p>Chapter XII circumferences distinguish mean rotors and śīghrocca. The final śīghra longitude is already geocentric. No second geocentric correction is introduced.</p><p>Vikṣepa and both additive and spherical declinations are independently labeled. Normalized projection rings are not physical distances.</p>')+'''</div>'''
    geometry+=report_block(LEDGER/'GEOMETRY_FRAME_AUDIT_V1.md','Complete geometry & frame audit')
    native_details=panel('Historical obliquity · independent gnomon reconstruction','<p>SS III.8, 13–18: signed meridian shadow angles at opposite solstices determine tilt without assuming site latitude or the fixed 1397 jyā. The original source gives 24° across its native epochs; independently authenticated dated shadows remain unavailable in the reviewed evidence.</p>'+equation_html('z = inverse_jyā(3438 s / √(g² + s²)); ε = (z_S − z_N) / 2; φ = (z_S + z_N) / 2')+'<p>'+link('data/OBLIQUITY_EPOCHS_V1.csv','All 11,945 native epoch boundaries (CSV)')+' · '+link('data/OBLIQUITY_EVIDENCE_V1.csv','15 source evidence entries (CSV)')+' · '+link('examples/ss_obliquity_history.json','Example JSON')+'</p>')
    native_details+=report_block(LEDGER/'OBLIQUITY_HISTORY_V1.md','Independent historical obliquity and all SS epochs')
    external=ROOT/'research'/'physical-obliquity'
    physical=json.loads((external/'COMPARISON_SUMMARY.json').read_text(encoding='utf-8'))
    physical_bench=physical['benchmarks']
    result_rows=[]
    for label,grid,method in (('1500–2030 CE, annual','modern_1500_2030','laskar1986'),
                              ('5000 BCE–2030 CE, annual','historical_5000bce_2030','laskar1986'),
                              ('±10,000 Julian years, annual','polynomial_full_domain','laskar1986'),
                              ('±200,000 Julian years, 100-year steps','long_period_swiss_domain','la2004_reduced')):
        values=physical_bench[grid][method]
        cells=(('Grid',label),('Model','Laskar 1986' if method=='laskar1986' else 'La2004 reduced'),
               ('Samples',num(values['count'])),('RMSE (arcsec)',f"{values['rmse_arcsec']:.6f}"),
               ('Max (arcsec)',f"{values['max_abs_arcsec']:.6f}"))
        result_rows.append('<tr>'+''.join(f'<td data-label="{e(k)}">{e(v)}</td>' for k,v in cells)+'</tr>')
    physical_table='<div class="table-wrap"><table><thead><tr><th>Grid</th><th>Model</th><th>Samples</th><th>RMSE (arcsec)</th><th>Max (arcsec)</th></tr></thead><tbody>'+''.join(result_rows)+'</tbody></table></div>'
    physical_details=panel('External physical obliquity · Swiss comparison',
        '<p>Separate opt-in research, not a modification of SS. Laskar 1986 implements the published physical secular polynomial; La2004 supplies a coarser long-period approximation. Both are evaluated independently of the Swiss API, not fitted to it.</p>'
        +equation_html('u = (JD_TT − 2451545.0) / 3652500')+equation_html('ε(u) = Σ cᵢ uⁱ / 3600')
        +physical_table+'<p>Comparison is mean-to-mean, at the same TT epochs. Swiss 2.10.03 uses the Vondrák model, which shares earlier La93 scientific lineage; neither model is an independent historical observation. No physical extrapolation through the kalpa.</p>'
        +'<p>'+link('data/COMPARISON_SUMMARY.json','Complete results (JSON)')+' · '+link('data/HISTORICAL_KEY_EPOCHS.csv','Selected historical dates (CSV)')+' · '+link('data/ANNUAL_1500_2030.csv','Annual 1500–2030 (CSV)')+' · '+link('data/POLYNOMIAL_CENTURY_GRID.csv','Century grid (CSV)')+' · '+link('data/LONG_PERIOD_MILLENNIUM_GRID.csv','Millennium grid (CSV)')+' · '+link('data/SS_NATIVE_SUPPORTED_EPOCHS.csv','45 in-domain native boundaries (CSV)')+' · '+link('examples/physical_obliquity_research.json','Optional research JSON')+'</p>')
    physical_details+=report_block(external/'PHYSICAL_OBLIQUITY_V1.md','Physical law, benchmark, epoch coverage and references')

    geometry+=panel('Obliquity research','<p>The detailed material now has its own main menu, with a separate page for each astronomer, source and derived results.</p><p>'+link('#obliquity','Obliquity research chronology')+' · '+link('#obliquity-ss','Native SS obliquity')+' · '+link('#obliquity-derived','Historical law and Swiss comparison')+' · '+link('#obliquity-laskar','External physical research')+'</p>')
    geometry+=report_block(LEDGER/'SKY_GEOMETRY_WORKFLOW_V1.md','Three-shell workflow & star projection')
    pages.append(page('geometry','Celestial geometry',geometry,'Earth-centered directions across planets and the Chapter VIII source stars.','Start here'))
    pages.extend(build_obliquity_pages(ROOT,page,panel,metric,link,callout,equation_html,report_block,
                                          native_details,physical_details))
    pages.append(page('clock','Interactive sector clock','<div class="section-actions"><a class="action primary" href="sector-clock.html">Open standalone clock ↗</a></div><iframe class="atlas-frame clock-frame" title="Native Sūrya Siddhānta interactive sector clock" data-src="sector-clock.html" loading="lazy"></iframe>'+callout('Browser scope','The browser screens four constraint types in UTC, capped at 300,000 visited intervals. The full Python workflow supports broader inputs and rational replay. A compatible interval is conditional on the model.'),'Inspect all nine graha needles, source stars, the 1500–2030 timeline and inverse JSON search.','Interactive workflows'))
    birth = panel('Full inverse workflow','<p>Input geocentric observations, nakṣatra/pāda, rāśi, longitude, latitude, relative geometry, tithi, star references, site coordinates and other explicit constraints; search across a declared historical range. The coupled sector-clock strategy intersects phase families before source-defined interval screening.</p><p>Use the available synthetic 23-constraint and source geometry examples. The model returns all compatible windows, residuals, uncertainty and diagnostics; it does not force a date.</p><p>'+link('#examples','Open all input JSON formats')+' · '+link('#clock','Try the browser search')+'</p>')
    birth+=report_block(LEDGER/'BIRTH_WORKFLOW_V1.md','Birth workflow — full specification')
    birth+=report_block(LEDGER/'SECTOR_CLOCK_WORKFLOW_V1.md','Sector-clock inversion — full specification')
    pages.append(page('birth','Birth date & time search',birth,'From input planetary and stellar constraints to conditional dates and candidate windows.','Interactive workflows'))
    time=panel('Calendar and time-zone conversion','<p>Gregorian and Julian dates, UTC, fixed offsets (IST, EST, PST), IANA zones and local mean time are available in the Python workflow. Historical offset and skipped/repeated-time qualifications are preserved; the static clock uses only UTC. No time-zone rule changes celestial parameters.</p><p>'+link('#examples','See historical request JSON')+'</p>')+report_block(LEDGER/'BIRTH_TIME_CONVERSIONS_V1.md','Calendar and time-conversion specification')
    pages.append(page('time','Historical date & time zones',time,'Input and presentation conversions are independent from native planetary motion.','Interactive workflows'))
    example_dir=out/'examples';example_dir.mkdir(exist_ok=True)
    ex=[]
    for name,title in [
        ('birth_workflow_request.json','Full birth workflow'),('birth_workflow_partial.json','Partial observations'),
        ('birth_workflow_complete_23_constraints.json','Complete 23-constraint request'),('birth_workflow_sector_clock.json','Sector-clock 23-constraint request'),
        ('birth_workflow_source_geometry.json','Source geometry 24-constraint request'),('birth_workflow_all_timezones.json','All requested clock representations'),
        ('time_conversion_historical.json','Standalone historical conversion'),('birth_workflow_geometry.json','Birth request with geometry'),
        ('sky_geometry_observations.json','Date-free sky geometry'),('ss_geometry_trace.json','Standalone geometry trace'),
        ('ss_instruments_synthetic.json','Synthetic gnomon and water clock readings at two sites'),
        ('ss_manda_karna.json','Parameśvara’s lunar distance construction'),
        ('ss_lunar_reverse.json','Lunar reverse calculation and observation audit'),
        ('ss_lunar_amplitudes.json','Lunar amplitudes and the 1860 eclipse projection'),
        ('ss_lunar_axes.json','Evection, solar and nodal phases, lunar inclination and eclipse projection'),
        ('ss_lunar_orbit.json','Moon, moving apsis, node, latitude and tithi timing'),
        ('ss_solar_clock.json','Solar clock, changing declination and Earth-centred relative motion'),
        ('ss_kapala.json','Gold pin, bowl throughput and day/night count ratios'),
        ('ss_instruments.json','Laṅkā rising times, gnomon readings, globe and water clock'),
        ('ss_inference.json','SS-only motion, latitude, apparent disks and inverse rising times'),
        ('ss_gati.json','Eight motions, orbital inclination and the lunar declination envelope'),
        ('ss_dynamics.json','Mean-circle geometry, solar and lunar moments and the tilt envelope'),
        ('ss_attraction.json','Earth attraction, planetary motion and multi-epoch tilt tests'),
        ('ss_obliquity_history.json','Independent solstice shadow and native epoch audit'),('ss_obliquity_inverse.json','SS-only maximum-declination and ayana inverse'),('physical_obliquity_research.json','External physical obliquity research (TT)'),('ss_accuracy09_all_operations.json','All registered V9 operations')]:
        source=ROOT/'examples'/name; assert source.is_file(),name
        validated=json.loads(source.read_text(encoding='utf-8'))
        shutil.copyfile(source,example_dir/name)
        ex.append(f'<details class="report"><summary>{e(title)}</summary><div class="report-body"><div class="section-actions"><a class="action secondary" href="examples/{e(name)}" download>Download JSON</a><button class="action secondary" data-copy="{e(name)}">Copy JSON</button></div><pre id="{e(name)}"><code>{e(json.dumps(validated,ensure_ascii=False,indent=2))}</code></pre></div></details>')
    examples=panel('Run the native engine','<pre><code>'+e('python -m pip install -r requirements.txt\npython optimized/solver_v4.py --input examples/birth_workflow_complete_23_constraints.json --output /tmp/birth.json\nbash run_ss_only_checks.sh')+'</code></pre><p>The examples use synthetic or explicitly declared model inputs; they are not certified historical dates.</p>')+''.join(ex)
    pages.append(page('examples','Input JSON & command line',examples,'Complete, partial, geometry, native sector-clock and historical conversion request examples.','Interactive workflows'))
    # One source formula identity, one display entry for each declared chapter link.
    # Cross-chapter entries keep their original formula ID and shared provenance.
    memberships={r['formula_id']:tuple(sorted({int(n) for n in re.findall(r'\d+',r['chapters'])})) for r in formulas}
    assert all(m and all(1<=n<=14 for n in m) for m in memberships.values())
    membership_count=sum(map(len,memberships.values()))
    def formula_sort(r,n):
        numbers=[int(v) for ch,v in re.findall(r'SS\.(\d+)\.(\d+)',r['verse_ids']) if int(ch)==n]
        return (min(numbers,default=999),r['name'],r['formula_id'])
    chapter_groups=[]
    for c in chapters:
        n=int(c['chapter'])
        linked=sorted((r for r in formulas if n in memberships[r['formula_id']]),key=lambda r:formula_sort(r,n))
        assert len(linked)==int(c['formula_groups_linked']),c['chapter']
        formula_html=[]
        for r in linked:
            fid=r['formula_id']; member=memberships[fid]
            record_id=fid if n==member[0] else f'{fid}--chapter-{n:02d}'
            chapter_verses=';'.join(v for v in r['verse_ids'].split(';') if v.startswith(f'SS.{n}.'))
            shared=''
            if len(member)>1:
                related=' · '.join(link(f'#formulas-chapter-{k:02d}',f'Chapter {k}') for k in member if k!=n)
                shared=f'<p class="formula-shared"><strong>Shared formula:</strong> also listed in {related}. Same source identity, not a separate formula.</p>'
            formula_html.append(f'''<article class="atlas-panel ledger-record" id="{e(record_id)}" data-record data-formula-id="{e(fid)}" data-chapters="{n}"><div class="record-heading"><span class="record-id">{e(fid)}</span><span class="scope">{e(human(r['present_scope']))}</span></div><h3>{e(r['name'])}</h3><p class="muted">Chapter {n} source verses: {verse_links(chapter_verses) or 'See full source references below.'}</p>{shared}<p>{e(r['source_statement_archived'])}</p>{equation_html(r['source_expression_archived'] or 'Declared procedure; see source statement.')}{row_fields(r,[('verse_ids','All source verses'),('inputs','Inputs'),('outputs','Outputs'),('executable_binding','Executable binding'),('archived_notes','Source notes'),('fresh_test_scope','Fixture'),('textual_formula_authentication','Textual status'),('astronomical_validation','Astronomical validation'),('next_gate','Remaining gate')])}</article>''')
        chapter_groups.append(f'''<details class="formula-chapter" id="formulas-chapter-{n:02d}" data-formula-chapter="{n}"><summary><span class="formula-chapter-number">{n:02d}</span><span class="formula-chapter-title"><strong>{e(c["name_sanskrit"])}</strong><small>{e(c["name_english"])}</small></span><span class="formula-count" data-chapter-count>{len(linked)} formulas</span></summary><div class="formula-chapter-body">{''.join(formula_html)}</div></details>''')
    scope=summary['formula_scope']
    formulas_body='<div class="atlas-metrics">'+metric(num(len(formulas)),'Unique formula groups')+metric(num(membership_count),'Chapter-formula links')+metric(num(scope['EXACT_DECLARED_ARITHMETIC']),'Exact declared arithmetic')+metric(num(scope['DECLARED_PROCEDURE']),'Declared procedures')+'</div><p class="muted">The same formula may apply to more than one chapter. It is displayed under each applicable chapter using its original formula ID and is counted only once in the unique total.</p>'+filter_form('formula-records','Find a formula, verse or binding',len(formulas),chapter_options)+'<div class="formula-toolbar"><h2>All fourteen chapters</h2><div><button class="action secondary" type="button" id="expand-formulas">Expand all</button><button class="action secondary" type="button" id="collapse-formulas">Collapse all</button></div></div><div class="formula-chapters" id="formula-records">'+''.join(chapter_groups)+'</div>'
    pages.append(page('formulas','Formulas',formulas_body,'All source formulas, organized by chapter and source verse, with formula groups, expressions, inputs, outputs and remaining evidence gates.','Formulas'))
    atom_html=''.join(f'<article class="atlas-panel ledger-record" data-record><div class="record-heading"><span class="record-id">{e(r["rule_id"])}</span><span class="scope">{e(r["accuracy09_fixture_status"])}</span></div><h2>{e(r["function"])}</h2>'+row_fields(r,[('source_verse_range','Source verse range'),('source_archive','Source archive'),('api_mode','API mode'),('fresh_regression','Regression scope'),('accuracy09_fixture_test','Fixture'),('accuracy09_dispatch','Dispatch'),('source_authentication','Source authentication'),('closure','Closure')])+'</article>' for r in atoms)
    pages.append(page('atomic','Atomic rules',filter_form('atomic-records','Find an atomic rule',len(atoms))+'<div id="atomic-records" class="record-list">'+atom_html+'</div>','Original atomic source operations and fixture routes.','Formulas'))
    param_html=''.join(f'<article class="atlas-panel ledger-record compact" data-record><div class="record-heading"><span class="record-id">{e(r["id"])}</span><span class="scope">{e(r["verse_id"])}</span></div><h2>{e(r["quantity"])}</h2><div class="equation">{e(r["value"])} {e(r["unit"])} {e(r["per"])}</div>'+row_fields(r,[('words','Source number words'),('digits','Digits'),('body_id','Body'),('decode_check','Decode check'),('notes','Notes'),('verse_collation_status','Textual status'),('precision_gate','Precision gate'),('independent_observational_validation','Observational validation')])+'</article>' for r in params)
    pages.append(page('parameters','Source parameters',filter_form('parameter-records','Find a parameter, quantity or verse',len(params))+'<div id="parameter-records" class="record-list">'+param_html+'</div>','All retained values and textual provenance, without constants tuning.','Formulas'))
    translation_counts=Counter(r['status'] for r in records(TRANSLATIONS))
    verse_index='<div class="atlas-metrics">'+metric('14','Chapters')+metric('500','Sanskrit verse records')+metric('500','English readings')+metric('0','Critically certified chapters')+'</div>'
    verse_index+=callout('Reading & evidence scope',f'Each verse includes preserved Sanskrit, an English reading, source-linked formulas (or an explicit no-formula note), and commentary evidence. {translation_counts["OCR_DRAFT"]} Burgess OCR drafts, {translation_counts["OCR_CONTINUITY_REVIEWED"]} continuity-reviewed OCR readings and {translation_counts["SANSKRIT_WORKING_TRANSLATION"]} working Sanskrit translations at scan-damaged loci. None is certified as critical translation or complete Whish authentication.')
    verse_index+='<p class="section-actions">'+link('data/VERSE_READER.md','Translation and evidence provenance')+' · '+link('data/verse_translations.csv','English reading register (CSV)')+'</p>'
    verse_index+= '<div class="chapter-index">'+''.join(f'<a class="chapter-index-row" href="#chapter-{int(c["chapter"]):02d}"><span class="chapter-index-num">{int(c["chapter"]):02d}</span><span class="chapter-index-title"><strong>{e(c["name_sanskrit"])}</strong><small>{e(c["name_english"])}</small></span><span class="chapter-index-count">{e(c["verses"])} verses</span><span aria-hidden="true">›</span></a>' for c in chapters)+'</div>'
    pages.append(page('corpus','Sanskrit verses',verse_index,'All 500 numbered verses of the Sūrya Siddhānta, in chapter order.','Sanskrit verses'))
    verse_total=0
    for i,c in enumerate(chapters):
        n=int(c['chapter']);filename=f'ss-chapter-{n:02d}.html'
        doc=(out/filename).read_text(encoding='utf-8')
        content=doc.split('<main class="wrap reader">',1)[1].split('</main>',1)[0].split('<div class="chapter-nav">',1)[0]
        assert content.count('<article class="verse"')==int(c['verses']),filename
        verse_total+=int(c['verses'])
        content=content.replace('class="verse"','class="verse" data-record').replace('href="index.html#','href="#')
        prev=link(f'#chapter-{n-1:02d}','← Previous chapter') if n>1 else ''
        nxt=link(f'#chapter-{n+1:02d}','Next chapter →') if n<14 else ''
        chapter_body=f'<div class="section-actions">{link("#corpus","All chapters")} · {link(filename,"Standalone chapter page")}</div>'+filter_form(f'chapter-records-{n:02d}','Find a verse, Sanskrit word, translation or formula',int(c['verses']))+f'<div id="chapter-records-{n:02d}" class="verse-list">{content}</div><nav class="chapter-nav">{prev}{link("#corpus","All chapters")}{nxt}</nav>'
        pages.append(page(f'chapter-{n:02d}',f'{n}. {c["name_sanskrit"]}',chapter_body,f'{c["name_english"]} · {c["verses"]} verse records','Sanskrit verses'))
    assert verse_total==500
    manuscript=panel('Whish MS 12','<p>The indexed two-volume manuscript scan has candidate leaf sides and a Grantha transcription workspace. Catalogue comparisons and direct image evidence are partial. All 500 verses are tracked; no claim is made that all 500 have been independently authenticated in Whish MS 12.</p><p>'+link('whish.html','Open standalone transcription desk')+' · '+link('#accuracy','Leaf-side index and authentication status')+'</p>')+'<iframe class="atlas-frame manuscript-frame" title="Whish MS 12 transcription desk" data-src="whish.html" loading="lazy"></iframe>'
    pages.append(page('manuscript','Whish MS 12 & textual review',manuscript,'Manuscript access, Grantha transcription and evidence qualifications.','Sanskrit verses'))
    # Reuse the prior full accuracy homepage verbatim except its wrapper; preserve all legacy downloads and IDs.
    accuracy_html=accuracy_html.replace('<section id="accuracy" class="section">','<section id="accuracy" class="atlas-page" data-title="Accuracy & validation" data-group="Research &amp; validation"><div class="page-heading"><h1>Accuracy &amp; validation</h1><p>Source arithmetic, regression fixtures, manuscript and physical observation gates.</p></div><div class="atlas-metrics">'+metric(num(stats['chapter_reference_assertions']),'Chapter assertions')+metric(num(stats['motion_samples']),'Motion samples')+metric(num(stats['event_crossings']),'Crossing checks')+metric(num(stats['empirical_observations']),'Empirical observations')+'</div>',1)
    chapter_table='<div class="table-wrap"><table><thead><tr><th>Chapter</th><th>Verses</th><th>Operation links passed</th><th>Independent assertions</th><th>Critical certification</th></tr></thead><tbody>'+''.join(
        f'<tr><td data-label="Chapter">{link(f"#chapter-{int(c["chapter"]):02d}",c["chapter"]+". "+c["name_sanskrit"])}</td><td data-label="Verses">{e(c["verses"])}</td><td data-label="Operation links">{e(c["accuracy09_operation_links_passed"])}</td><td data-label="Assertions">{e(stats["by_chapter"][c["chapter"]])}</td><td data-label="Critical certification">Open</td></tr>' for c in chapters)+'</tbody></table></div>'
    station_table='<div class="table-wrap"><table><thead><tr><th>Method</th><th>Matches</th><th>Mean absolute offset (days)</th><th>Maximum offset (days)</th></tr></thead><tbody>'+''.join(f'<tr><td data-label="Method">{e(human(method))}</td><td data-label="Matches">{values["matches"]}</td><td data-label="Mean days">{values["mean_absolute_offset_days"]:.6f}</td><td data-label="Max days">{values["max_absolute_offset_days"]:.6f}</td></tr>' for method,values in stations['methods'].items())+'</tbody></table></div>'
    extra=panel('All chapter validation results',chapter_table)+panel('Motion station source-model comparison',f'<p>{stations["transitions"]} transitions, {stations["common_matches"]} common matched transitions. These are internal source-model comparisons, not observed retrograde timing.</p>'+station_table)
    pages.append(accuracy_html.removesuffix('</section>')+extra+'</section>')
    benchrows=[]; chart=[]; bench_dir=out/'benchmarks';bench_dir.mkdir(exist_ok=True)
    for version in ('opt02','opt03','opt04'):
        p=ROOT/'benchmarks'/version/'full_engine.json';b=json.loads(p.read_text()); med=b['median_seconds'];curr=med[version];base=med['baseline']
        hashes={(r['result_sha256'],r['witness_jsonl_sha256']) for runs in b['runs'].values() for r in runs}
        assert len(hashes)==1
        dest=bench_dir/(version+'-full-engine.json');shutil.copyfile(p,dest)
        benchrows.append(f'<tr><td data-label="Version">{link("benchmarks/"+dest.name,version.upper())}</td><td data-label="Baseline seconds">{base:.3f}</td><td data-label="Optimized seconds">{curr:.3f}</td><td data-label="Speedup">{base/curr:.2f}×</td><td data-label="Result parity">SHA-256 match</td></tr>')
        chart.append(f'<div class="benchmark-row"><strong>{version.upper()}</strong><div><div class="benchmark-track"><span class="baseline-bar" style="width:100%"></span><span>{base:.3f} s baseline</span></div><div class="benchmark-track"><span class="optimized-bar" style="width:{curr/base*100:.2f}%"></span><span>{curr:.3f} s optimized</span></div></div><strong>{base/curr:.2f}×</strong></div>')
    bench=panel('Archived bounded trajectory workload','<p>Median of three runs in each archived comparison: fresh process, imports, seed/screen, workers, interval closures and witness/summary writes. Build and data staging are excluded; this is not an exhaustive mahāyuga search or a benchmark of all later accuracy operations.</p>'+''.join(chart)+'<div class="table-wrap"><table><thead><tr><th>Version</th><th>Baseline (s)</th><th>Optimized (s)</th><th>Speedup</th><th>Result parity</th></tr></thead><tbody>'+''.join(benchrows)+'</tbody></table></div><p>All compared result and witness hashes are identical within each recorded run. Download the JSON records for environment and workload details.</p>')
    bench+=callout('Historical evidence','No new performance benchmark is run by this homepage build. These are archived source-engine timings; accuracy work remains the project priority.')
    pages.append(page('benchmarks','Historical engine benchmarks',bench,'Earlier optimization rounds, with bounded workload scope and exact archived output parity.','Research & validation'))
    diagnostic=panel('Failure classes','<div class="two-col"><div><h3>Completed no match</h3><p>All intervals are excluded within the declared model; inspect the first-exclusion and residual evidence without modifying the SS constants.</p></div><div><h3>Incomplete search</h3><p>Node budget exhaustion and cancellation retain pending intervals. They are not a no-match result.</p></div><div><h3>Boundary unresolved</h3><p>Candidate intervals are explicitly marked where a declared resolution is insufficient.</p></div><div><h3>Calculation error</h3><p>Nonfinite values, invalid source replays and unsupported inputs are reported separately.</p></div></div><pre><code>'+e('python optimized/solver_v4.py --input examples/birth_workflow_sector_clock.json --output /tmp/birth.json --log-level DEBUG --log-file birth_workflow.log')+'</code></pre>')
    diagnostic+=report_block(LEDGER/'BIRTH_WORKFLOW_DIAGNOSTICS_V1.md','Logger and failure trace specification')
    pages.append(page('diagnostics','Diagnostics & failure analysis',diagnostic,'Identify source-stage errors, rejected constraints and incomplete search status.','Research & validation'))
    report_names=[('ACCURACY20_REPORT.md','Accuracy 20 — independent chapter arithmetic & events'),('INDEPENDENT_ACCURACY_19.md','Accuracy 19 — independent SS reference'),('ACCURACY18_REPORT.md','Accuracy 18 — operation review & manuscript evidence'),('ACCURACY17_REPORT.md','Accuracy 17 — flagged operations & OCR'),('ACCURACY16_REPORT.md','Accuracy 16 — dependency and tracing audit'),('ACCURACY15_REPORT.md','Accuracy 15 — midnight discrepancy & Whish'),('ACCURACY14_REPORT.md','Accuracy 14 — manuscript scans'),('ACCURACY13_REPORT.md','Accuracy 13 — source catalogue'),('ACCURACY12_REPORT.md','Accuracy 12 — direct-image evidence'),('ACCURACY11_REPORT.md','Accuracy 11 — reading adjudication'),('ACCURACY10_REPORT.md','Accuracy 10 — chapter boundary tests'),('ACCURACY09_REPORT.md','Accuracy 9 — all operations')]
    research=''.join(report_block(LEDGER/name,title) for name,title in report_names)
    research+=panel('Native workflow research','<ul>'+''.join(f'<li>{link(h,t)}</li>' for h,t in [('#foundation','Native epoch'),('#geometry','Celestial geometry'),('#obliquity','Obliquity research by astronomer'),('#birth','Birth workflow and sector clock'),('#time','Calendar and time zones'),('#diagnostics','Logger and failure tracing')])+'</ul>')
    pages.append(page('research','Research audit reports',research,'Open the committed research reports, including historical stages and current evidence limits.','Research & validation'))
    # Evidence classification records the *existing* audit, not a fresh assertion of live URL accessibility.
    ref_status={r['id']:reference_class(r) for r in refs}
    audited=[r for r in refs if ref_status[r['id']][0] not in ('CATALOGUE_ONLY','DISCOVERY_ONLY')]
    missing=[r for r in refs if ref_status[r['id']][0]=='CATALOGUE_ONLY']
    discovery=[r for r in refs if ref_status[r['id']][0]=='DISCOVERY_ONLY']
    def reference_card(r):
        key=r['id']; status,access,scope=ref_status[key]
        external=link(r['url'],'Open registered source ↗') if r['url'] else '<span class="muted">No identical public file URL recorded.</span>'
        if key=='B':
            external+=' · '+link(REFERENCE_PUBLIC_ALTERNATE,'Public 1935 edition copy (not hash-matched) ↗')
        return (f'<article class="atlas-panel reference-card" id="ref-{e(key)}" data-record data-reference-status="{e(status)}">'
                f'<div class="record-heading"><span class="record-id">{e(key)}</span><span class="scope">{e(human(status))}</span></div>'
                f'<h3>{e(r["document"])}</h3><p>{e(r["locator_note"])}</p>'
                f'<dl class="record-fields"><dt>Audit scope</dt><dd>{e(scope)}</dd><dt>Document access</dt><dd>{e(access)}</dd></dl>'
                f'<div class="section-actions">{external}</div></article>')
    library='<div class="atlas-metrics">'+metric(num(len(refs)),'Registered sources')+metric(num(len(audited)),'Edition, image, catalogue or inventory evidence')+metric(num(len(missing)),'Full manuscript not available in audit')+metric(num(len(discovery)),'Discovery resources')+'</div>'
    library+=callout('Audit versus availability','These statuses come from the committed SS accuracy registers. A recorded accessible URL or catalogue does not mean the full document was obtained, fully read or independently authenticated. Live URL availability has not been re-tested for every source.')
    library+=filter_form('reference-records','Find source name, commentator, document ID or audit status',len(refs))+'<div id="reference-records">'
    for title,subset in [('Audited sources and partial evidence',audited),('Catalogue-only · underlying manuscript unavailable',missing),('Discovery and access resources',discovery)]:
        library+=f'<section class="reference-group"><div class="section-heading"><h2>{e(title)} ({len(subset)})</h2></div><div class="record-list">'+''.join(reference_card(r) for r in subset)+'</div></section>'
    library+='</div>'
    pages.append(page('library','References · source documents',library,'Sūrya Siddhānta editions, commentaries and manuscripts, with audit scope and document availability kept separate.','References'))
    gaps=callout('Outstanding authentication','Complete Whish MS 12 Grantha transcription, alignment to the commentary and independent observations remain outstanding. The scan inventory is not a completed textual authentication.')
    gaps+=panel('Full manuscripts not available in the audit','<p>Only catalogue records or excerpts were available for the following underlying manuscripts. Open each reference for its recorded source link and precise extent.</p><div class="reference-gap-list">'+''.join(f'<div class="reference-gap">{link("#ref-"+r["id"],r["id"]+" · "+r["document"])}<p>{e(r["locator_note"])}</p></div>' for r in missing)+'</div>')
    gaps+=panel('Partial and unverified access','<ul><li>'+link('#ref-B','Burgess 1860 / 1935 reprint')+': supplied scan located and extracted; identical publicly downloadable PDF not verified.</li><li>'+link('#ref-W','Whish MS 12')+': scans and candidate sides recorded, full diplomatic verse and commentary reading unavailable.</li><li>'+link('#ref-PENN','Penn manuscript')+': direct image checks limited to sampled passages.</li><li>Partial digital commentary transcriptions and edition comparisons remain available under '+link('#library','source documents')+'.</li></ul>')
    pages.append(page('reference-gaps','Unavailable & incomplete sources',gaps,'Outstanding document-access and authentication gates, without treating catalogue entries as full manuscript scans.','References'))
    files=sorted((out/'data').glob('*'))
    downloads=filter_form('download-records','Find a ledger, audit or data file',len(files))+'<div id="download-records" class="download-list">'+''.join(f'<div class="download" data-record><a href="data/{e(f.name)}">{e(f.name.removeprefix("accuracy-"))}</a><small>{f.stat().st_size/1024:,.1f} KB</small></div>' for f in files)+'</div>'
    pages.append(page('reference-downloads','Evidence & data downloads',downloads,'All published source ledgers, the 500-row translation register and archived audit data.','References'))
    repo=panel('Repository','<p>'+link(REPO,'Native SS repository')+' · '+link(REPO+'/tree/'+BRANCH,'Development branch')+' · '+link(REPO+'/actions/workflows/pages.yml','Deployment runs')+'</p><p>The baseline, archived inputs and astronomical constants remain unchanged. Only generated static documentation and presentation code are involved in this atlas.</p>')+report_block(ROOT/'README.md','Complete repository README')
    pages.append(page('repository','Repository & reproduction',repo,'Source code, commands, validation and build instructions.','References'))
    nav=''.join(f'<details class="nav-group" name="atlas-main-menu"><summary>{e(group)}</summary><div class="nav-items">'+''.join(f'<a href="#{e(k)}" data-topic="{e(group)}" data-label="{e(label)}">{e(label)}</a>' for k,label in items)+'</div></details>' for group,items in groups)
    doc=f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="description" content="Native Sūrya Siddhānta research atlas: complete chapter reader, source rules, workflows and evidence."><title>Overview | Native Sūrya Siddhānta</title><link rel="stylesheet" href="style.css"><link rel="stylesheet" href="atlas.css"></head><body class="atlas-body"><a class="skip-link" href="#atlas-main">Skip to research content</a><div class="atlas-workspace">
    <aside class="atlas-sidebar" id="atlas-sidebar" aria-label="Research navigation"><a class="atlas-brand" href="#overview"><span class="brand-glyph" lang="sa">सू</span><div><strong>Native SS</strong><small>Sūrya Siddhānta · Research atlas</small></div></a><label class="sr-only" for="nav-search">Search research menu</label><input type="search" id="nav-search" placeholder="Find a topic…"><nav class="atlas-nav" aria-label="Atlas sections">{nav}</nav><p id="nav-empty" hidden>No matching topics.</p><div class="sidebar-foot">Precision-first · SS only<br>Source rules and observational evidence remain separate.</div></aside><button type="button" class="sidebar-overlay" aria-label="Close navigation" hidden></button>
    <div class="atlas-content"><header class="atlas-topbar"><button class="nav-toggle" id="nav-toggle" aria-label="Hide navigation" aria-expanded="true" aria-controls="atlas-sidebar">☰</button><div class="breadcrumb"><span id="crumb-group">Start here</span> / <strong id="crumb-title">Overview</strong></div><a href="{e(REPO+'/tree/'+BRANCH)}" class="top-repo">GitHub ↗</a></header><main id="atlas-main" tabindex="-1" class="atlas-main">{''.join(pages)}</main><footer class="atlas-footer"><span>Native Sūrya Siddhānta · Research atlas</span><a href="#repository">Reproduce the research</a></footer></div></div><script src="atlas.js" defer></script></body></html>'''
    (out/'index.html').write_text(doc,encoding='utf-8')
    assert doc.count('class="verse" data-record')==500
    assert doc.count('data-translation-status=')==500
    assert doc.count('data-formula-id=')==membership_count
    assert len(re.findall(r' class="atlas-page" id=|<section id="accuracy" class="atlas-page"',doc))==len(pages)
    print(f'Atlas: {len(pages)} topic panels; 14 chapters, {verse_total} verses, {len(formulas)} formula groups, {len(atoms)} atomic rules, {len(params)} parameters, {len(refs)} references; {len(ex)} JSON examples.')
