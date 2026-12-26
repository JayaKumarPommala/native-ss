"""Re-run the flagged links, verify Whish crops, prepare a strict reading register."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
from PIL import Image
from diagnose import link_case, literal, run_accuracy_request
from ss_accuracy import resolution18
from accuracy05_text_audit import read, write
import grantha16


def audit(evidence_log=None):
    rows=[];fields=[]
    for old in read('LINK_REVIEW_17.csv'):
        ch,f,op=old['step'].split(':',2)
        args,_,_=link_case(f,op)
        result=run_accuracy_request(dict(mode='source_accuracy',profile=resolution18.PROFILE,
            operation='review',arguments={'step':dict(id=old['step'],chapter=int(ch),formula_id=f,
                                                      operation=op,arguments=literal(args))}))['result']
        issues=result['issues']
        if evidence_log is not None and result['source_evidence']:
            evidence_log.append(dict(step=old['step'],evidence=result['source_evidence']))
        if len(issues)!=int(old['original_markers']):raise ValueError('prior marker count changed')
        rows.append(dict(step=old['step'],before=old['source_disposition'],status=result['source_disposition18'],
                         remaining_markers=result['remaining_issue_count'],
                         calculation_open_markers=result['source_calculation_open_count'],
                         observation_certification=result['observation_certification'],
                         dispositions=json.dumps(Counter(x['disposition18'] for x in issues),sort_keys=True)))
        fields.extend(dict(step=old['step'],**i) for i in issues)
    if len(rows)!=26 or len(fields)!=190:raise ValueError('incomplete replay')
    return rows,fields


def verified_sides(folder):
    """Compare exact file hashes to archived crop register."""
    sides={}
    for row in read('SIDES_16.csv'):
        side=row['side']
        path=folder/f'{int(side[:-1]):02d}{side[-1]}.png'
        if hashlib.sha256(path.read_bytes()).hexdigest()!=row['png_sha256']:
            raise ValueError(f'leaf hash mismatch {side}')
        sides[side]=(row,path)
    return sides


def material_review(folder):
    """Observed broad writing extent from contact sheets of all 44 sides.
    Does not infer verse order, number, script reading or line boundaries.
    """
    rows=[]
    for side,(r,path) in verified_sides(folder).items():
        with Image.open(path) as im:
            w,h=im.size
        kind='MULTILINE_WRITING' if side not in ('22r','22v') else 'SINGLE_LONG_UPPER_INSCRIPTION' if side=='22r' else 'FAINT_SPARSE_LEFT_MARKS'
        note='Writing spans most of leaf; binding cords occlude local regions.'
        if side=='1r':note+=' Marginal annotation visible at left.'
        if side=='22r':note='Upper inscription only; other bands may be grooves or surface marks.'
        if side=='22v':note='Faint left-side marks; no dense verse body visible at contact-sheet scale.'
        rows.append(dict(side=side,capture=r['capture'],half=r['half'],width=w,height=h,
                         png_sha256=r['png_sha256'],visual_extent=kind,notes=note,
                         candidate_bands=r['bands'],reading_status='UNTRANSCRIBED'))
    return rows


def compare_readings(records,folder):
    """Image-linked diplomatic readings from two declared independent reviewers.

    Coordinates identify specific text, including multiple rectangles per verse.
    The reviewer declarations are retained, never treated as authenticated
    identities. Matching entries still require scholarly adjudication.
    """
    sides=verified_sides(folder)
    known={r['verse_id'] for r in read('WHISH_VERSES_17.csv')}
    groups={}
    for r in records:
        if set(r)!={'verse_id','reviewer','regions','grantha'}:raise ValueError('explicit reading fields required')
        vid=r['verse_id']
        if vid not in known and not vid.startswith('WHISH_EXTRA.'):raise ValueError('unrecognized verse or additional-text ID')
        reviewer=r['reviewer'].strip()
        if not reviewer or not r['regions']:raise ValueError('reviewer and image regions required')
        locations=[]
        for region in r['regions']:
            if set(region)!={'side','box','sha256'}:raise ValueError('explicit cropped-image anchor required')
            row,path=sides[region['side']]
            box=region['box']
            with Image.open(path) as im:
                if len(box)!=4 or any(type(x) is not int for x in box) or not (0<=box[0]<box[2]<=im.width and 0<=box[1]<box[3]<=im.height):
                    raise ValueError('invalid image region')
                if hashlib.sha256(im.crop(box).tobytes()).hexdigest()!=region['sha256']:
                    raise ValueError('region hash mismatch')
            locations.append((region['side'],tuple(box),region['sha256']))
        if len(set(locations))!=len(locations):raise ValueError('repeated region')
        text=grantha16.iast(r['grantha'])
        if not grantha16.normal(text):raise ValueError('empty reading')
        g=groups.setdefault(vid,{})
        if reviewer in g:raise ValueError('duplicate reviewer for verse')
        g[reviewer]=(locations,text,r['grantha'])
    rows=[]
    for vid,g in sorted(groups.items()):
        values=list(g.values())
        same_regions=all(x[0]==values[0][0] for x in values)
        same_reading=all(x[2]==values[0][2] for x in values)
        complete=all('?' not in x[1] for x in values)
        status='AGREEMENT_AWAITING_ADJUDICATION' if len(g)>=2 and same_regions and same_reading and complete else 'REVIEW_REQUIRED'
        rows.append(dict(verse_id=vid,reviewers=sorted(g),regions_match=same_regions,readings_match=same_reading,
                         complete=complete,status=status,authentication='OPEN',readings=list(g.values())))
    return rows


def main():
    p=argparse.ArgumentParser()
    p.add_argument('--sides',required=True,type=Path)
    p.add_argument('--readings',type=Path)
    p.add_argument('--collation-output',type=Path)
    args=p.parse_args()
    evidence=[]
    rows,fields=audit(evidence)
    write('LINK_REVIEW_18.csv',rows);write('FIELD_REVIEW_18.csv',fields)
    from diagnose import ROOT
    (ROOT/'SOURCE_PROOFS_18.json').write_text(json.dumps(evidence,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    write('WHISH_MATERIAL_18.csv',material_review(args.sides))
    queue=[]
    for old in read('WHISH_VERSES_17.csv'):
        queue.append(dict(**old,material_review='COMPLETE_SIDE_INVENTORY',image_regions='',
                          diplomatic_review='OPEN',commentary_crosscheck='UNALIGNED_TO_WHISH'))
    if len(queue)!=500:raise ValueError('verse inventory changed')
    write('WHISH_VERSES_18.csv',queue)
    if args.readings:
        if not args.collation_output:raise ValueError('explicit collation output required')
        output=compare_readings(json.loads(args.readings.read_text()),args.sides)
        with args.collation_output.open('x',encoding='utf-8') as f:
            json.dump(output,f,ensure_ascii=False,indent=2)
    print(Counter(x['status'] for x in rows))
    print(Counter(x['disposition18'] for x in fields))


if __name__=='__main__':main()
