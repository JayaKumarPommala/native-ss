"""Presentation-only links and evidence labels; never modifies engine ledgers."""
import csv
import re
from html import escape
from pathlib import Path

SITE = Path(__file__).resolve().parent
LEDGER = SITE.parent / 'research' / 'ss-accuracy'
TRANSLATIONS = SITE / 'verse_translations.csv'
REFERENCE_PUBLIC_ALTERNATE = 'https://classicalastrologer.com/wp-content/uploads/2018/04/surya_siddhanta_english.pdf'
COMMENTARIES = {'BL1','BL2','PS','PT','RT','KT','KP','H','R','K','CSU',
                'N01','N02','N11','N12','N13','N14','N15','N16','N17','N19','N20','W'}
def records(path):
    with path.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))

def esc(s):
    return escape(str(s),quote=True)

def ref_link(key, label=None, prefix='index.html'):
    return f'<a href="{prefix}#ref-{esc(key)}" data-reference-id="{esc(key)}">{esc(label or key)}</a>'

def formula_link(fid, label, prefix='index.html'):
    return f'<a href="{prefix}#{esc(fid)}" data-verse-formula="{esc(fid)}">{esc(label)}</a>'

def equation_html(expression):
    """Display the archived expression verbatim, with semicolon/newline row breaks."""
    chunks=re.split(r'(?<=;)\s+|\n+', expression)
    return '<div class="equation equation-block">'+''.join(
        f'<div class="equation-line">{esc(c)}</div>' for c in chunks if c)+'</div>'

def reference_class(ref):
    """Audit level and underlying-document access are independent."""
    key=ref['id']
    if re.fullmatch(r'N\d\d',key) or key in {'BL1','BL2'}:
        return ('CATALOGUE_ONLY','Full manuscript unavailable in the audit; catalogue entry accessible.',
                'Catalogue excerpt/metadata reviewed; no complete folio collation.')
    if key in {'INDEX','ACCESS'}:
        return ('DISCOVERY_ONLY','Index or access instructions accessible.','Discovery resource, not a textual or astronomical witness.')
    if key in {'RAS','WC'}:
        return ('CATALOGUE_AUDITED','Catalogue accessible; underlying image evidence is separate.',
                'Catalogue readings or manuscript boundaries reviewed; not full manuscript collation.')
    if key in {'W','WJ','WI','WM','WX'}:
        return ('SCAN_INVENTORY_AUDITED','Scan, image service or metadata URL recorded.',
                'Whish scan inventory and candidate image regions reviewed; diplomatic Grantha reading and 500-verse authentication remain open.')
    if key=='PENN':
        return ('PARTIAL_IMAGE_AUDIT','Digital manuscript images recorded.',
                '29 sampled passages checked; no complete manuscript authentication.')
    if key=='B':
        return ('EDITION_AUDITED','Previously supplied 474-page scan; no identical public file verified.',
                'Previously reviewed chapter/date locators; numbered English translation extracted in this build, OCR review open.')
    if key=='G':
        return ('EDITION_AUDITED','Numbered e-text URL recorded.',
                'Numbered reference text and normalized readings used across 14 chapters; not a critical manuscript edition.')
    return ('PARTIAL_EDITION_AUDIT','Digital edition or partial transcription URL recorded.',
            'Specific archived readings or commentary excerpts reviewed; complete independent collation not established.')

def verse_context():
    verses=records(LEDGER/'MASTER_VERSE_LEDGER.csv')
    translations={r['verse_id']:r for r in records(TRANSLATIONS)}
    assert len(translations)==len(verses)==500
    assert set(translations)=={r['verse_id'] for r in verses}
    assert all(r['translation_en'].strip() and r['pdf_pages'] for r in translations.values())
    formulas={r['formula_id']:r for r in records(LEDGER/'MASTER_FORMULA_LEDGER.csv')}
    chapters={r['chapter']:r for r in records(LEDGER/'CHAPTER_EVIDENCE_15.csv')}
    refs={r['id']:r for r in records(LEDGER/'REFERENCES_15.csv')}
    context={r['verse_id']:r for r in records(LEDGER/'UNLINKED_VERSE_REVIEW_03.csv')}
    whish={r['verse_id']:r for r in records(LEDGER/'WHISH_VERSES_18.csv')}
    loci={}
    for r in records(LEDGER/'LOCUS_EVIDENCE_11.csv'):
        loci.setdefault(r['verse_id'],[]).append(r)
    return translations,formulas,chapters,refs,context,whish,loci

