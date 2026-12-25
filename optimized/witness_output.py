"""Ordered worker-local witness files and compact result manifests.

The parent merges complete gzip members in task order: no decompression,
re-encoding, or per-witness IPC. Each task retains only group representatives.
"""
from pathlib import Path
import gzip
import json
import shutil
import numpy as np


def group_key(r):
    return (r["source"],tuple(r["seed"]),r["tier"],r["mode"],r["month"],
            r["paksha"],r["gap_sunrises"],r["svati"])


def add_group(groups,r):
    key=group_key(r)
    if key not in groups:
        groups[key]={"count":0,"min":r["relative"][:],"max":r["relative"][:],"example":r}
    a=groups[key]
    a["count"]+=1
    a["min"]=np.minimum(a["min"],r["relative"]).tolist()
    a["max"]=np.maximum(a["max"],r["relative"]).tolist()
    if abs(r["midnight_delta_min"])<abs(a["example"]["midnight_delta_min"]):
        a["example"]=r


def merge_groups(groups,partial):
    """Preserve first-seen group order, extrema, and strict first-witness tie rule."""
    for key,b in partial.items():
        if key not in groups:
            groups[key]=b
            continue
        a=groups[key]
        a["count"]+=b["count"]
        a["min"]=np.minimum(a["min"],b["min"]).tolist()
        a["max"]=np.maximum(a["max"],b["max"]).tolist()
        if abs(b["example"]["midnight_delta_min"])<abs(a["example"]["midnight_delta_min"]):
            a["example"]=b["example"]


def shard_path(directory,index):
    return Path(directory)/f"{index:08d}.jsonl.gz"


class ShardWriter:
    """Lazy file: tasks yielding zero witnesses create no gzip member."""
    def __init__(self,directory,index,telemetry=None):
        self.path=shard_path(directory,index)
        self.telemetry=telemetry
        self.groups={}
        self.count=0
        self.raw_bytes=0
        self.stream=None

    def __enter__(self):
        return self

    def add(self,r):
        if self.telemetry:self.telemetry.mark("worker_witness_json_encode")
        # Exactly the previous compact encoding including LF and UTF-8.
        line=(json.dumps(r,separators=(",",":"))+"\n").encode("utf-8")
        if self.telemetry:self.telemetry.mark("worker_gzip_write")
        if self.stream is None:
            self.stream=gzip.GzipFile(filename=str(self.path),mode="wb",compresslevel=3,mtime=0)
        self.stream.write(line)
        self.count+=1
        self.raw_bytes+=len(line)
        if self.telemetry:self.telemetry.mark("worker_group_aggregation")
        add_group(self.groups,r)

    def __exit__(self,exc_type,exc,tb):
        if self.stream is not None:
            if self.telemetry:self.telemetry.mark("worker_gzip_finalize")
            self.stream.close()
        return False

    def manifest(self):
        size=self.path.stat().st_size if self.count else 0
        return dict(count=self.count,groups=self.groups,raw_bytes=self.raw_bytes,compressed_bytes=size)


def append_shard(stream,directory,index,manifest):
    """Copy one complete gzip member, then release its temporary disk space."""
    path=shard_path(directory,index)
    if manifest["count"]==0:
        assert manifest["compressed_bytes"]==0 and not path.exists()
        return
    assert path.stat().st_size==manifest["compressed_bytes"]
    with path.open("rb") as f:
        shutil.copyfileobj(f,stream,length=1<<20)
    path.unlink()
