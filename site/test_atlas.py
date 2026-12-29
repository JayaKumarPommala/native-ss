"""Validate generated navigation, source record coverage, and local artifact links."""
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit
import argparse
import commentaries
import csv
import json
import re
from obliquity_atlas import GROUP as OBLIQUITY_GROUP, ITEMS as OBLIQUITY_ITEMS, PROFILES

class AtlasParser(HTMLParser):
    def __init__(self):
        super().__init__();self.ids=[];self.links=[];self.pages=[];self.topics=[];self.frames=[];self.verse_count=0
        self.formula_memberships=[];self.formula_chapters=[];self.current_formula_chapter=None;self.menu_names=[];self.topic_groups={};self.page_groups={}
        self.verse_ids=[];self.current_verse=None;self.verse_translations={};self.verse_formulas=[];self.verse_commentary=[];self.references={};self.verse_sections=Counter()
    def handle_starttag(self,tag,attrs):
        d=dict(attrs);classes=d.get('class','').split()
        if 'id' in d:self.ids.append(d['id'])
        if 'href' in d:self.links.append(d['href'])
        if 'src' in d:self.links.append(d['src'])
        if 'atlas-page' in classes:self.pages.append(d['id']);self.page_groups[d['id']]=d.get('data-group')
        if 'data-topic' in d:self.topics.append(d['href'][1:]);self.topic_groups[d['href'][1:]]=d['data-topic']
        if tag=='iframe':self.frames.append(d['data-src'])
        if 'verse' in classes:
            self.verse_count+=1
            self.current_verse=d['data-verse-id']
            self.verse_ids.append(self.current_verse)
            assert d['id']==self.current_verse
            assert int(d['data-chapters'])==int(self.current_verse.split('.')[1])
        if 'data-translation-status' in d:
            assert self.current_verse and self.current_verse not in self.verse_translations
            self.verse_translations[self.current_verse]=d['data-translation-status']
        if 'data-verse-formula' in d:
            assert self.current_verse
            self.verse_formulas.append((self.current_verse,d['data-verse-formula']))
        if 'verse-formulas' in classes or 'verse-commentary' in classes:
            assert self.current_verse
            self.verse_sections[(self.current_verse,'formulas' if 'verse-formulas' in classes else 'commentary')]+=1
        if 'verse-commentary' in classes:self.verse_commentary.append(self.current_verse)
        if 'data-reference-status' in d:self.references[d['id'].removeprefix('ref-')]=d['data-reference-status']
        if 'nav-group' in classes:self.menu_names.append(d.get('name'))
        if 'data-formula-chapter' in d:
            assert self.current_formula_chapter is None
            self.current_formula_chapter=int(d['data-formula-chapter'])
            self.formula_chapters.append((d['id'],self.current_formula_chapter))
        if 'data-formula-id' in d:
            assert self.current_formula_chapter==int(d['data-chapters'])
            self.formula_memberships.append((d['data-formula-id'],self.current_formula_chapter))
    def handle_endtag(self,tag):
        if tag=='details' and self.current_formula_chapter is not None:self.current_formula_chapter=None
        if tag=='article' and self.current_verse:self.current_verse=None

