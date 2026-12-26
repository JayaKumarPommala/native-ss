"""Replay source comparisons offline without turning colophons into observations."""
import csv
from fractions import Fraction as Q

import sys
from accuracy05_text_audit import ROOT, read, write

sys.path.insert(0, str(ROOT.parents[1]/'optimized'))
from ss_accuracy import ss_only, exact


def tsv(name):
    with (ROOT/(name+'_13.tsv')).open(encoding='utf-8',newline='') as f:
        return list(csv.DictReader(f, delimiter='\t'))


def references():
    refs=tsv('DOCUMENTS')
    for ms in tsv('NEPAL_RECORDS'):
        refs.append(dict(id=ms['id'], document=ms['reel_title']+' · '+ms['accession'],
                         locator_note='Catalogue excerpt. '+ms['locator_note'], url=ms['url']))
    return refs


def ayana():
    year=sum(d*10**i for i,d in enumerate((3,3,5,4)))
    elapsed=Q(year*exact.CIVIL,exact.MY)
    result=[]
    for branch in ('ADD','SUBTRACT'):
        value=ss_only.ayanamsa(elapsed,first_correction=branch)['ayanamsa_deg']
        result.append(dict(source='PS PT',kali_year=year,elapsed_mean_days=str(elapsed),
                           first_correction=branch,commentary_deg=14,engine_deg=str(value),
                           engine_minus_text_arcsec=str((value-14)*3600),
                           independent_observation='NO'))
    return result


def calendar():
    # Solar longitude = Moon minus elongation. Difference of two half-open
    # intervals has open endpoints. No inversion to a date or clock time.
    order=[s['name'] for s in ss_only.star_catalogue()['junction_stars']
           if s['name']!='ABHIJIT']
    result=[]
    for doc,name,tithi in [('N12','MULA',14),('N16','UTTARA_ASADHA',29)]:
        i=order.index(name)
        m=i*800
        d=(tithi-1)*720
        for half in (0,1):
            a=d+half*360
            z=exact.panchanga_angles(Q(m+400-a-180,60),Q(m+400,60))
            if (z['nakshatra_index_zero_based'], z['tithi_index_zero_based'],
                z['karana_half_tithi_index_zero_based'])!=(i,tithi-1,2*(tithi-1)+half):
                raise ValueError('Angular bin mismatch')
            result.append(dict(source=doc,nakshatra=name,tithi=tithi,half=half+1,
                               moon_arcmin=f'[{m},{m+800})',elongation_arcmin=f'[{a},{a+360})',
                               possible_sun_arcmin=f'({(m-a-360)%21600},{(m+800-a)%21600})',
                               scope='ANGULAR_CONSTRAINT_ONLY'))
    return result


def matrix():
    # Reference IDs mark where to inspect a claim, never inferred whole coverage.
    anchors=[
        'PENN N03 N04 N05 N06 N07 N09 N10 N18 N21','PENN N03 BL2 N12 N16',
        'PENN PS PT KP KT','PENN','G H','G H','G H','RT H R K',
        'G H','G H','N14 N16 N19 N20','BL1 N01 N17','BL1 N05','BL1 N01 N04 N05 N06 N07 N09 N10 N12 N18']
    rows=read('CHAPTER_EVIDENCE_12.csv')
    for r,s in zip(rows,anchors,strict=True):
        r['reference_ids']=s
        r['full_folio_collation']='NO'
        r['qualified_new_observations']=0
        r['certified']='NO'
    return rows


def main():
    refs=references()
    ids={r['id'] for r in refs}
    if len(ids)!=len(refs):
        raise ValueError('Duplicate ID')
    chapters=matrix()
    for row,key in [(r,'reference_ids') for r in chapters]+[(r,'sources') for r in tsv('DATE_REVIEW')]:
        if set(row[key].split())-ids:
            raise ValueError(row)
    write('REFERENCES_13.csv',refs)
    write('CHAPTER_EVIDENCE_13.csv',chapters)
    write('AYANA_COMPARISON_13.csv',ayana())
    write('CALENDAR_CONSTRAINTS_13.csv',calendar())
    lines=['# SS-ACCURACY-13 document register','',
           'Each link identifies a source or catalogue record. Nepal IDs refer to the reel, even where accession numbers repeat. Lines refer to the numbered extracts used for review. See [Penn imagery](PENN_LINKS_12.csv) for the 29 direct scan links.','']
    lines.extend(f"- **{r['id']}** [{r['document']}]({r['url']}) — {r['locator_note']}" for r in refs)
    (ROOT/'REFERENCES_13.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')


if __name__=='__main__':
    main()
