"""Exercise actual common-trajectory screen and full downstream find() on fixed seeds."""
import argparse,sys,time,json,hashlib,statistics
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parents[1]
a=argparse.ArgumentParser();a.add_argument('variant',choices=['baseline','optimized']);a.add_argument('--output',required=True);a.add_argument('--repeat',type=int,default=7);a.add_argument('--full-seeds',type=int,default=3)
args=a.parse_args()
sys.path.insert(0,str(P/args.variant))
import constraint_rerun as c
from native_model import Native,D
rng=np.random.default_rng(74187);N=2000000
seeds=np.column_stack((rng.integers(0,1000,N),rng.choice([-1,1],N),rng.integers(0,D,N)))
seeds=seeds[(c.BASE+seeds[:,2]+seeds[:,0]*(D%7)-1)%7==3]
known=np.array([[391,-1,42692305]],dtype=np.int64)
# identical to the random portion of original bounded rerun plus held-out known seed.
def screen():return c.k_candidates(seeds)
screen();times=[]
for _ in range(args.repeat):
    st=time.perf_counter_ns();k,envelope=screen();times.append((time.perf_counter_ns()-st)/1e6)
kb,_=c.k_candidates(known)
tasks=np.vstack([kb,k[:max(0,args.full_seeds-len(kb))]])
r=[]
for row in tasks:
    st=time.perf_counter_ns();ct,witnesses=c.find((row,'regression'))
    elapsed=(time.perf_counter_ns()-st)/1e6
    blob=json.dumps(witnesses,separators=(',',':'),sort_keys=True).encode()
    r.append(dict(seed=row[:3].astype(int).tolist(),counters=dict(ct),witness_count=len(witnesses),sha256=hashlib.sha256(blob).hexdigest(),elapsed_ms=elapsed))
    print(args.variant,'seed',r[-1]['seed'],'witnesses',len(witnesses),'ms',elapsed,flush=True)
out=dict(variant=args.variant,independent_draws=N,weekday_seeds=len(seeds),angular_envelope=envelope,geometric_candidates=len(k),candidate_hash=hashlib.sha256(k.tobytes()).hexdigest(),known_hash=hashlib.sha256(kb.tobytes()).hexdigest(),screen_median_ms=statistics.median(times),screen_samples_ms=times,full_tasks=r)
Path(args.output).write_text(json.dumps(out,indent=2)+'\n')
print(args.variant,'weekday seeds',len(seeds),'envelope',envelope,'candidates',len(k),'screen median ms',out['screen_median_ms'],flush=True)
