"""Validate generated navigation, source record coverage, and local artifact links."""
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit
import argparse
import csv
import json
import re

class AtlasParser(HTMLParser):
    def __init__(self):
        super().__init__();self.ids=[];self.links=[];self.pages=[];self.topics=[];self.frames=[];self.verse_count=0
        self.formula_memberships=[];self.formula_chapters=[];self.current_formula_chapter=None;self.menu_names=[]
    def handle_starttag(self,tag,attrs):
        d=dict(attrs);classes=d.get('class','').split()
        if 'id' in d:self.ids.append(d['id'])
        if 'href' in d:self.links.append(d['href'])
        if 'src' in d:self.links.append(d['src'])
        if 'atlas-page' in classes:self.pages.append(d['id'])
        if 'data-topic' in d:self.topics.append(d['href'][1:])
        if tag=='iframe':self.frames.append(d['data-src'])
        if 'verse' in classes and 'data-record' in d:self.verse_count+=1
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

def test(out):
    p=AtlasParser();p.feed((out/'index.html').read_text(encoding='utf-8'))
    assert not [k for k,v in Counter(p.ids).items() if v>1],'Duplicate HTML ids'
    assert set(p.topics)==set(p.pages)|{k for k,n in p.formula_chapters},'Every menu topic must have a page or chapter formula section'
    assert len(p.menu_names)==6 and set(p.menu_names)=={'atlas-main-menu'},'Main menus must share one exclusive accordion'
    assert len(p.pages)==33 and p.verse_count==500
    assert p.formula_chapters==[(f'formulas-chapter-{n:02d}',n) for n in range(1,15)]
    ledger=Path(__file__).resolve().parents[1]/'research'/'ss-accuracy'/'MASTER_FORMULA_LEDGER.csv'
    with ledger.open(encoding='utf-8-sig',newline='') as f:
        expected={(r['formula_id'],int(n)) for r in csv.DictReader(f) for n in re.findall(r'\d+',r['chapters'])}
    assert len(p.formula_memberships)==len(expected)==132
    assert set(p.formula_memberships)==expected,'Every source formula must appear under every declared chapter exactly once'
    assert len({fid for fid,n in p.formula_memberships})==125
    assert len([v for v in p.pages if re.fullmatch(r'chapter-\d\d',v)])==14
    assert p.frames==['sector-clock.html','whish.html']
    for href in p.links+p.frames:
        target=urlsplit(href)
        if target.scheme or target.netloc:continue
        if target.path:assert (out/unquote(target.path)).is_file(),href
        elif target.fragment:assert unquote(target.fragment) in p.ids,href
    assert len(list(out.glob('ss-chapter-*.html')))==14
    examples=list((out/'examples').glob('*.json'))
    assert len(examples)==11
    for example in examples: json.loads(example.read_text())
    archives=list((out/'benchmarks').glob('*-full-engine.json'))
    assert len(archives)==3
    for archive in archives:json.loads(archive.read_text())
    print(f'Atlas links/IDs PASS: {len(p.pages)} topics, {p.verse_count} verses, 125 unique formula groups in 14 chapters with {len(p.formula_memberships)} chapter-formula links, {len(examples)} examples, {len(archives)} benchmark records, {len(p.links)} links/resources.')

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--output',default='_site');args=parser.parse_args();test(Path(args.output))