def test(out):
    p=AtlasParser();p.feed((out/'index.html').read_text(encoding='utf-8'))
    assert not [k for k,v in Counter(p.ids).items() if v>1],'Duplicate HTML ids'
    assert set(p.topics)==set(p.pages)|{k for k,n in p.formula_chapters},'Every menu topic must have a page or chapter formula section'
    assert len(p.menu_names)==8 and set(p.menu_names)=={'atlas-main-menu'},'Main menus must share one exclusive accordion'
    assert len(p.pages)==36+len(OBLIQUITY_ITEMS)+len(commentaries.ITEMS) and p.verse_count==500
    commentary_ids = {k for k,_ in commentaries.ITEMS}
    for groups in (p.page_groups, p.topic_groups):
        assert {k for k,v in groups.items() if v == 'Commentaries'} == commentary_ids
    with (out/'data'/'kali-calendar-trace.csv').open(encoding='utf-8') as f:
        trace = list(csv.DictReader(f))
    assert [(r['gregorian'], int(r['days_used']), r['origin_weekday']) for r in trace] == [
        ('1854-05-26',1809900,'Thursday'), ('1854-05-26',1809899,'Friday'),
        ('1860-01-01',1811945,'Friday'), ('1860-02-06',1811982,'Thursday'),
        ('1860-02-06',1811981,'Friday')]
    assert {r['julian'] for r in trace if r['weekday_matches_ss']=='True'} == {'18 Feb 3102 BCE'}
    assert all(r['independent_observation']=='False' for r in trace)
    assert p.topic_groups['issues']=='Research & validation'
    issues=json.loads((out/'data/issues.json').read_text(encoding='utf-8'))
    assert len({x['id'] for x in issues})==len(issues)
    assert all('issue-'+x['id'] in p.ids and all(x.get(k) for k in
               ('source','root','action','result','evidence','status')) for x in issues)
    summary={x['id']:x['status'] for x in issues}
    assert summary['SUN-01']=='Fixed' and summary['SUN-02']==summary['SUN-03']=='Open'
    root=Path(__file__).resolve().parents[1]
    for area,name in [('Operation review','LINK_REVIEW_18'),('Original source flags','SOURCE_ISSUE_LEDGER'),
                      ('Editorial decisions','VERSE_ADJUDICATION_11')]:
        with (root/'research/ss-accuracy'/(name+'.csv')).open(encoding='utf-8-sig',newline='') as f:
            assert sum(x['area']==area for x in issues)==len(list(csv.DictReader(f)))
    report=json.loads((out/'data/solar-interpretations.json').read_text())
    assert report['crossings']==2508 and report['exact_phase_checks']==2512
    assert len(report['readings'])==4
    assert all(r['years_excluding_every_start_angle']==627 for r in report['readings'])
    expected_obliquity={key for key,_ in OBLIQUITY_ITEMS}
    assert {key for key,v in p.topic_groups.items() if v==OBLIQUITY_GROUP}==expected_obliquity
    assert {key for key,v in p.page_groups.items() if v==OBLIQUITY_GROUP}==expected_obliquity
    assert len({profile[0] for profile in PROFILES})==len(PROFILES)
    # Ensure every individual profile has its own research, calculation and references.
    html=(out/'index.html').read_text(encoding='utf-8')
    for key,*_ in PROFILES:
        block=html.split(f'id="obliquity-{key}"',1)[1].split('</section>',1)[0]
        assert all(x in block for x in ("Research and source evidence","Derived calculations and interpretation","Documents and references")),key
    assert html.count('1,791,885 · Tuesday') == 2
    assert '1,791,886.668' in html and '1,791,885.944' in html
    assert p.topic_groups['kantipura'] == 'Commentaries'
    assert 'href="#kantipura"' in html.split('id="overview"',1)[1].split('</section>',1)[0]
    report = (out/'kantipura.html').read_text(encoding='utf-8')
    assert report == Path(__file__).with_name('kantipura.html').read_text(encoding='utf-8')
    assert report.split('<main>',1)[1].split('</main>',1)[0] in html.split('id="kantipura"',1)[1].split('</section>',1)[0]
    assert summary['KTP-01'] == 'Partial' and summary['KTP-02'] == 'Open'
    assert 'obliquity-ss-inverse' in p.pages
    inverse=json.loads((out/'data'/'OBLIQUITY_INVERSE_FIXTURE.json').read_text())
    assert inverse['status']=='UNIQUE_NATIVE_GEOMETRY' and not inverse['authenticated']
    assert inverse['physical_time_law'] is None and inverse['feasible_cells'][0]['maximum_jya']['exact']==['1397','1397']
    assert 'data/SIDDHANTIC_EVIDENCE.json' in html and 'data/SIDDHANTIC_ANNUAL_COMPARISON.csv' in html
    assert len(p.topics)==len(set(p.topics)), 'Duplicate topic links'
    assert p.formula_chapters==[(f'formulas-chapter-{n:02d}',n) for n in range(1,15)]
    ledger=Path(__file__).resolve().parents[1]/'research'/'ss-accuracy'/'MASTER_FORMULA_LEDGER.csv'
    with ledger.open(encoding='utf-8-sig',newline='') as f:
        expected={(r['formula_id'],int(n)) for r in csv.DictReader(f) for n in re.findall(r'\d+',r['chapters'])}
    assert len(p.formula_memberships)==len(expected)==132
    assert set(p.formula_memberships)==expected,'Every source formula must appear under every declared chapter exactly once'
    assert len({fid for fid,n in p.formula_memberships})==125
    assert len([v for v in p.pages if re.fullmatch(r'chapter-\d\d',v)])==14
    assert p.frames==['sector-clock.html','whish.html']
    with (ledger.parent/'MASTER_VERSE_LEDGER.csv').open(encoding='utf-8-sig',newline='') as f:
        verses=list(csv.DictReader(f))
    with (ledger.parent/'UNLINKED_VERSE_REVIEW_03.csv').open(encoding='utf-8-sig',newline='') as f:
        context=list(csv.DictReader(f))
    with ledger.open(encoding='utf-8-sig',newline='') as f:
        formula_data=list(csv.DictReader(f))
    with (Path(__file__).with_name('verse_translations.csv')).open(encoding='utf-8-sig',newline='') as f:
        translations=list(csv.DictReader(f))
    source_ids={r['verse_id'] for r in verses}
    assert len(p.verse_ids)==len(set(p.verse_ids))==500 and set(p.verse_ids)==source_ids
    assert len(translations)==500 and all(r['translation_en'].strip() and r['pdf_pages'] and r['note'] for r in translations)
    assert p.verse_translations=={r['verse_id']:r['status'] for r in translations}
    assert Counter(p.verse_commentary)==Counter({vid:1 for vid in source_ids})
    assert p.verse_sections==Counter({(vid,kind):1 for vid in source_ids for kind in ['formulas','commentary']})
    expected_links={(r['verse_id'],fid) for r in verses for fid in r['formula_ids'].split(';') if fid}
    expected_links|={(r['verse_id'],fid) for r in context for fid in r['supplemental_formula_ids'].split(';') if fid}
    expected_links|={(vid,r['formula_id']) for r in formula_data for vid in r['verse_ids'].split(';') if vid}
    assert len(p.verse_formulas)==len(set(p.verse_formulas)) and set(p.verse_formulas)==expected_links
    from reader_data import reference_class
    with (ledger.parent/'REFERENCES_15.csv').open(encoding='utf-8-sig',newline='') as f:
        refs=list(csv.DictReader(f))
    assert len(p.references)==47 and p.references=={r['id']:reference_class(r)[0] for r in refs}
    assert Counter(p.references.values())['CATALOGUE_ONLY']==23
    assert (out/'data'/'verse_translations.csv').read_bytes()==Path(__file__).with_name('verse_translations.csv').read_bytes()
    for n in range(1,15):
        standalone=AtlasParser();standalone.feed((out/f'ss-chapter-{n:02d}.html').read_text(encoding='utf-8'))
        chapter_ids={vid for vid in source_ids if vid.startswith(f'SS.{n}.')}
        assert set(standalone.verse_ids)==chapter_ids
        assert set(standalone.verse_translations)==chapter_ids
        assert set(standalone.verse_formulas)=={(vid,fid) for vid,fid in expected_links if vid in chapter_ids}
        for href in standalone.links:
            target=urlsplit(href)
            if target.path=='index.html' and target.fragment:
                assert unquote(target.fragment) in p.ids,href
    for href in p.links+p.frames:
        target=urlsplit(href)
        if target.scheme or target.netloc:continue
        if target.path:assert (out/unquote(target.path)).is_file(),href
        elif target.fragment:assert unquote(target.fragment) in p.ids,href
    assert len(list(out.glob('ss-chapter-*.html')))==14
    examples=list((out/'examples').glob('*.json'))
    assert len(examples)==27
    phases=json.loads((out/"data/phases-summary.json").read_text())
    assert phases["historical_amplitudes_deg"] is None and phases["eligible_observations"]==0
    assert sum(w["ss"]["eight"]["expanded"]["samples"] for w in phases["windows"].values())==5937
    assert all("data/phases-"+name in p.links for name in ("summary.json","centers.csv","evidence.csv","diagnostics.csv"))
    assert "data/LUNAR_PHASES.md" in p.links
    with (out/"data/phases-diagnostics.csv").open() as f:
        counts=Counter(row["status"] for row in csv.DictReader(f))
    assert counts=={"OK":36,"REDUNDANT_BACKGROUND":6,"TARGET_ALIASED":54}
    rerun=json.loads((out/"data/phases-resampling.json").read_text())
    assert rerun["refits"]==54 and rerun["historical_amplitudes_deg"] is None
    assert sum(w["centers"] for w in rerun["windows"].values())==14841
    assert all("data/phases-resampled-"+y+".csv" in p.links for y in rerun["windows"])
    assert all("data/"+x in p.links for x in ("phases-refits.csv","phases-resampling.json","LUNAR_RESAMPLING.md"))
    assert len({x for x in p.links if "refits.csv?plain=1#L" in x})==54
    assert "data/LUNAR_LOOP.md" in p.links
    assert all("data/loop-"+name in p.links for name in
               ("native.json","comparison.json","native.jsonl","comparison.jsonl"))
    loop = json.loads((out/"data/loop-native.json").read_text())
    assert sum(w["samples"] for w in loop["windows"].values())==38160
    assert "obliquity-instant-speed" in p.pages and "data/INSTANT_SPEED.md" in p.links
    assert all("data/speed-"+name in p.links for name in
               ("native.json","comparison.json","native.jsonl","comparison.jsonl","trace.csv"))
    assert len((out/"data/speed-trace.csv").read_text().splitlines())==241
    assert json.loads((out/"data/speed-comparison.json").read_text())["daily"]["samples"]==189926
    assert "obliquity-lunar-velocity" in p.pages and "data/LUNAR_VELOCITY.md" in p.links
    assert all("data/velocity-"+name in p.links for name in
               ("native.json","comparison.json","native.jsonl","comparison.jsonl"))
    velocity = json.loads((out/"data/velocity-comparison.json").read_text())
    assert velocity["daily"]["decades"]==52 and sum(x["samples"] for x in velocity["paired"].values())==14841
    assert "obliquity-karna-motion" in p.pages and "data/KARNA_MOTION.md" in p.links
    assert all("data/karna-motion-"+name in p.links for name in
               ("native.json","comparison.json","native.jsonl","comparison.jsonl"))
    motion = json.loads((out/"data/karna-motion-comparison.json").read_text())
    assert motion["daily"]["samples"]==189926 and len(motion["paired"])==3
    assert motion["daily"]["M"]["distance"]["log_range"]<motion["daily"]["M"]["inverse_speed"]["log_range"]
    assert "obliquity-joint-apsis" in p.pages and "data/JOINT_APSIS.md" in p.links
    assert all("data/joint-"+name in p.links for name in
               ("native.json","peaks.json","comparison.json","native.jsonl","peaks.jsonl","comparison.jsonl"))
    joint = json.loads((out/"data/joint-comparison.json").read_text())
    assert joint["daily"]["samples"]==189926 and joint["daily"]["reference_excluded"]
    assert sum(w["apogees"]["samples"] for w in joint["paired"].values())==795
    assert "obliquity-mandocca" in p.pages and "data/MANDOCCA.md" in p.links
    assert all("data/mandocca-"+name in p.links for name in
               ("freeze.json","native.json","comparison.json","native.jsonl","comparison.jsonl","apogees.csv"))
    assert len(json.loads((out/"data/mandocca-freeze.json").read_text())["sha256"])==32
    assert json.loads((out/"data/mandocca-comparison.json").read_text())["archive"]["insufficient"]
    assert "obliquity-lunar-turns" in p.pages and "data/LUNAR_TURNS.md" in p.links
    assert all("data/turns-"+name+".json" in p.links for name in
               ("ss","limits","comparison","replay"))
    turns=json.loads((out/"data/turns-ss.json").read_text())
    assert len(turns["planets"])==5 and "MOON" not in turns["planets"]
    assert json.loads((out/"data/turns-replay.json").read_text())["daily_samples"]==189926
    assert "obliquity-lunar-reflection" in p.pages and "data/LUNAR_REFLECTION.md" in p.links
    assert all("data/reflection-"+name in p.links for name in
               ("ss.json","carrier.json","comparison.json","turns.csv"))
    reflection=json.loads((out/"data/reflection-ss.json").read_text())
    assert reflection["historical_amplitudes_deg"] is None and len(reflection["signs"])==7
    assert "obliquity-lunar-inverse" in p.pages and "data/LUNAR_INVERSE.md" in p.links
    assert all("data/inverse-"+name in p.links for name in
               ("summary.json", "calibration.csv", "decades.csv", "native.csv", "matched.csv"))
    inverse=json.loads((out/"data/inverse-summary.json").read_text())
    assert inverse["historical_amplitudes_deg"] is None and inverse["swiss"]["decades"]==52
    assert "obliquity-lunar-coupling" in p.pages
    assert "data/LUNAR_COUPLING.md" in p.links and "data/coupling-summary.json" in p.links
    coupling=json.loads((out/"data/coupling-summary.json").read_text())
    assert coupling["historical_amplitudes_deg"] is None
    for model in ("ss","swiss"):
        assert sum(w[model]["samples"] for w in coupling["windows"].values())==14841
    assert all("data/coupling-geometry-"+y+".csv" in p.links for y in coupling["windows"])
    assert "obliquity-manda-karna" in p.pages
    karna=json.loads((out/"data/karna-summary.json").read_text())
    assert karna["source"]["historical_amplitudes_deg"] is None
    assert sum(w["SHUKLA_1957"]["days"] for w in karna["windows"].values())==21913
    assert all("data/karna-"+name in p.links for name in ("summary.json","readings.csv","daily.csv"))
    assert "examples/ss_manda_karna.json" in p.links and "data/MANDA_KARNA.md" in p.links
    assert "obliquity-lunar-reverse" in p.pages
    reverse=json.loads((out/"data/reverse-summary.json").read_text())
    assert reverse["literal"]["independent_ss_observations"] is None
    assert sum(w["days"] for w in reverse["windows"].values())==21913
    assert "data/reverse-geometry.csv" in p.links and "data/reverse-evidence.csv" in p.links
    assert "examples/ss_lunar_reverse.json" in p.links and "data/LUNAR_REVERSE.md" in p.links
    assert "obliquity-lunar-amplitudes" in p.pages
    amps=json.loads((out/"data/amplitude-summary.json").read_text())
    assert amps["daily"]["n"]==7305 and amps["eclipses"]["n"]==819
    assert all(v is None for v in amps["source_only"].values())
    assert "data/amplitude-daily.csv" in p.links and "data/amplitude-eclipses.csv" in p.links
    assert "examples/ss_lunar_amplitudes.json" in p.links and "data/LUNAR_AMPLITUDES.md" in p.links
    assert "obliquity-lunar-axes" in p.pages
    axes=json.loads((out/"data/axes-summary.json").read_text())
    assert axes["daily_tilt"]["count"]==7305 and axes["solstice_tilt"]["count"]==1062
    assert axes["ss"]["source_evection_amplitude_deg"] is None and axes["ss"]["source_inclination_law"] is None
    assert "data/axes-daily.csv" in p.links and "data/axes-solstices.csv" in p.links
    assert "examples/ss_lunar_axes.json" in p.links and "data/LUNAR_AXES.md" in p.links
    assert "obliquity-lunar" in p.pages
    lunar=json.loads((out/"data/lunar-summary.json").read_text())
    for label in ("ranga","gretil"):
        assert lunar["solstices"][label]["samples"]==1062
        assert lunar["daily_2011_2030"][label]["samples"]==7305
        assert "data/lunar-"+label+".csv" in p.links
    assert "examples/ss_lunar_orbit.json" in p.links and "data/LUNAR_ORBIT.md" in p.links
    assert "obliquity-kapala" in p.pages
    solar=json.loads((out/"data/solar-clock-summary.json").read_text())
    assert solar["count"]==1062 and "data/solar-clock-solstices.csv" in p.links
    assert (out/"data/SOLAR_CLOCK.md").is_file() and (out/"examples/ss_solar_clock.json").is_file()
    kapala=json.loads((out/"data/KAPALA.json").read_text())
    assert (out/"data/KAPALA.md").is_file() and (out/"examples/ss_kapala.json").is_file()
    assert kapala["physical"]["status"]=="UNDERDETERMINED"
    assert kapala["gauge"]["conditional_hemisphere"]["diameter_squared_times_mean_speed_angula3_per_prana"]=="8/5"
    for row in kapala["results"]:
        assert row["synthetic_check"]["doubling_both_counts_preserves_tilt"]
    assert (out/"examples/ss_instruments_synthetic.json").is_file()
    assert "obliquity-instruments" in p.pages
    instruments=json.loads((out/"data/INSTRUMENTS.json").read_text())
    assert (out/"data/INSTRUMENTS.md").is_file() and (out/"examples/ss_instruments.json").is_file()
    assert instruments["authenticated_campaigns"]==0
    assert instruments["physical"]["status"]=="UNDERDETERMINED"
    assert instruments["clock"]["prana_per_cycle"]==360
    for result in instruments["results"]:
        lo,hi=result["conditional_nearest_five_tilt_deg"]
        assert lo < 24 < hi and len(result["model_at_xii_68"]["hoops"])==3
    assert "obliquity-ss-inference" in p.pages
    audit=json.loads((out/"data/SS_INFERENCE.json").read_text())
    assert (out/"data/SS_INFERENCE.md").is_file() and (out/"examples/ss_inference.json").is_file()
    assert audit["physical"]["status"]=="UNDERDETERMINED"
    assert all(v is None for k,v in audit["physical"].items() if k!="status")
    for key in ("scans","alternate_scans"):
        assert sum(sum(s["classes"].values()) for s in audit[key])==audit["planet_days"]==1825
    assert all(len(r["boundary_inverses"])==2 for r in audit["lanka"])
    assert "obliquity-gati" in p.pages
    gati=json.loads((out/"data/GATI.json").read_text())
    assert all(r["paired_half_sum_deg"]==24 for r in gati["node_sweep"])
    assert len(gati["inclinations"])==6 and gati["physical"]["solar_lunar_torque"] is None
    assert (out/"examples/ss_gati.json").is_file() and (out/"data/GATI.md").is_file()
    assert "obliquity-dynamics" in p.pages
    dyn=json.loads((out/"data/DYNAMICS.json").read_text())
    assert dyn["physical"]["combined_torque"] is None
    assert dyn["physical"]["time_dependent_obliquity"] is None
    assert dyn["boundary_audit"]["sign_checks"] == 23806
    assert all(row["maximum_declination_deg_exact"] == "24" for row in dyn["epochs"])
    assert 'obliquity-attraction' in p.pages
    trace=json.loads((out/'data/attraction.json').read_text())
    assert trace['evidence_kind']=='SYNTHETIC' and trace['physical_time_law'] is None
    assert not trace['authenticated'] and trace['force_distance_law'] is None
    assert len(trace['epochs'])==4 and all(len(r['bodies'])==7 for r in trace['epochs'])
    test_results=trace['obliquity_tests']['tests']
    assert [round(v,2) for v in test_results['ss_centuries']['slope']['approx']]==[-60.69,-59.31]
    assert all(t['status']=='INCONSISTENT' for k,t in test_results.items() if k!='ss_centuries')
    audit=json.loads((out/'data/attraction-summary.json').read_text())['counts']
    with (out/'data/attraction-disagreements.csv').open() as f:
        records=list(csv.DictReader(f))
    assert len(records)==audit['direction_disagreements']==171
    for branch in ('TRIJYA','COSINE_FINAL_SIGHRA'):
        assert sum(r['direction_agrees']==branch for r in records)==audit['centred_day_agrees_'+branch]
    with (out/'data'/'OBLIQUITY_EPOCHS_V1.csv').open(encoding='utf-8') as f:
        epochs=list(csv.DictReader(f))
    assert len(epochs)==11945 and sum(r['status']=='PRE_CREATION_NO_SKY_INFERENCE' for r in epochs)==42
    assert all(r['authenticated_observed_obliquity_deg']=='' for r in epochs)
    assert all(r['ss_tabular_obliquity_deg']=='24.0' for r in epochs if r['status']=='NATIVE_MODEL_ONLY')
    with (out/'data'/'OBLIQUITY_EVIDENCE_V1.csv').open(encoding='utf-8') as f:
        evidence=list(csv.DictReader(f))
    assert len(evidence)==15 and all(r['authenticated_dated_observation']=='NO' for r in evidence)
    physical=json.loads((out/'data'/'COMPARISON_SUMMARY.json').read_text())
    assert physical['benchmarks']['modern_1500_2030']['laskar1986']['count']==531
    assert physical['native_epoch_coverage']['la2004_reduced_in_domain']==45
    for name,expected in [('HISTORICAL_KEY_EPOCHS.csv',21),('ANNUAL_1500_2030.csv',531),
                          ('POLYNOMIAL_CENTURY_GRID.csv',201),('LONG_PERIOD_MILLENNIUM_GRID.csv',401),
                          ('SS_NATIVE_SUPPORTED_EPOCHS.csv',45)]:
        with (out/'data'/name).open(encoding='utf-8') as f:assert len(list(csv.DictReader(f)))==expected
    for example in examples: json.loads(example.read_text())
    archives=list((out/'benchmarks').glob('*-full-engine.json'))
    assert len(archives)==3
    for archive in archives:json.loads(archive.read_text())
    print(f'Verse reader PASS: {len(p.verse_translations)} translations, {len(p.verse_formulas)} distinct verse-formula links, {len(p.verse_commentary)} commentary blocks, {len(p.references)} reference statuses.')
    print(f'Atlas links/IDs PASS: {len(p.pages)} topics, {p.verse_count} verses, 125 unique formula groups in 14 chapters with {len(p.formula_memberships)} chapter-formula links, {len(examples)} examples, {len(archives)} benchmark records, {len(p.links)} links/resources.')

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--output',default='_site');args=parser.parse_args();test(Path(args.output))
