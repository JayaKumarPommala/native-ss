"""Reproduce the catalogue index and source-only checks. No calibration."""
from hashlib import sha256
from pathlib import Path
from xml.etree import ElementTree
import argparse
import accuracy13 as previous
from accuracy05_text_audit import ROOT, read, write
from ss_accuracy import epoch_rules

BASE = 'https://archive.org/download/raswhish12-12/raswhish12-12'
PDF = BASE+'.pdf'
PDF_SHA = '7e1ac6f0676b0561c52d27c1a0223150c6ad522d379ce3a5a279ec391ae7fd9b'
XML_SHA = '9bacf68c4a4c4f5c9c70b717219ff78c4ef5a7878e44c6dde392b09c6b4e7a75'
BOOK_SHA = 'f765db0ab38947af21e394d2ceac308712d05d571e01b7827128c13656d2d231'
STARTS = [54,106,161,196,214,231,240,255,308,315,326,334,351,363]
ENDS = ['','','','123','137b','146','158b','168b','172b','','186','212b','235','']
EXTRA = [
    ('RAS','Royal Asiatic Society, South Indian Sanskrit MS 012, Whish MS 12',
     'Catalogue, opening readings, colophon and commentary boundaries. Two hands.',
     'https://royalasiaticcollections.org/south-indian-sanskrit-ms-012-whish-ms-12-kamadogdhri/'),
    ('W','Whish 12(1) Sūryasiddhānta and 12(2) Kāmadogdhrī of Tammayajvan',
     'Digitized palm leaves, both volumes, 304 PDF pages. See WHISH_14.csv.',PDF),
    ('WM','Internet Archive, raswhish12-12, object metadata',
     'File size and archive SHA-1 for the PDF derivative.','https://archive.org/metadata/raswhish12-12'),
    ('WX','Internet Archive, raswhish12-12, scan inventory',
     '306 captures including two excluded color cards.',BASE+'_scandata.xml'),
    ('B','E. Burgess, Translation of the Sūrya-Siddhānta, with notes and an appendix',
     '1860 edition reprinted by University of Calcutta, 1935, ed. P. Gangooly, introduction by P. Sengupta. Supplied surya_siddhanta_english(1).pdf, 474 pages, SHA-256 '+BOOK_SHA+'. See chapter and date tables for PDF pages.','')]


def verify(path, expected):
    h = sha256()
    with path.open('rb') as stream:
        for block in iter(lambda: stream.read(1048576), b''):
            h.update(block)
    if h.hexdigest() != expected:
        raise ValueError(f'Unexpected file digest for {path}')


def scans(pdf, xml):
    import fitz  # Optional PyMuPDF for rebuilding the scan manifest only.
    verify(pdf, PDF_SHA)
    verify(xml, XML_SHA)
    captures = ElementTree.parse(xml).findall('.//page')
    kept = [p for p in captures if p.findtext('addToAccessFormats') != 'false']
    result = []
    with fitz.open(pdf) as doc:
        if len(kept) != len(doc) or len(doc) != 304:
            raise ValueError('Scan inventory mismatch')
        for n,(page,source) in enumerate(zip(doc,kept),1):
            images = page.get_images()
            if not images:
                raise ValueError(f'Missing image on {n}')
            # Hash embedded streams in order, including any soft masks.
            h = sha256()
            for img in images:
                for ref in img[:2]:
                    if ref:
                        raw = doc.xref_stream_raw(ref)
                        h.update(len(raw).to_bytes(8,'big'))
                        h.update(raw)
            result.append(dict(pdf_page=n,capture=source.get('leafNum'),
                               kind=source.findtext('pageType'),image_objects=len(images),
                               streams_sha256=h.hexdigest(),link=PDF+'#page='+str(n)))
    return result


def chapters():
    rows = read('CHAPTER_EVIDENCE_13.csv')
    for r,start,end in zip(rows,STARTS,ENDS,strict=True):
        r.update(english_pdf_start=start,commentary_end_folio_from_RAS=end or 'UNLOCATED',
                 whish_text='CATALOGUED_ONLY',whish_verse_collation='OPEN',
                 reference_ids=r['reference_ids']+' RAS W B')
    return rows


def day_checks():
    rows = []
    for date,loc,y,m,t,printed in [('1854-05-26','409–410',4955,1,29,1809900),
                                   ('1860-01-01','87–88',4960,9,7,1811945),
                                   ('1860-02-06','392–393',4960,10,14,1811981)]:
        d = epoch_rules.ahargana_calendar(y,m,t,year_origin='KALI_START',intercalation_adjustment=0)
        rows.append(dict(date=date,source='B PDF '+loc,kali_years=y,months=m,tithis=t,
                         printed_kali_days=printed,engine_kali_days=d['kali_ahargana'],
                         engine_minus_printed_days=d['kali_ahargana']-printed,
                         creation_days=d['creation_ahargana'],omitted=d['omitted_tithis'],
                         omitted_fraction=str(d['omitted_fraction'])))
    return rows


def phases():
    # Use the printed day independently of any calendar discrepancy.
    tables = [(1809900,410,{'SUN':(42,14,14),'MOON':(39,44,29),'SUN_APSIS':(77,17,23),
                            'MOON_APOGEE':(81,56,9),'MOON_NODE':(42,48,10)}),
              (1811981,393,{'SUN':(293,17,1),'MOON':(99,44,19),'MOON_APOGEE':(313,43,1)}),
              # B p. 358 gives 12′43″ for accumulated retrograde motion.
              # Complement 317°12′43″ to obtain the node's longitude.
              (1809900,411,{'SUN':(42,14,40),'MOON_NODE':(42,47,17)})]
    rows = []
    for day,page,values in tables:
        state = epoch_rules.phase_state(day,'KALI_CIVIL_AHARGANA')['phases_deg']
        for key,(d,m,s) in values.items():
            printed = 3600*d+60*m+s
            delta = (state[key]*3600-printed+648000)%1296000-648000
            rows.append(dict(source=f'B PDF {page}',printed_kali_days=day,quantity=key,
                             print_dms=f'{d}°{m:02}′{s:02}″',printed_arcsec=printed,
                             engine_arcsec_exact=str(state[key]*3600),
                             engine_minus_print_arcsec=f'{float(delta):+.6f}'))
    return rows


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--whish',nargs=2,type=Path,metavar=('PDF','XML'))
    parser.add_argument('--book',type=Path)
    args = parser.parse_args()
    if args.book:
        verify(args.book,BOOK_SHA)
    if args.whish:
        write('WHISH_14.csv',scans(*args.whish))
    refs = previous.references()+[dict(id=i,document=d,locator_note=n,url=u) for i,d,n,u in EXTRA]
    write('REFERENCES_14.csv',refs)
    lines = ['# SS-ACCURACY-14 references','',
             'The 39 earlier entries retain their IDs. [Penn passages](PENN_LINKS_12.csv) and [Whish scans](WHISH_14.csv) link to images or PDF pages. B is a supplied print scan. Its page numbers count from 1 in the PDF.','']
    for r in refs:
        name = r['document']
        if r['url']:
            name = f'[{name}]({r["url"]})'
        lines.append(f'- **{r["id"]}** {name} — {r["locator_note"]}')
    (ROOT/'REFERENCES_14.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    write('CHAPTER_EVIDENCE_14.csv',chapters())
    write('DAY_CHECKS_14.csv',day_checks())
    write('PHASE_CHECKS_14.csv',phases())


if __name__ == '__main__':
    main()