def translation_panel(t):
    working=t['status']=='SANSKRIT_WORKING_TRANSLATION'
    source='Working English from retained Sanskrit' if working else 'Burgess (1860; 1935 reprint)'
    pages=', '.join(t['pdf_pages'].split(';'))
    review='Working translation · scan damage' if working else ('OCR continuity reviewed' if t['status']=='OCR_CONTINUITY_REVIEWED' else 'OCR draft · proofreading open')
    return (f'<section class="verse-translation" data-translation-status="{esc(t["status"])}">'
            f'<h3>English translation</h3><p lang="en" class="translation-text">{esc(t["translation_en"])}</p>'
            f'<p class="source-caption">{ref_link(t["source_id"],source)} · '
            f'{ref_link("B","PDF page "+pages)} · {esc(review)}</p></section>')

def formula_panel(v, formulas, context):
    vid=v['verse_id']
    direct=[f for f in v['formula_ids'].split(';') if f]
    supplemental=[f for f in context.get(vid,{}).get('supplemental_formula_ids','').split(';') if f and f not in direct]
    # Also include reverse source-verse bindings from the formula ledger.
    reverse=[fid for fid,r in formulas.items() if vid in r['verse_ids'].split(';') and fid not in direct and fid not in supplemental]
    linked=[(f,'Source-linked') for f in direct+reverse]+[(f,'Contextual link (V3 review)') for f in supplemental]
    parts=[]
    for fid,kind in linked:
        r=formulas[fid]
        parts.append(f'<div class="verse-formula"><p class="verse-formula-heading">{formula_link(fid,r["name"])} <span class="source-caption">{esc(fid)} · {kind}</span></p>'
                     +equation_html(r['source_expression_archived'] or 'Declared procedure; see formula record.')+'</div>')
    if not linked:
        parts.append('<p class="muted">No standalone formula is identified in the existing ledger for this narrative, descriptive or contextual verse.</p>')
    return '<section class="verse-formulas"><h3>Corresponding formulas</h3>'+''.join(parts)+'</section>'

def commentary_panel(v, chapters, refs, whish, loci, apparatus):
    ch=chapters[v['chapter']]; vid=v['verse_id']; w=whish[vid]
    evidence=[]
    for r in loci.get(vid,[]):
        loc=r['locator']
        key='H' if loc.startswith('Hall') else ('R' if loc.startswith('Ranganatha') else 'G')
        evidence.append(f'<li>{ref_link(key,refs[key]["document"])} · {esc(loc)} · {esc(r["normalized_context"])} (working reading; critical status open)</li>')
    direct='<ul class="commentary-loci">'+''.join(evidence)+'</ul>' if evidence else '<p class="muted">No individually adjudicated commentary locus is recorded in the reading-review ledger for this verse. The edition references below are research locators, not verse-level authentication.</p>'
    chapter_ids=[key for key in ch['reference_ids'].split() if key in COMMENTARIES]
    # General editions may be consulted at the numbered chapter/verse; no claim of a located comment.
    consulted=list(dict.fromkeys(['H','PS']+chapter_ids))
    chapter_links=' · '.join(ref_link(k,refs[k]['document']) for k in consulted)
    candidate=w['candidate_side'] or 'not located'
    return (f'<section class="verse-commentary"><h3>Commentary and textual evidence</h3>'
            +direct+f'<p class="source-caption"><strong>Chapter / edition references:</strong> {chapter_links}. Consult at {esc(vid)}; exact commentary correspondence may be open.</p>'
            f'<p class="source-caption"><strong>Root text witness:</strong> {ref_link("G","GRETIL")} · {esc(v["independent_witness_location"])}</p>'
            f'<p class="source-caption"><strong>Whish MS 12:</strong> {ref_link("W","scan")} · candidate side: {esc(candidate)} · '
            f'{esc(w["status"])} · {esc(w["commentary_crosscheck"])}. {ref_link("RAS","Catalogue")}.</p>'
            f'<details class="verse-apparatus"><summary>Reading apparatus &amp; manuscript evidence</summary><div>{apparatus}</div></details></section>')
