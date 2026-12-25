"""Exact JSONL order and manifest group reduction, including ties and empty tasks."""
import gzip
import json
from pathlib import Path
import sys
import tempfile
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"optimized"))
from witness_output import ShardWriter,add_group,merge_groups,append_shard

def record(i,relative,delta,source="independent"):
    return dict(source=source,seed=[1,2,3],tier="A",mode="completed",month="normal",
        paksha="bright",gap_sunrises=1,svati=False,relative=relative,midnight_delta_min=delta,id=i)

tasks=[[record(0,[0.0,2],2),record(1,[-0.0,1],-1)],[],[record(2,[0.0,3],1),
    record(3,[1,4],.5,"archive")],[record(4,[-0.0,-3],-1)]]
expected={}
for batch in tasks:
    for r in batch:add_group(expected,r)
def encode(records):
    return "".join(json.dumps(r,separators=(",",":"))+"\n" for r in records).encode()
with tempfile.TemporaryDirectory() as d:
    manifests={}
    # Finish in reverse task order, consume in input order.
    for i in reversed(range(len(tasks))):
        with ShardWriter(d,i) as writer:
            for r in tasks[i]:writer.add(r)
        manifests[i]=writer.manifest()
        assert manifests[i]["raw_bytes"]==len(encode(tasks[i]))
    groups={}
    dest=Path(d)/"final.gz"
    with dest.open("wb") as f:
        for i in range(len(tasks)):
            append_shard(f,d,i,manifests[i])
            merge_groups(groups,manifests[i]["groups"])
    assert gzip.decompress(dest.read_bytes())==encode(r for batch in tasks for r in batch)
    assert json.dumps(list(groups.values()))==json.dumps(list(expected.values()))
    assert next(iter(groups.values()))["example"]["id"]==1
    assert list(Path(d).iterdir())==[dest]
print("PASS: ordered multi-member gzip, empty task, exact JSONL bytes, group order/extrema/ties and shard cleanup")
