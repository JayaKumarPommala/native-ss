"""Hash-verified, multi-view Grantha glyph proposals. No text completion."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageOps
from scipy.ndimage import uniform_filter
import grantha16 as old
from accuracy05_text_audit import read, write


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def square(image, margin=0.15):
    """Keep aspect ratio, add proportional white border."""
    w,h=image.size
    side=max(w,h)+2*max(1,round(max(w,h)*margin))
    result=Image.new('L',(side,side),255)
    result.paste(image,((side-w)//2,(side-h)//2))
    return result


def views(line,box,binary):
    x0,y0,x1,y1=box
    raw=line.crop(box).convert('L')
    gray=np.asarray(raw,dtype=np.float32)
    bg=uniform_filter(gray,25)
    contrast=np.clip(255-6*np.maximum(0,bg-gray-4),0,255).astype('uint8')
    return {'legacy':binary,'square_binary':square(binary),
            'local_gray':square(Image.fromarray(contrast)),
            'raw_gray':square(ImageOps.autocontrast(raw,cutoff=2))}


def consensus(predictions):
    """Agreement is a diagnostic, never a calibrated probability."""
    winners=[p[0][0] for p in predictions.values()]
    top,count=Counter(winners).most_common(1)[0]
    unanimous=count==len(winners)
    return dict(agreement=count,views=len(winners),
                proposal=top if unanimous else '?',
                status='UNVERIFIED_CONSENSUS' if unanimous else 'ABSTAIN_VIEW_DISAGREEMENT')


def run(sides,weights):
    model=old.GlyphReader(weights)
    byside={r['side']:r for r in read('SIDES_16.csv')}
    lines=read('LINES_16.csv')
    rows=[]
    for side,meta in byside.items():
        path=sides/f'{int(side[:-1]):02d}{side[-1]}.png'
        if digest(path)!=meta['png_sha256']:
            raise ValueError(f'PNG hash mismatch: {side}')
        with Image.open(path) as im:
            sampled=False
            for line in (l for l in lines if l['line_id'].startswith(side+'-')):
                crop=im.crop((0,int(line['y0']),im.width,int(line['y1'])))
                if hashlib.sha256(crop.tobytes()).hexdigest()!=line['crop_sha256']:
                    raise ValueError('band hash mismatch')
                item=old.sample(crop) if not sampled else None
                row=dict(line_id=line['line_id'],crop_sha256=line['crop_sha256'],box='',predictions='',
                         agreement=0,views=0,proposal='?',status='BAND_HASH_VERIFIED' if sampled else 'NO_COMPONENT_PROPOSAL')
                if item:
                    sampled=True
                    box,glyph=item
                    predictions={k:model.predict(v) for k,v in views(crop,box,glyph).items()}
                    row.update(box=' '.join(map(str,box)),predictions=json.dumps(predictions,ensure_ascii=False),
                               **consensus(predictions))
                rows.append(row)
        print(side,len(rows),flush=True)
    write('GLYPH_VIEWS_17.csv',rows)
    print(Counter(r['status'] for r in rows),flush=True)


def register():
    """Complete verse inventory, independent from OCR proposals."""
    rows=[]
    for v in read('WHISH_VERSES_15.csv'):
        rows.append(dict(verse_id=v['verse_id'],chapter=v['chapter'],
                         catalogue_evidence=v['whish_evidence'],candidate_side=v['candidate_side'],
                         verified_line_ids='',diplomatic_grantha='',status='OPEN',
                         reason='DIRECT_IMAGE_READING_REQUIRED'))
    if len(rows)!=500 or len({r['verse_id'] for r in rows})!=500:
        raise ValueError('verse inventory changed')
    write('WHISH_VERSES_17.csv',rows)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--sides',type=Path,required=True)
    p.add_argument('--weights',type=Path,required=True)
    args=p.parse_args()
    register()
    run(args.sides,args.weights)
