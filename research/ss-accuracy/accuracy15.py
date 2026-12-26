"""Reconcile the two midnights without changing the SS calendar or epoch."""
import argparse
from fractions import Fraction as Q
from hashlib import sha256
from pathlib import Path
import tarfile
from xml.etree import ElementTree

from accuracy14 import ROOT, read, write, verify, XML_SHA, BASE, PDF, epoch_rules
from ss_accuracy import r94_workflows as r94

TAR_SHA = '9c58d1e04c9a7c4100d14c2edf36d3c0bf7c421757c3a33f162fb2700571813b'
CAT = 'https://archive.org/download/catalogueofsouth00roya/catalogueofsouth00roya.pdf'
SERVICE = ('https://iiif.archive.org/image/iiif/3/raswhish12-12%2fraswhish12-12_jp2.zip'
           '%2fraswhish12-12_jp2%2fraswhish12-12_{:04d}.jp2')
RATIO = Q(167128,393675)  # B, p. 340. West of the SS reference meridian.
SIDEREAL = RATIO * Q(epoch_rules.e.CIVIL,epoch_rules.e.CIVIL + epoch_rules.e.MY)


def calendar():
    rows = []
    # Independent elapsed civil days from the B p.34 table and the appendix dates.
    for name,month,tithi,elapsed in [
        ('Jan 1',9,7,0),('Jan 24',10,0,23),('Feb 6 preceding midnight',10,13,36),
        ('Feb 7 following midnight',10,14,37),('Feb 22',11,0,52)]:
        a = epoch_rules.ahargana_calendar(4960,month,tithi,year_origin='KALI_START',
                                          intercalation_adjustment=0)
        civil = 714404108572 - int(epoch_rules.KALI_DAYS) + elapsed
        rows.append(dict(boundary=name,months=month,tithis_elapsed=tithi,
                         lunar_tithis=a['lunar_tithis'],omitted=a['omitted_tithis'],
                         omitted_fraction=str(a['omitted_fraction']),engine_day=a['kali_ahargana'],
                         civil_day=civil,delta_days=a['kali_ahargana']-civil,
                         current_lord=a['lords']['day_current']))
    return rows


