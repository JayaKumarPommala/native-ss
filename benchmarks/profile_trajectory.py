"""Profile the complete downstream find() worker for its existing regression seed."""
import argparse
import cProfile
from pathlib import Path
import pstats
import shutil
import subprocess
import sys
import tempfile
import time
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
ap = argparse.ArgumentParser(description=__doc__)
ap.add_argument("--source-dir", type=Path, default=ROOT/"optimized",
                help="Engine source directory (use a checkout of the OPT-01 commit for prior profiling)")
ap.add_argument("--output", type=Path, required=True)
args = ap.parse_args()
with tempfile.TemporaryDirectory(prefix="native-ss-profile-") as tmp:
    source=Path(tmp)/"engine"
    shutil.copytree(args.source_dir,source,ignore=shutil.ignore_patterns("*.so","*.log","__pycache__"))
    subprocess.run(["sh","build_dbm.sh"],cwd=source,check=True)
    sys.path.insert(0,str(source))
    import constraint_rerun as c
    known=np.array([[391,-1,42692305]],dtype=np.int64)
    k,_=c.k_candidates(known)
    prof=cProfile.Profile()
    start=time.perf_counter()
    ct,witnesses=prof.runcall(c.find,(k[0],"regression"))
    elapsed=time.perf_counter()-start
    with args.output.open("w") as out:
        print(f"{len(witnesses)} witnesses, {elapsed:.5f}s under profiler",ct,file=out)
        stats=pstats.Stats(prof,stream=out).strip_dirs().sort_stats("cumulative")
        stats.print_stats(35)
        stats.sort_stats("tottime").print_stats(35)
