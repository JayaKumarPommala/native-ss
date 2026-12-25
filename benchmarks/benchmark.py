"""Independent process per engine; warm, repeated, alternating execution externally."""
import argparse, sys, time, json, platform, statistics, datetime as dt, logging
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parents[1]
a=argparse.ArgumentParser();a.add_argument('variant',choices=['baseline','optimized']);a.add_argument('--output',required=True);a.add_argument('--repeat',type=int,default=7)
args=a.parse_args()
sys.path.insert(0,str(P/args.variant))
from native_model import Native
from solver_v4 import run_request,solve
import blind_reverse as b
logging.basicConfig(level=logging.ERROR)
rng=np.random.default_rng(20261225)
m=Native('table',-1);days=np.linspace(-800000,1900000,100000)
names=('Sun','Moon','Mercury','Venus','Mars','Jupiter','Saturn','Rahu','Ketu')
req=json.loads((P/args.variant/'input_1906.json').read_text())
t=b.datetime_to_native(dt.datetime(1759,10,24,3,46,7))
targets={k:float(m.graha(t,k)) for k in ('Sun','Moon','Saturn')}
start=b.datetime_to_native(dt.datetime(500,1,1));end=b.datetime_to_native(dt.datetime(2026,12,26))
def batch():
    return m.positions(days,names) if hasattr(m,'positions') else np.stack([m.graha(days,k) for k in names],axis=-1)
def scalar():
    return [m.graha(float(x),'Moon') for x in days[::100]]
work={
 'moon_100k':lambda:m.graha(days,'Moon'),
 'navagraha_100k':batch,
 'scalar_moon_1k':scalar,
 'inverse_1527y_full_rejection':lambda:run_request(req),
 'inverse_1527y_positive':lambda:solve(targets,start,end,'nirayana',m)
}
stats={}
for name,f in work.items():
    f();times=[]
    for i in range(args.repeat):
        st=time.perf_counter_ns();v=f();times.append((time.perf_counter_ns()-st)/1e6)
    stats[name]={'median_ms':statistics.median(times),'min_ms':min(times),'max_ms':max(times),'samples_ms':times}
    print(args.variant,name,stats[name]['median_ms'],flush=True)
Path(args.output).write_text(json.dumps({'variant':args.variant,'platform':platform.platform(),'python':platform.python_version(),'numpy':np.__version__,'results':stats},indent=2)+'\n')