def opposition():
    """Solve first, then classify boundaries. No use of the printed event day as seed."""
    anchor = calendar()[1]['engine_day']
    events = r94.Session(r94.EPOCH+anchor,r94.EPOCH+anchor+29).events('FULL_MOON')
    if events['status'] != 'COMPUTED' or len(events['events']) != 1:
        raise ValueError('Expected one opposition in the Magha interval')
    root = events['events'][0]['jd'] - r94.EPOCH
    core = r94.Core()
    rows = []
    for label,offset in [('SS meridian',Q(0)),('Washington sidereal fraction',SIDEREAL),
                         ('Washington civil fraction sensitivity',RATIO)]:
        local = root-offset
        for day in (int(local),int(local)+1):
            t = r94.EPOCH+day+offset
            angle = (core.corrected(t,'Moon')['longitude_deg'] -
                     core.corrected(t,'Sun')['longitude_deg']) % 360
            rows.append(dict(convention=label,offset_days=str(offset),
                             boundary='preceding' if day<local else 'following',
                             kali_day=day,elongation_deg=f'{angle:.9f}',
                             tithis_elapsed=int(angle//12),current_tithi=int(angle//12)+1,
                             opposition_local_day=f'{float(local):.9f}',
                             hours_to_opposition=f'{float((local-day)*24):+.6f}'))
    return rows


def service(n):
    return SERVICE.format(n)+'/full/1824,/0/default.jpg'


def images(archive,xml,crops=None):
    verify(archive,TAR_SHA)
    verify(xml,XML_SHA)
    pages = {int(p.get('leafNum')):p for p in ElementTree.parse(xml).findall('.//page')}
    rows = {}
    if crops:
        from PIL import Image
        from io import BytesIO
        crops.mkdir(parents=True,exist_ok=True)
    with tarfile.open(archive) as tar:
        for member in tar:
            if not member.isfile():
                continue
            n = int(Path(member.name).stem.split('_')[-1])
            if n in rows or n not in pages:
                raise ValueError('Invalid capture number')
            raw = tar.extractfile(member).read()
            p = pages[n]
            rows[n] = dict(capture=n,kind=p.findtext('pageType'),member=member.name,
                           bytes=len(raw),sha256=sha256(raw).hexdigest())
            if crops and 173<=n<=195:
                x,y,w,h = [int(p.findtext('cropBox/'+k)) for k in 'xywh']
                with Image.open(BytesIO(raw)) as img:
                    box = img.rotate(int(p.findtext('rotateDegree'))).crop((x,y,x+w,y+h))
                    for side,leaf,y0,y1 in [('r',196-n,0,h//2),('v',195-n,h//2,h)]:
                        if 1<=leaf<=22:
                            box.crop((0,y0,w,y1)).save(crops/f'{leaf:02d}{side}.png')
    if set(rows)!=set(range(306)):
        raise ValueError('Incomplete JP2 inventory')
    return [rows[n] for n in sorted(rows)]


def folios():
    rows = []
    for leaf in range(1,23):
        for side,n,half in [('r',196-leaf,'upper'),('v',195-leaf,'lower')]:
            rows.append(dict(candidate_folio=f'{leaf}{side}',capture=n,half=half,
                             source='WJ WX WC',preview=service(n),pdf=PDF+f'#page={n}'))
    return rows


def ledger():
    entries = {r['verse_id']:r for r in read('WHISH_EXCERPTS_15.csv')}
    rows = []
    for v in read('MASTER_VERSE_LEDGER.csv'):
        key = v['verse_id']
        entry = entries.pop(key,None)
        rows.append(dict(verse_id=key,chapter=v['chapter'],archive_iast=v['sanskrit_iast_raw'],
                         previous_reading=v['accuracy11_decision'],
                         whish_evidence='CATALOGUE_EXCERPT' if entry else 'UNALIGNED',
                         candidate_side=entry['side'] if entry else '',
                         comparison=entry['comparison'] if entry else '',
                         direct_authentication='OPEN'))
    if entries or len(rows)!=500 or len({r['verse_id'] for r in rows})!=500:
        raise ValueError('Invalid verse coverage')
    return rows


def chapters(verses):
    rows = read('CHAPTER_EVIDENCE_14.csv')
    for row in rows:
        n = int(row['chapter'])
        group = [v for v in verses if int(v['chapter'])==n]
        if len(group)!=int(row['verses']):
            raise ValueError('Chapter size mismatch')
        ends = {1:'37',2:'65b',3:'104b'}
        row['commentary_end_in_catalogues'] = ends.get(n,row.pop('commentary_end_folio_from_RAS'))
        row['reference_ids'] += ' WC WJ WI'
        row['whish_text'] = 'CANDIDATE_SCAN_SEQUENCE'
        row['excerpt_comparisons'] = sum(bool(v['comparison']) for v in group)
        row['directly_authenticated'] = sum(v['direct_authentication']=='VERIFIED' for v in group)
    return rows


def references():
    rows = read('REFERENCES_14.csv')
    extra = [
        ('WC','M. Winternitz, A Catalogue of South Indian Sanskrit Manuscripts, London, 1902',
         'Whish 12(1) and 12(2), pp. 12–14, PDF 32–34, especially p. 13 note 1. Catalogue transcriptions.',CAT+'#page=32'),
        ('WJ','Royal Asiatic Society, Whish 12, archive original JPEG 2000 images',
         '306 captures. Root text candidate sequence 195 to 173. Member hashes in CAPTURES_15.csv.',BASE+'_orig_jp2.tar'),
        ('WI','Internet Archive IIIF service, Whish 12','Preview identifiers for individual captures in FOLIOS_15.csv.',
         SERVICE.format(195)+'/info.json')]
    notes = {'B':'PDF 86–90, 392–396 and 408. Midnight, elapsed days and opposition.',
             'RT':'I.51.4, extract line 364, treatment of the omitted fraction.',
             'KT':'Portal section 2, lines 176–177, omitted fraction and weekday.',
             'PT':'I, line 233, reference midnight.','G':'I.48–51, I.60–61, II.66.'}
    for row in rows:
        if row['id'] in notes:
            row['locator_note'] += ' '+notes[row['id']]
    rows.extend(dict(id=k,document=d,locator_note=l,url=u) for k,d,l,u in extra)
    write('REFERENCES_15.csv',rows)
    lines = ['# SS-ACCURACY-15 references','',
             '[Whish sides](FOLIOS_15.csv) · [JP2 inventory](CAPTURES_15.csv) · [Penn passages](PENN_LINKS_12.csv)','']
    for r in rows:
        name = r['document']
        if r['url']:
            name = f'[{name}]({r["url"]})'
        lines.append(f'- **{r["id"]}** {name} — {r["locator_note"]}')
    (ROOT/'REFERENCES_15.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--originals',nargs=2,type=Path,metavar=('TAR','XML'))
    parser.add_argument('--crops',type=Path)
    args = parser.parse_args()
    if args.crops and not args.originals:
        parser.error('--crops requires --originals')
    if args.originals:
        write('CAPTURES_15.csv',images(*args.originals,args.crops))
    references()
    verses = ledger()
    for name,rows in [('FOLIOS',folios()),('WHISH_VERSES',verses),('CHAPTER_EVIDENCE',chapters(verses)),
                      ('BOUNDARIES',calendar()),('OPPOSITION',opposition())]:
        write(name+'_15.csv',rows)
