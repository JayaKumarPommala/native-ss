"""Run baseline or optimization in isolation; compare archived outputs exactly."""
import argparse, sys, json, hashlib, datetime as dt, logging
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parents[1]
a=argparse.ArgumentParser()
a.add_argument('variant',choices=['baseline','optimized'])
a.add_argument('--output',required=True)
args=a.parse_args()
sys.path.insert(0,str(P/args.variant))
import native_model as n
from solver_v4 import solve, tests, run_request, vec
import blind_reverse as b
from phase_model import PhaseModel
from variable_phase import FreePhase
logging.basicConfig(level=logging.ERROR)
BODIES=('Sun','Moon','Mercury','Venus','Mars','Jupiter','Saturn','Rahu','Ketu')
rng=np.random.default_rng(20261225)
dates=np.r_[np.linspace(-1e7,1e7,10001),rng.uniform(-3e6,3e6,10000),[-1.,-0.0000001,0.,1e-7,1.,n.D,-n.D]]
hashes={};counts={}
def check(label,x):
    v=np.asarray(x)
    if v.dtype.kind=='f':
        assert np.all(np.isfinite(v)),label
    hashes[label]=hashlib.sha256(v.tobytes()).hexdigest()
    counts[label]=int(v.size)
for numeric in ('table','smooth'):
  for sign in (-1,1):
    m=n.Native(numeric,sign)
    key=f'{numeric}/{sign}'
    for k in BODIES:
      check(key+'/'+k,m.graha(dates,k))
      check(key+'/scalar/'+k,[m.graha(float(d),k) for d in dates[::250]])
    for k in BODIES[2:7]:
      for stage,v in m.planet_stages(dates[::97],k).items():check(key+'/'+k+'/'+stage,v)
    for k in BODIES[:7]:check(key+'/motion/'+k,m.native_bhukti(dates[::97],k))
    check(key+'/ayana',m.ayana(dates))
    batch=m.positions(dates,BODIES) if hasattr(m,'positions') else np.stack([m.graha(dates,k) for k in BODIES],axis=-1)
    check(key+'/batch',batch)
    assert np.array_equal(batch,np.stack([m.graha(dates,k) for k in BODIES],axis=-1))
    d=np.arange(-80000,80001,5000,dtype=float)
    check(key+'/midnight',m.solar_event(d))
    check(key+'/noon',m.solar_event(d,True))
    check(key+'/middle',m.middle_window(d))
    for kind in ('geo','center','limb'):check(key+'/horizon/'+kind,m.hclock(d+.01,kind))
    check(key+'/phase',[m.phase_event(float(x),180) for x in d])
    for t in [0.,-.731,370.341,976.846]:
      for type_ in (PhaseModel,FreePhase):
        model=type_(numeric,sign,42692305,391)
        check(f'{key}/{type_.__name__}/{t}',[model.graha(t,k) for k in BODIES])
    # Compare all lunar roots, not just accepted ones: exact daily brackets
    # across random ranges, including zero wrap, target-at-grid and partial spans.
    if args.variant=='optimized':
      from solver_v4 import moon_brackets
      from audit_fit import bound
      for i in range(50):
        st=float(rng.uniform(-1e6,2e6));width=float(rng.uniform(.001,1500))
        g=np.linspace(st,st+width,int(np.ceil(width))+1)
        target=float(m.graha(g[len(g)//2],'Moon')) if i%2==0 else float(rng.uniform(0,360))
        moon=lambda t:n.wrap(m.graha(t,'Moon')-target)
        r=moon(g);ix=np.flatnonzero((r[:-1]<=0)&(r[1:]>0))
        lo,hi=moon_brackets(g,moon,bound('Moon')[0])
        assert np.array_equal(lo,g[ix]) and np.array_equal(hi,g[ix+1])
      # restore RNG state equivalence not necessary; dates already fixed.
# Full positive inverse test suite, plus external chart rejection and
# one Moon-only underconstrained window, both zodiac frames and signs.
solves=tests()
req=json.loads((P/args.variant/'input_1906.json').read_text())
solves.append(run_request(req))
for frame in ('nirayana','tropical'):
  for num in ('table','smooth'):
    for sg in (-1,1):
      m=n.Native(num,sg);t=b.datetime_to_native(dt.datetime(1759,10,24,3,46,7))
      off=m.ayana(t) if frame=='tropical' else 0.
      tar={k:float(n.mod(m.graha(t,k)+off)) for k in ('Sun','Moon','Saturn')}
      solves.append(solve(tar,t-1500,t+1500,frame,m))
      solves.append(solve({'Moon':tar['Moon']},t-30,t+30,frame,m))
for s in solves:
  assert s['status'] in ('FEASIBLE','REJECTED','BOUNDARY_UNRESOLVED')
out={'variant':args.variant,'hashes':hashes,'counts':counts,'checks':sum(counts.values()),'inverse':solves}
Path(args.output).write_text(json.dumps(out,indent=2)+'\n')
print(args.variant,'numeric values',out['checks'],'inverse cases',len(solves))
