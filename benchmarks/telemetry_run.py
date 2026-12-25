"""Run paired normal/diagnostic full-engine trials and aggregate JSONL event logs."""
import argparse
from collections import Counter, defaultdict
import gzip
import hashlib
import json
from pathlib import Path
import platform
import shutil
import statistics
import subprocess
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parents[1]
OPT02 = "fe850c2b2aff3e040c2927b651f1e80f4232ab8c"


def digest(stream):
    h = hashlib.sha256()
    for buf in iter(lambda: stream.read(1 << 20), b""):
        h.update(buf)
    return h.hexdigest()


def aggregate(directory):
    events = [json.loads(line) for f in sorted(Path(directory).glob("events-*.jsonl"))
              for line in f.open()]
    tasks = [e for e in events if e["event"] == "worker_task"]
    parent = [e for e in events if e["event"] == "parent_run"]
    inverse = [e for e in events if e["event"] == "inverse_run"]
    assert len(parent)+len(inverse)==1, "incomplete or mixed run"
    p=(parent or inverse)[0]
    for row in [p]+tasks:
        assert sum(row["stages_ns"].values()) == row["wall_ns"]
        assert sum(row["stages_cpu_ns"].values()) == row["cpu_ns"]
    if inverse:
        assert not tasks
        return {"inverse": p}
    assert len(tasks) == p["tasks"] and all(t["status"]=="ok" for t in tasks)
    assert sum(t["witnesses"] for t in tasks) == p["witnesses"]
    sums = {k: Counter() for k in ("stages_ns","stages_cpu_ns","stage_visits",
                                   "detail_ns","detail_calls","detail_results","counters")}
    workers = defaultdict(lambda: dict(tasks=0,witnesses=0,wall_ns=0,cpu_ns=0,peak_process_rss_bytes=0))
    for task in tasks:
        for key, c in sums.items():
            c.update(task[key])
        w=workers[task["pid"]];w["tasks"]+=1;w["witnesses"]+=task["witnesses"]
        w["wall_ns"]+=task["wall_ns"];w["cpu_ns"]+=task["cpu_ns"]
        w["peak_process_rss_bytes"]=max(w["peak_process_rss_bytes"],task["peak_process_rss_bytes"] or 0)
    assert sums["detail_calls"]["dbm.close"] == sums["counters"]["DBM_calls"] + sums["detail_calls"]["dbm.witness"]
    assert sums["detail_calls"]["dbm.native_close"] == sums["detail_calls"]["dbm.close"]
    assert sums["detail_results"]["dbm.close:0"] == sums["counters"]["DBM_negative_cycle"]
    ipc=defaultdict(lambda: dict(calls=0,bytes=0,wall_ns=0,max_bytes=0))
    for e in events:
        if e["event"]!="ipc":continue
        key="/".join((e["role"],e["operation"],e.get("type","all")))
        rec=ipc[key];rec["calls"]+=1;rec["bytes"]+=e["bytes"]
        rec["wall_ns"]+=e["end_ns"]-e["start_ns"];rec["max_bytes"]=max(rec["max_bytes"],e["bytes"])
    sent=ipc["worker/pickle_dumps/_ResultItem"]
    received=ipc["parent/pickle_loads/_ResultItem"]
    assert sent["calls"]==received["calls"] and sent["bytes"]==received["bytes"]
    return {"parent": p, "worker_totals": dict(tasks=len(tasks),witnesses=sum(t["witnesses"] for t in tasks),
            wall_ns=sum(t["wall_ns"] for t in tasks),cpu_ns=sum(t["cpu_ns"] for t in tasks),
            **{k:dict(v) for k,v in sums.items()}),
            "per_worker": dict(workers), "ipc": dict(ipc),
            "slowest_tasks": [{k:t[k] for k in ("source","seed","pid","wall_ns","cpu_ns","witnesses","stages_ns")}
                              for t in sorted(tasks,key=lambda x:-x["wall_ns"])[:10]]}


def write_json(file,value):
    Path(file).write_text(json.dumps(value,indent=2)+"\n")


