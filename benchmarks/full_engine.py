"""Whole bounded trajectory benchmark: new process per run, identical six workers.

Run in a full Git clone to include the pinned OPT-01 implementation. All output
files are created outside the source tree. Every run must match the full
decompressed JSONL stream and result JSON byte-for-byte, not only counts.
"""
import argparse
import gzip
import hashlib
import io
import json
import os
import platform
from pathlib import Path
import shutil
import statistics
import subprocess
import sys
import tarfile
import tempfile
import time
import numpy as np
import scipy

ROOT = Path(__file__).resolve().parents[1]
OPT01 = "70be435a8c6a3d2dae7c80c7237fefe6e49dd400"
OPT02 = "fe850c2b2aff3e040c2927b651f1e80f4232ab8c"
FROZEN_BASELINE_TREE = "e22aa23b910a6e72c6b6ebe70f673619aebc8807"
FROZEN_DATA_TREE = "29b04d2b7715f3b015c598d2f387d9ecdaae6e53"


def git(*args):
    return subprocess.check_output(["git", "-C", str(ROOT), *args])


def digest_stream(stream):
    h = hashlib.sha256()
    for chunk in iter(lambda: stream.read(1 << 20), b""):
        h.update(chunk)
    return h.hexdigest()


def verify_frozen():
    for path, expected in (("baseline", FROZEN_BASELINE_TREE), ("data", FROZEN_DATA_TREE)):
        assert git("rev-parse", f"{OPT01}:{path}").decode().strip() == expected
        # Working tree, index and new files, excluding generated ignored artifacts.
        assert not git("status", "--porcelain", "--untracked-files=all", "--", path), path
        assert not git("diff", OPT01, "--", path), path


def run(args):
    verify_frozen()
    variants = ("baseline", "opt01", "opt02")
    records = {v: [] for v in variants}
    expected = None
    with tempfile.TemporaryDirectory(prefix="native-ss-full-") as work:
        work = Path(work)
        ignore = shutil.ignore_patterns("__pycache__", "*.so", "*.log", "angular_seeds_table.npy",
                                        "constraint_rerun_results.json", "*.jsonl.gz")
        shutil.copytree(ROOT / "baseline", work / "baseline", ignore=ignore)
        # Keep historical comparisons reproducible after later optimizations.
        for commit, variant in ((OPT01, "opt01"), (OPT02, "opt02")):
            archive = git("archive", "--format=tar", commit, "optimized")
            with tarfile.open(fileobj=io.BytesIO(archive)) as tar:
                tar.extractall(work, filter="data")
            (work / "optimized").rename(work / variant)
        for v in variants:
            path = work / v
            shutil.copy2(ROOT / "data/angular_seeds_table.npy", path)
            subprocess.run(["sh", "build_dbm.sh"], cwd=path, check=True)
        # Rotating Latin-square order ensures each variant occupies each position.
        order = []
        for i in range(args.repeat):
            order.append([variants[(j + i) % len(variants)] for j in range(len(variants))])
            for v in order[-1]:
                path = work / v
                start = time.perf_counter()
                proc = subprocess.run([sys.executable, "constraint_rerun.py"], cwd=path,
                                      stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
                elapsed = time.perf_counter() - start
                if proc.returncode:
                    raise RuntimeError(proc.stdout.decode(errors="replace"))
                summary = (path / "constraint_rerun_results.json").read_bytes()
                with gzip.open(path / "constraint_rerun_witnesses.jsonl.gz", "rb") as stream:
                    witnesses = digest_stream(stream)
                outputs = {"result_sha256": hashlib.sha256(summary).hexdigest(),
                           "witness_jsonl_sha256": witnesses}
                if expected is None:
                    expected = outputs
                    first = json.loads(summary)
                    shape = {k: first[k] for k in first if k != "groups"}
                    shape["group_count"] = len(first["groups"])
                assert outputs == expected, (v, outputs, expected)
                # Tiny stdout log is captured; all actual result and witness writing is timed.
                records[v].append({"seconds": elapsed, **outputs})
                print(f"round={i+1} {v} {elapsed:.3f}s exact parity: {outputs['witness_jsonl_sha256'][:12]}", flush=True)
    medians = {v: statistics.median(x["seconds"] for x in records[v]) for v in variants}
    result = {
        "scope": "complete bounded common-trajectory run, not an exhaustive Mahayuga search",
        "timed": "fresh Python process, imports, seed generation/loading/screen, six worker processes, all interval closures, witness JSONL/gzip and summary writes; build/data staging excluded",
        "opt01_commit": OPT01,
        "opt02_commit": OPT02,
        "baseline_tree": FROZEN_BASELINE_TREE,
        "data_tree": FROZEN_DATA_TREE,
        "platform": platform.platform(), "python": platform.python_version(),
        "numpy": np.__version__, "scipy": scipy.__version__, "logical_cpus": os.cpu_count(),
        "execution_order": order, "runs": records, "median_seconds": medians,
        "result": shape, "parity": expected,
        "speedup_vs_baseline": medians["baseline"]/medians["opt02"],
        "speedup_vs_opt01": medians["opt01"]/medians["opt02"],
    }
    Path(args.output).parent.mkdir(parents=True, exist_ok=True)
    Path(args.output).write_text(json.dumps(result, indent=2)+"\n")
    print(json.dumps(medians), flush=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--repeat", type=int, default=3)
    ap.add_argument("--output", default=str(ROOT/"benchmarks"/"opt02"/"full_engine.json"))
    args = ap.parse_args()
    if args.repeat < 1:
        ap.error("--repeat must be positive")
    run(args)
