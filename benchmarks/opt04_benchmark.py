"""Whole bounded trajectory benchmark: new process per run, identical six workers.

Run in a full Git clone to include the pinned OPT-02 implementation. All output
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
OPT03 = "1c8490df01507cfc950ce1f8082c1b8717a4b104"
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
        assert git("rev-parse", f"{OPT03}:{path}").decode().strip() == expected
        # Working tree, index and new files, excluding generated ignored artifacts.
        assert not git("status", "--porcelain", "--untracked-files=all", "--", path), path
        assert not git("diff", OPT03, "--", path), path


def run(args):
    verify_frozen()
    variants = ("baseline", "opt03", "opt04")
    records = {v: [] for v in variants}
    expected = json.loads((ROOT / "benchmarks/opt03/full_engine.json").read_text())["parity"]
    shape = None
    with tempfile.TemporaryDirectory(prefix="native-ss-full-") as work:
        work = Path(work)
        ignore = shutil.ignore_patterns("__pycache__", "*.so", "*.log", "angular_seeds_table.npy",
                                        "constraint_rerun_results.json", "*.jsonl.gz")
        shutil.copytree(ROOT / "baseline", work / "baseline", ignore=ignore)
        shutil.copytree(ROOT / "optimized", work / "opt04", ignore=ignore)
        # Trusted pinned archive from this repository; extract only the optimized directory.
        archive = git("archive", "--format=tar", OPT03, "optimized")
        with tarfile.open(fileobj=io.BytesIO(archive)) as tar:
            tar.extractall(work, filter="data")
        (work / "optimized").rename(work / "opt03")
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
                if shape is None:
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
        "opt03_commit": OPT03,
        "baseline_tree": FROZEN_BASELINE_TREE,
        "data_tree": FROZEN_DATA_TREE,
        "platform": platform.platform(), "python": platform.python_version(),
        "numpy": np.__version__, "scipy": scipy.__version__, "logical_cpus": os.cpu_count(),
        "execution_order": order, "runs": records, "median_seconds": medians,
        "result": shape, "parity": expected,
        "speedup_vs_baseline": medians["baseline"]/medians["opt04"],
        "speedup_vs_opt03": medians["opt03"]/medians["opt04"],
    }
    Path(args.output).parent.mkdir(parents=True, exist_ok=True)
    Path(args.output).write_text(json.dumps(result, indent=2)+"\n")
    print(json.dumps(medians), flush=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--repeat", type=int, default=3)
    ap.add_argument("--output", default=str(ROOT/"benchmarks"/"opt04"/"full_engine.json"))
    args = ap.parse_args()
    if args.repeat < 1:
        ap.error("--repeat must be positive")
    run(args)