def run(args):
    output=Path(args.output).resolve()
    output.mkdir(parents=True,exist_ok=True)
    if (output/"summary.json").exists():raise FileExistsError("choose a fresh output directory")
    prior=subprocess.check_output(["git","-C",str(ROOT),"rev-parse",OPT02]).decode().strip()
    subprocess.run(["git","-C",str(ROOT),"diff","--exit-code",prior,"--","baseline","data"],check=True)
    expected=json.loads((ROOT/"benchmarks/opt02/full_engine.json").read_text())["parity"]
    trials={"normal":[],"telemetry":[]};analyses=[]
    with tempfile.TemporaryDirectory(prefix="native-ss-telemetry-") as work:
        work=Path(work);engine=work/"engine"
        shutil.copytree(ROOT/"optimized",engine,ignore=shutil.ignore_patterns("*.so","*.log","__pycache__",
                      "angular_seeds_table.npy","constraint_rerun_results.json","*.jsonl.gz"))
        shutil.copy2(ROOT/"data/angular_seeds_table.npy",engine)
        subprocess.run(["sh","build_dbm.sh"],cwd=engine,check=True)
        for i in range(args.repeat):
            for mode in (("normal","telemetry") if i%2==0 else ("telemetry","normal")):
                logs=work/f"trace-{i+1}"
                cmd=[sys.executable,"constraint_rerun.py"]
                if mode=="telemetry":cmd+=["--telemetry-dir",str(logs)]
                t=time.perf_counter()
                p=subprocess.run(cmd,cwd=engine,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
                elapsed=time.perf_counter()-t
                if p.returncode:raise RuntimeError(p.stdout.decode(errors="replace"))
                with (engine/"constraint_rerun_results.json").open("rb") as stream:r=digest(stream)
                with gzip.open(engine/"constraint_rerun_witnesses.jsonl.gz","rb") as stream:w=digest(stream)
                parity=dict(result_sha256=r,witness_jsonl_sha256=w)
                assert parity==expected,(mode,parity,expected)
                trials[mode].append(dict(round=i+1,wall_seconds=elapsed,**parity))
                if mode=="telemetry":
                    analysis=aggregate(logs);analyses.append(analysis)
                    if i==0:
                        shutil.copytree(logs,output/"raw_trajectory")
                        (output/"trajectory_console.log").write_bytes(p.stdout)
                print(f"round {i+1} {mode:9s} {elapsed:.3f}s; exact OPT-02 output parity",flush=True)
        # Profile the existing full inverse rejection and a known positive
        # synthetic fixture, with exact response parity in both logger modes.
        negative=(ROOT/"baseline/input_1906.json").read_bytes()
        fixture=json.loads((ROOT/"benchmarks/reference.json").read_text())["inverse"][0]
        positive=json.dumps({"mode":"reverse_datetime_blind","blind_search":True,"no_epoch_hint":True,
            "zodiac":fixture["frame"],"search_window":{"start":"0500-01-01","end":"2026-12-25"},
            "constraints":[{"body":k,"lon":v} for k,v in fixture["target"].items()],
            "solver":{"allow_constant_calibration":False,"allow_modern_ephemeris_substitution":False}}).encode()
        inverse={}
        prior_cli=json.loads((ROOT/"benchmarks/opt02/inverse_cli.json").read_text())["results"]
        for name,request in (("rejection",negative),("positive",positive)):
            (engine/"request.json").write_bytes(request);vals={}
            for mode in ("normal","telemetry"):
                logs=work/f"inverse-{name}"
                cmd=[sys.executable,"solver_v4.py","--input","request.json","--output","response.json"]
                if mode=="telemetry":cmd+=["--telemetry-dir",str(logs)]
                t=time.perf_counter()
                p=subprocess.run(cmd,cwd=engine,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
                elapsed=time.perf_counter()-t
                if p.returncode:raise RuntimeError(p.stdout.decode(errors="replace"))
                with (engine/"response.json").open("rb") as stream:h=digest(stream)
                assert h==prior_cli[name]["output_sha256"]
                vals[mode]=dict(wall_seconds=elapsed,response_sha256=h)
                if mode=="telemetry":
                    vals["analysis"]=aggregate(logs)
                    shutil.copytree(logs,output/f"raw_inverse_{name}")
                print(f"inverse {name} {mode}: {elapsed:.3f}s exact response parity",flush=True)
            inverse[name]=vals
    med={k:statistics.median(t["wall_seconds"] for t in v) for k,v in trials.items()}
    result=dict(platform=platform.platform(),python=platform.python_version(),opt02_commit=prior,
                trials=trials,median_seconds=med,diagnostic_overhead_percent=100*(med["telemetry"]/med["normal"]-1),
                full_output_parity=expected,analyses=analyses,inverse=inverse,
                notes="Parent exclusive wall stages; worker exclusive stages summed over six parallel processes; DBM method and IPC measurements inclusive. Timings include instrumentation overhead. Raw events retained for the first diagnostic run.")
    write_json(output/"summary.json",result)
    print("median seconds",med,"diagnostic overhead %",result["diagnostic_overhead_percent"],flush=True)


if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--repeat",type=int,default=3)
    ap.add_argument("--output",required=True)
    ap.add_argument("--aggregate-only",type=Path,help="Aggregate a completed telemetry directory to --output JSON file")
    args=ap.parse_args()
    if args.repeat < 1:ap.error("--repeat must be positive")
    if args.aggregate_only:write_json(args.output,aggregate(args.aggregate_only))
    else:run(args)
