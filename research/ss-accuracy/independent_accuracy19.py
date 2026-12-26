"""Independent source arithmetic and kinematic consistency across epochs.

Reference module does not import engine. This harness alone compares them.
No fitted parameters, external sky observations or ephemerides.
"""
import csv
import json
from collections import defaultdict
from fractions import Fraction as F
from pathlib import Path
import sys
import math
from statistics import mean
import random
import mpmath as mp

ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parents[1]/'optimized'))
import independent_ss_reference as ref
from ss_accuracy import planet_rules

WITNESSES=tuple(ref.JYA)
NATIVE_START=1872000
NATIVE_END=NATIVE_START+730
AXIS='KALI_CIVIL_AHARGANA'

def stats(values):
    return dict(n=len(values),max_abs=max(map(abs,values)),mean_abs=mean(map(abs,values)),
                rmse=math.sqrt(mean(x*x for x in values)))

def write(name,rows):
    with (ROOT/name).open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)

def engine(day,b,w):
    return planet_rules.planet_trace(day,AXIS,b,w,motion_radius='TRIJYA')

def sign(x):return 1 if x>0 else -1 if x<0 else 0

def root(fn,a,b):
    a,b=F(a),F(b);fa=fn(a);fb=fn(b)
    if fa==0:return a
    if fb==0:return b
    if sign(fa)==sign(fb):raise ValueError('not bracketed')
    for _ in range(30):
        c=(a+b)/2;fc=fn(c)
        if sign(fc)==0:return c
        if sign(fc)==sign(fa):a,fa=c,fc
        else:b=c
    return (a+b)/2

def run():
    # Fixed broad-epoch grid plus dense recent native interval, no date fitting.
    rng=random.Random(19001)
    points=sorted(set([F(i*1873000,511) for i in range(512)]+[F(NATIVE_START+i) for i in range(731)]
        +[F(rng.randrange(1873000*24),24) for _ in range(128)]))
    metrics=defaultdict(lambda:defaultdict(list));direction_counts=defaultdict(lambda:[0,0,0])
    dense=defaultdict(list);worst=defaultdict(lambda:(0,None))
    for w in WITNESSES:
        for t in points:
            for b in ref.BODIES:
                e=engine(t,b,w)
                a=ref.state(t,b,w)
                v=ref.velocity(t,b,w)
                continuous=ref.state(t,b,'CONTINUOUS')
                k=(w,b)
                errors={'longitude_arcsec':float(ref.diff(a[0],ref.m(e['true_longitude_deg']))*3600),
                        'latitude_arcsec':float((a[1]-ref.m(e['latitude_arcmin']))*60),
                        'mean_longitude_arcsec':float(ref.diff(a[2],ref.m(e['mean_state']['mean_longitude_deg']))*3600),
                        'table_vs_continuous_longitude_arcsec':float(ref.diff(a[0],continuous[0])*3600),
                        'table_vs_continuous_latitude_arcsec':float((a[1]-continuous[1])*60),
                        'bhukti_vs_derivative_arcmin_day':float(ref.m(e['traditional_motion_arcmin_day'])-v)}
                for field,value in errors.items():
                    metrics[k][field].append(value)
                    if abs(value)>worst[k+(field,)][0]:worst[k+(field,)]=(abs(value),t)
                direction_counts[k][0]+=1
                direction_counts[k][1]+=sign(v)!=sign(e['traditional_motion_arcmin_day'])
                if b in ref.SIGHRA:
                    direction_counts[k][2]+=(v<0)!=e['threshold_retrograde']
                    if t.denominator==1 and NATIVE_START<=t<=NATIVE_END:dense[k].append((t,v,e['traditional_motion_arcmin_day'],e['threshold_retrograde']))
        print(w,'completed',len(points)*len(ref.BODIES),flush=True)
    rows=[]
    for (w,b),fields in metrics.items():
        for name,values in fields.items():
            rows.append(dict(witness=w,body=b,quantity=name,**stats(values),
                             worst_native_day=str(worst[(w,b,name)][1] or 0)))
    write('INDEPENDENT_ACCURACY_19.csv',rows)
    write('MOTION_CONSISTENCY_19.csv',[dict(witness=w,body=b,samples=n,bhukti_sign_disagreement=x,
                                           commutation_disagreement=y if b in ref.SIGHRA else 'N/A')
        for (w,b),(n,x,y) in direction_counts.items()])
    stations=[]
    for (w,b),daily in dense.items():
        streams=[[],[],[]]
        for a,z in zip(daily,daily[1:]):
            t0,v0,b0,c0=a;t1,v1,b1,c1=z
            if t1-t0!=1:raise ValueError('daily interval not complete')
            for idx,(x,y) in enumerate(((v0,v1),(b0,b1))):
                if sign(x)!=sign(y):
                    fn=(lambda t:ref.velocity(t,b,w)) if idx==0 else (lambda t:engine(t,b,w)['traditional_motion_arcmin_day'])
                    streams[idx].append((root(fn,t0,t1),sign(y)))
            if c0!=c1:
                # Threshold is discontinuous; bisect Boolean direction directly.
                lo,hi=t0,t1
                for _ in range(30):
                    mid=(lo+hi)/2
                    if engine(mid,b,w)['threshold_retrograde']==c0:lo=mid
                    else:hi=mid
                streams[2].append(((lo+hi)/2,-1 if c1 else 1))
        # Match each event at most once, nearest same-direction candidates first.
        # A table-induced extra reversal must not reuse the same traditional station.
        maps=[]
        for stream in streams[1:]:
            pairs=sorted((abs(x-at),i,j) for i,(at,d) in enumerate(streams[0])
                         for j,(x,e) in enumerate(stream) if e==d and abs(x-at)<=30)
            assigned={};used=set()
            for _,i,j in pairs:
                if i not in assigned and j not in used:
                    assigned[i]=stream[j][0];used.add(j)
            maps.append(assigned)
        for i,(at,d) in enumerate(streams[0]):
            matched=[mapping.get(i) for mapping in maps]
            stations.append(dict(witness=w,body=b,transition='DIRECT_TO_RETROGRADE' if d==-1 else 'RETROGRADE_TO_DIRECT',
                derivative_day=float(at),bhukti_day=float(matched[0]) if matched[0] is not None else '',
                commutation_day=float(matched[1]) if matched[1] is not None else '',
                bhukti_offset_days=float(matched[0]-at) if matched[0] is not None else '',
                commutation_offset_days=float(matched[1]-at) if matched[1] is not None else ''))
    write('STATION_CONSISTENCY_19.csv',stations)
    parity=[row for row in rows if row['quantity'] in ('longitude_arcsec','latitude_arcsec','mean_longitude_arcsec')]
    if max(x['max_abs'] for x in parity)>1e-40:raise ValueError('reference arithmetic discrepancy exceeds tolerance')
    summary=dict(native_days=len(points),states=len(points)*len(ref.BODIES)*len(WITNESSES),
                 parity_fields=len(parity),max_reference_error_arcsec=max(x['max_abs'] for x in parity),
                 stations=len(stations),bhukti_station_matches=sum(bool(x['bhukti_day']) for x in stations),
                 commutation_station_matches=sum(bool(x['commutation_day']) for x in stations),native_station_interval=[NATIVE_START,NATIVE_END],
                 qualification='Source arithmetic agreement and kinematic consistency only; no independent sky observations.')
    (ROOT/'INDEPENDENT_SUMMARY_19.json').write_text(json.dumps(summary,indent=2)+'\n')
    print(json.dumps(summary),flush=True)

if __name__=='__main__':run()
