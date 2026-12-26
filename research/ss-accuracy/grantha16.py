"""Whish 12: image segmentation, isolated glyph suggestions and diplomatic collation."""
import argparse
import csv
import hashlib
import json
import re
import unicodedata
from pathlib import Path
from difflib import SequenceMatcher

import numpy as np
from scipy.ndimage import gaussian_filter1d, uniform_filter, label, find_objects
from scipy.signal import find_peaks
from scipy.special import softmax, ndtr
from accuracy05_text_audit import read, write, ROOT
from accuracy15 import folios, verify

WEIGHTS = 'af1df3c35d723045f955bb6d316e0db8c7d358dbfdec8ce669bf9e282dd11803'
LABELS = '𑌅𑌇𑌉𑌋𑌏𑌓𑌕𑌖𑌗𑌘𑌙𑌚𑌛𑌜𑌝𑌞𑌟𑌠𑌡𑌢𑌣𑌤𑌥𑌦𑌧𑌨𑌪𑌫𑌬𑌭𑌮𑌯𑌰𑌲𑌳𑌵𑌶𑌷𑌸𑌹'
CONS = dict(zip(LABELS[6:],'k kh g gh ṅ c ch j jh ñ ṭ ṭh ḍ ḍh ṇ t th d dh n p ph b bh m y r l ḷ v ś ṣ s h'.split(),strict=True))
VOWELS = dict(zip('𑌅𑌆𑌇𑌈𑌉𑌊𑌋𑍠𑌌𑍡𑌏𑌐𑌓𑌔','a ā i ī u ū ṛ ṝ ḷ ḹ e ai o au'.split(),strict=True))
SIGNS = dict(zip('𑌾𑌿𑍀𑍁𑍂𑍃𑍄𑍢𑍣𑍇𑍈𑍋𑍌𑍍',['ā','i','ī','u','ū','ṛ','ṝ','ḷ','ḹ','e','ai','o','au',''],strict=True))
MARKS = {'𑌂':'ṃ','𑌃':'ḥ','𑌁':'m̐','𑌽':"'",'।':'|','॥':'||',' ':' ','\n':' ','?':'?'}


def iast(text):
    """Preserve unknowns as explicit question marks. Never supply missing letters."""
    out=[]
    pending=False
    for c in unicodedata.normalize('NFC',text):
        if c in SIGNS:
            if not pending:
                raise ValueError('detached vowel or virama')
            out.append(SIGNS[c])
            pending=False
            continue
        if pending:
            out.append('a')
        pending=c in CONS
        if pending:
            out.append(CONS[c])
        elif c in VOWELS:
            out.append(VOWELS[c])
        elif c in MARKS:
            out.append(MARKS[c])
        else:
            raise ValueError(f'unsupported sign U+{ord(c):04X}')
    return ''.join(out)+('a' if pending else '')


def normal(text):
    return re.sub(r'[\s|0-9]+','',unicodedata.normalize('NFC',text).lower())


def collate(records,lines):
    """Only compare a supplied reading at its declared location, never fill from archive."""
    anchors={r['line_id']:r['crop_sha256'] for r in lines}
    archive={r['verse_id']:r for r in read('WHISH_VERSES_15.csv')}
    seen=set()
    results=[]
    for row in records:
        vid=row['verse_id']
        if vid in seen or vid not in archive:
            raise ValueError('unknown or repeated verse')
        seen.add(vid)
        ids=row['line_ids'].split()
        if not ids or len(ids)!=len(set(ids)) or any(i not in anchors for i in ids):
            raise ValueError('invalid scan line reference')
        if [anchors[i] for i in ids]!=row['crop_sha256'].split():
            raise ValueError('reading and line images differ')
        reading=iast(row['grantha'])
        a,b=normal(reading),normal(archive[vid]['archive_iast'])
        if not a:
            raise ValueError('empty reading')
        edits=[(op,a[i:j],b[k:l]) for op,i,j,k,l in SequenceMatcher(None,a,b,autojunk=False).get_opcodes() if op!='equal']
        results.append(dict(verse_id=vid,line_ids=row['line_ids'],grantha=row['grantha'],iast=reading,
                            comparison='INCOMPLETE' if '?' in a else 'VARIANT' if edits else 'NORMALIZED_MATCH',
                            edits=json.dumps(edits,ensure_ascii=False),authentication='REVIEW_REQUIRED'))
    return results


