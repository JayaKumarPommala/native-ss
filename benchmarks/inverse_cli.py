"""Fresh-process inverse JSON request-to-file benchmark for both engine versions."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import statistics
import subprocess
import sys
import tempfile
import time

ROOT=Path(__file__).resolve().parents[1]
ap=argparse.ArgumentParser(description=__doc__)
ap.add_argument("--repeat",type=int,default=3)
ap.add_argument("--output",required=True)
args=ap.parse_args()
if args.repeat<1:ap.error("--repeat must be positive")
negative=(ROOT/"baseline/input_1906.json").read_bytes()
fixture=json.loads((ROOT/"benchmarks/reference.json").read_text())["inverse"][0]
positive=json.dumps({
    "mode":"reverse_datetime_blind","blind_search":True,"no_epoch_hint":True,
    "zodiac":fixture["frame"],"search_window":{"start":"0500-01-01","end":"2026-12-25"},
    "constraints":[{"body":k,"lon":v} for k,v in fixture["target"].items()],
    "solver":{"allow_constant_calibration":False,"allow_modern_ephemeris_substitution":False}
}).encode()
out={"timed":"fresh Python interpreter, input JSON parse, 1527-year inverse solver, logging and output JSON file write",
     "results":{}}
with tempfile.TemporaryDirectory(prefix="native-ss-inverse-") as work:
    work=Path(work)
    variants=("baseline","optimized")
    for v in variants:
        shutil.copytree(ROOT/v,work/v,ignore=shutil.ignore_patterns("*.so","*.log","__pycache__","angular_seeds_table.npy"))
    for name,request,expected_status in (("rejection",negative,"REJECTED"),("positive",positive,"FEASIBLE")):
        expected=None
        records={v:[] for v in variants}
        for i in range(args.repeat):
            for v in (variants if i%2==0 else variants[::-1]):
                path=work/v
                (path/"request.json").write_bytes(request)
                start=time.perf_counter()
                run=subprocess.run([sys.executable,"solver_v4.py","--input","request.json","--output","response.json"],
                                   cwd=path,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
                elapsed=time.perf_counter()-start
                if run.returncode:raise RuntimeError(run.stdout.decode(errors="replace"))
                response=(path/"response.json").read_bytes()
                digest=hashlib.sha256(response).hexdigest()
                if expected is None:expected=digest
                assert digest==expected,(name,v,digest,expected)
                assert json.loads(response)["status"]==expected_status
                records[v].append(elapsed)
                print(name,v,f"{elapsed:.3f}s",expected_status,digest[:12],flush=True)
        out["results"][name]={"input_sha256":hashlib.sha256(request).hexdigest(),
                              "output_sha256":expected,"status":expected_status,
                              "samples_seconds":records,"median_seconds":{v:statistics.median(r) for v,r in records.items()}}
Path(args.output).write_text(json.dumps(out,indent=2)+"\n")
