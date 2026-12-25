"""Paired full trajectory legacy/sharded traces, exact archived output parity."""
import argparse
import gzip
import json
from pathlib import Path
import shutil
import statistics
import subprocess
import sys
import tempfile
import time
from telemetry_run import aggregate, digest, ROOT

def run(args):
    out=Path(args.output).resolve()
    out.mkdir(parents=True,exist_ok=True)
    if (out/"telemetry_compare.json").exists():
        raise FileExistsError("choose a fresh output directory")
    expected=json.loads((ROOT/"benchmarks/opt02/full_engine.json").read_text())["parity"]
    modes=("legacy","sharded")
    trials={m:[] for m in modes}
    with tempfile.TemporaryDirectory(prefix="ss-output-comparison-") as work:
        work=Path(work)
        engine=work/"engine"
        shutil.copytree(ROOT/"optimized",engine,ignore=shutil.ignore_patterns("*.so","*.log","__pycache__",
                      "angular_seeds_table.npy","constraint_rerun_results.json","*.jsonl.gz"))
        shutil.copy2(ROOT/"data/angular_seeds_table.npy",engine)
        subprocess.run(["sh","build_dbm.sh"],cwd=engine,check=True)
        for i in range(args.repeat):
            for mode in (modes if i%2==0 else modes[::-1]):
                trace=work/f"{mode}-{i+1}"
                start=time.perf_counter()
                proc=subprocess.run([sys.executable,"constraint_rerun.py","--output-mode",mode,
                    "--telemetry-dir",str(trace)],cwd=engine,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
                elapsed=time.perf_counter()-start
                if proc.returncode:raise RuntimeError(proc.stdout.decode(errors="replace"))
                with (engine/"constraint_rerun_results.json").open("rb") as f:r=digest(f)
                with gzip.open(engine/"constraint_rerun_witnesses.jsonl.gz","rb") as f:w=digest(f)
                parity=dict(result_sha256=r,witness_jsonl_sha256=w)
                assert parity==expected,(mode,parity)
                a=aggregate(trace)
                trials[mode].append(dict(round=i+1,wall_seconds=elapsed,parity=parity,analysis=a))
                if i==0:
                    shutil.copytree(trace,out/f"raw_{mode}")
                    (out/f"{mode}_console.log").write_bytes(proc.stdout)
                print(f"{mode} {elapsed:.3f}s; exact output parity",flush=True)
    result=dict(trials=trials,median_seconds={m:statistics.median(t["wall_seconds"] for t in trials[m]) for m in modes},
      notes="Instrumented runs only. Exclusive parent stages; worker cumulative stages overlap across processes. IPC sizes are result pickle payload, not total pipe traffic.")
    (out/"telemetry_compare.json").write_text(json.dumps(result,indent=2)+"\n")
    print(result["median_seconds"],flush=True)

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--repeat",type=int,default=2)
    p.add_argument("--output",required=True)
    a=p.parse_args()
    if a.repeat<1:p.error("--repeat must be positive")
    run(a)
