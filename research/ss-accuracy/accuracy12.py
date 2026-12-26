"""SS-only evidence audit. A manuscript number is not an observation."""
from fractions import Fraction as Q
from pathlib import Path
import sys

from accuracy05_text_audit import ROOT, read, write
sys.path.insert(0,str(ROOT.parents[1]/'optimized'))
from ss_accuracy import exact as e, ss_only as ss

PENN = 'https://openn.library.upenn.edu/Data/0002/mscoll390_item1817/data/web/2706_%04d_web.jpg'
NEEDS = (
    'Independently timed solar revolutions with endpoints and a civil-day convention',
    'Dated planetary positions with reference origin and independent phase inputs',
    'Measured shadow and gnomon lengths with latitude and local time',
    'Timed lunar eclipse contacts with event identification',
    'Local solar eclipse contacts with observer coordinates and clock reference',
    'Recorded eclipse orientations or contact tracks with scale and direction',
    'Timed conjunction with independently measured separation',
    'Star and planet coordinates at a common epoch with a defined frame',
    'First or last sightings with local horizon and observing conditions',
    'Measured crescent orientation and limb extent with date and site',
    'Separately observed declinations and times around a crossing',
    'Day lengths at identified latitudes and seasons for testable geography',
    'Independent clock or instrument trials with calibration and repeat error',
    'Timed intervals for the observable measures with specified time scale',
)


def audit():
    verses = read('MASTER_VERSE_LEDGER.csv')
    folios = read('PENN_FOLIOS_12.csv')
    samples = read('MANUSCRIPT_READINGS_12.csv')
    scans = {f['folio']:int(f['scan']) for f in folios}
    if len(scans)!=21 or len(set(s['verse_id'] for s in samples))!=len(samples):
        raise ValueError('Duplicate or missing evidence')
    for s in samples:
        s['image'] = PENN % scans[s['folio']]
        s['scope'] = 'LOCAL_READING_ONLY'
    digits = {s['verse_id']:int(s['reading']) for s in samples if s['reading'].isdigit()}
    checks = []
    def compare(vid,quantity,source,model,kind='PENN_NUMERAL'):
        checks.append(dict(verse_id=vid,quantity=quantity,evidence=kind,source=str(source),
                           engine=str(model),engine_minus_source=str(model-source),
                           agreement='YES' if model==source else 'NO',independent_observation='NO'))
    for vid,key in [('SS.1.15','SUN'),('SS.1.30','MARS'),('SS.1.31','JUPITER'),('SS.1.33','MOON_NODE')]:
        compare(vid,key+' magnitude',digits[vid],abs(e.REV[key]))
    for w in ss.WITNESSES:
        for i,vid in [(18,'SS.2.20'),(22,'SS.2.21'),(24,'SS.2.22')]:
            compare(vid,w+' entry '+str(i),digits[vid],ss.jy(Q(i*15,4),w))
    compare('SS.3.2','gnomon height in fingers',12,ss.gnomon(0)['hypotenuse_angula_approx'],'PENN_WORD')
    # A commentary figure marked as obtained by observation, without a log.
    year=sum(Q(x,60**i) for i,x in enumerate([365,15,30,22,30]))
    compare('SS.1.37','civil days per solar revolution',year,Q(e.CIVIL,e.MY),'KAPILESVARA_L2715')
    compare('SS.1.37','civil days per four-age cycle',year*e.MY,e.CIVIL,'DERIVED_SAME_YEAR')
    matrix = []
    ids = {v['verse_id'] for v in verses}
    if not all(r['verse_id'] in ids for r in samples):
        raise ValueError('Unmapped passage')
    for ch,need in zip(read('CHAPTER_VALIDATION_09.csv'),NEEDS,strict=True):
        n=ch['chapter']
        local=[s for s in samples if s['verse_id'].split('.')[1]==n]
        matrix.append(dict(chapter=n,name=ch['name'],verses=ch['verses'],direct_penn_passages=len(local),
                           penn_folios=' '.join(dict.fromkeys(s['folio'] for s in local)),
                           catalogue_note='XI.23 two reported readings' if n=='11' else '',
                           manuscript_status='PARTIAL' if local else 'NO_DIRECT_CHECK',
                           independent_events=0,observational_status='INSUFFICIENT_EVIDENCE',
                           missing_comparison=need))
    return samples,checks,matrix


if __name__=='__main__':
    samples,checks,matrix=audit()
    write('PENN_LINKS_12.csv',samples)
    write('NUMERICAL_EVIDENCE_12.csv',checks)
    write('CHAPTER_EVIDENCE_12.csv',matrix)