class GlyphReader:
    """Pinned ViT inference on 224px RGB glyphs. No remote code, no language model."""
    def __init__(self,path):
        verify(path,WEIGHTS)
        with path.open('rb') as f:
            header=json.loads(f.read(int.from_bytes(f.read(8),'little')))
            offset=f.tell()
        weights=np.memmap(path,mode='r',dtype='<f4',offset=offset)
        self.params={}
        for name,spec in header.items():
            if name=='__metadata__':
                continue
            start,end=spec['data_offsets']
            self.params[name]=weights[start//4:end//4].reshape(spec['shape'])

    def predict(self,image):
        from PIL import Image
        w=self.params
        def linear(x,k):
            return x@w[k+'.weight'].reshape(len(w[k+'.bias']),-1).T+w[k+'.bias']
        def norm(x,k):
            z=x-x.mean(-1,keepdims=True)
            return z/np.sqrt((z*z).mean(-1,keepdims=True)+1e-12)*w[k+'.weight']+w[k+'.bias']
        rgb=image.convert('RGB').resize((224,224),Image.Resampling.BILINEAR)
        a=np.asarray(rgb,dtype=np.float32)/127.5-1
        patches=a.reshape(14,16,14,16,3).transpose(0,2,4,1,3).reshape(196,-1)
        x=linear(patches,'vit.embeddings.patch_embeddings.projection')
        x=np.vstack((w['vit.embeddings.cls_token'][0],x))+w['vit.embeddings.position_embeddings'][0]
        for i in range(12):
            k=f'vit.encoder.layer.{i}.'
            z=norm(x,k+'layernorm_before')
            q,key,value=[linear(z,k+'attention.attention.'+s).reshape(197,12,64).transpose(1,0,2)
                         for s in ('query','key','value')]
            heads=softmax((q@key.transpose(0,2,1))/8,axis=-1)@value
            x=x+linear(heads.transpose(1,0,2).reshape(197,768),k+'attention.output.dense')
            h=linear(norm(x,k+'layernorm_after'),k+'intermediate.dense')
            x=x+linear(h*ndtr(h),k+'output.dense')
        scores=softmax(linear(norm(x[0],'vit.layernorm'),'classifier'))
        return [(LABELS[i],round(float(scores[i]),6)) for i in scores.argsort()[-3:][::-1]]


def segment(image):
    """Estimate overlapping horizontal line bands from local ink density."""
    w,h=image.size
    gray=np.asarray(image.convert('L').resize((w//3,h//3)),dtype=np.float32)
    ink=np.clip(uniform_filter(gray,11)-gray-5,0,36)
    ink[gray<24]=0
    # Trim the frame and use medians across strips to reduce binding-hole influence.
    strips=np.array_split(ink[:,w//36:-w//36],15,axis=1)
    profiles=np.array([gaussian_filter1d(s.mean(axis=1),2) for s in strips])
    # Align slight slopes before taking the median. Keep the original crop coordinates.
    reference=np.median(profiles,axis=0)
    corrected=[]
    for profile in profiles:
        shift=max(range(-12,13),key=lambda n:np.dot(reference,np.roll(profile,n)))
        corrected.append(np.roll(profile,shift))
    density=np.median(corrected,axis=0)
    curve=gaussian_filter1d(density,3)
    peaks=find_peaks(curve,distance=20,prominence=0.17,height=0.55)[0]
    return [(max(0,int(y)*3-80),min(h,int(y)*3+80)) for y in peaks]


def sample(line):
    """A single component proposal for model diagnostics, never a whole line reading."""
    from PIL import Image
    a=np.asarray(line.convert('L'),dtype=np.float32)
    ink=np.clip((uniform_filter(a,25)-a-7)*6,0,255)
    ink[a<18]=0
    components,_=label(ink>55,structure=np.ones((3,3)))
    choices=[]
    for idx,(ys,xs) in enumerate(find_objects(components),1):
        w,h=xs.stop-xs.start,ys.stop-ys.start
        if not (30<=w<=85 and 35<=h<=85 and 480<xs.start<line.width-480):
            continue
        if abs(ys.start+ys.stop-line.height)>45:
            continue
        mask=components[ys,xs]==idx
        if not 0.12<mask.mean()<0.52:
            continue
        choices.append((abs(w-h)+abs(ys.start+ys.stop-line.height),idx,xs,ys))
    if choices:
        _,idx,xs,ys=min(choices)
        box=(xs.start,ys.start,xs.stop,ys.stop)
        mask=components[ys,xs]==idx
        pixels=np.where(mask,0,255).astype('uint8')
        return box,Image.fromarray(np.pad(pixels,5,constant_values=255))
    return None


def scan(folder,weights):
    from PIL import Image
    reader=GlyphReader(weights) if weights else None
    lines=[];samples=[];sides=[]
    for row in folios():
        side=row['candidate_folio']
        path=folder/f'{int(side[:-1]):02d}{side[-1]}.png'
        with Image.open(path) as img:
            bands=segment(img)
            sides.append(dict(side=side,capture=row['capture'],half=row['half'],bands=len(bands),preview=row['preview'],
                              png_sha256=hashlib.sha256(path.read_bytes()).hexdigest()))
            sampled=False
            for n,(y0,y1) in enumerate(bands,1):
                line=img.crop((0,y0,img.width,y1))
                key=f'{side}-{n:02d}'
                lines.append(dict(line_id=key,y0=y0,y1=y1,width=img.width,
                                  crop_sha256=hashlib.sha256(line.tobytes()).hexdigest()))
                if reader and not sampled:
                    item=sample(line)
                    if item:
                        box,glyph=item
                        guesses=reader.predict(glyph)
                        samples.append(dict(line_id=key,box_in_band=str(box),suggestions=json.dumps(guesses,ensure_ascii=False),
                                            status='UNVERIFIED_COMPONENT'))
                        sampled=True
    write('SIDES_16.csv',sides)
    write('LINES_16.csv',lines)
    if samples:
        write('GLYPH_PROBES_16.csv',samples)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--sides',type=Path)
    p.add_argument('--weights',type=Path)
    p.add_argument('--readings',type=Path)
    args=p.parse_args()
    if args.sides:
        scan(args.sides,args.weights)
    if args.readings:
        with args.readings.open(encoding='utf-8-sig',newline='') as f:
            rows=collate(csv.DictReader(f),read('LINES_16.csv'))
        if not rows:
            p.error('empty readings file')
        write('COLLATION_16.csv',rows)
