"""Fresh and warm source API benchmarks; every exposed formula, both state paths."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import platform
import statistics
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import perf_counter
import numpy as np

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tests'))
from recovered_profile_regression import request, ICRE, UNVE, ICRE_CASES, UNVE_CASES, run_request
from ss_recovered import unve_native as u

def benchmark(reqs, repeat):
    times=[]
    expected=None
    for _ in range(repeat+1):
        t=perf_counter()
        responses=[run_request(q) for q in reqs]
        c=perf_counter()
        raw=json.dumps(responses,sort_keys=True,allow_nan=False,separators=(',',':')).encode()
        end=perf_counter()
        sha=hashlib.sha256(raw).hexdigest()
        if expected is None: expected=sha
        assert sha==expected
        times.append({'compute_and_response_seconds':c-t,'json_encode_seconds':end-c,'end_to_end_seconds':end-t})
    times=times[1:]
    return {'requests':len(reqs),'response_bytes':len(raw),'sha256':expected,'runs':times,
            'median_seconds':{k:statistics.median(x[k] for x in times) for k in times[0]}}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--repeat',type=int,default=7)
    p.add_argument('--output',type=Path,default=ROOT/'benchmarks/opt04/recovered_benchmark.json')
    a=p.parse_args()
    assert a.repeat>0
    dates=np.linspace(-100000,2100000,1024).tolist()
    workloads={
        'all_38_procedures':[request(ICRE,x,y) for x,y in ICRE_CASES.items()]+[request(UNVE,x,y) for x,y in UNVE_CASES.items()],
        'icre_7168_states':[request(ICRE,'state',dict(ahargana=dates,with_velocity=True))],
        'unve_5120_states':[request(UNVE,'state',dict(julian_day=[x+u.E for x in dates],with_velocity=True))],
    }
    result={'platform':platform.platform(),'python':platform.python_version(),'numpy':np.__version__,
            'logical_cpus':os.cpu_count(),'timed':'in-process request dispatch, archived calculation, result normalization and JSON bytes; no subprocess or IPC inside engine',
            'workloads':{k:benchmark(v,a.repeat) for k,v in workloads.items()}}
    # Cold CLI includes process startup, loading request JSON and writing response.
    with TemporaryDirectory() as tmp:
        work=Path(tmp)
        cold={}
        for key in ('icre_7168_states','unve_5120_states'):
            r=work/'request.json';o=work/'response.json'
            r.write_text(json.dumps(workloads[key][0]))
            expected=run_request(workloads[key][0])
            trials=[]
            for _ in range(3):
                t=perf_counter()
                subprocess.run([sys.executable,str(ROOT/'optimized/solver_v4.py'),'--input',str(r),'--output',str(o)],
                    cwd=work,check=True,capture_output=True)
                trials.append(perf_counter()-t)
                assert json.loads(o.read_text())==expected
            cold[key]={'runs_seconds':trials,'median_seconds':statistics.median(trials)}
        result['cold_cli']=cold
    a.output.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:v['median_seconds'] for k,v in result['workloads'].items()},indent=2))

if __name__=='__main__':main()
