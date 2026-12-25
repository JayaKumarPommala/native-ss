"""Telemetry lifecycle, clocks and fixed-time forward request smoke checks."""
import json
from multiprocessing.connection import Connection
from multiprocessing.reduction import ForkingPickler
from pathlib import Path
import sys
import tempfile
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"optimized"))
import engine_telemetry as trace
from solver_v4 import run_request

with tempfile.TemporaryDirectory(prefix="ss-telemetry-test-") as directory:
    original_dump=ForkingPickler.__dict__["dumps"]
    original_load=ForkingPickler.__dict__["loads"]
    original_recv=Connection._recv_bytes
    trace.configure(directory,new=True)
    try:
        assert ForkingPickler.loads(ForkingPickler.dumps({"v":1}))=={"v":1}
        events=[json.loads(line) for f in Path(directory).glob("events-*.jsonl") for line in f.read_text().splitlines()]
        assert [x["operation"] for x in events]==["pickle_dumps","pickle_loads"]
    finally:
        trace.shutdown()
    assert ForkingPickler.__dict__["dumps"] is original_dump
    assert ForkingPickler.__dict__["loads"] is original_load
    assert Connection._recv_bytes is original_recv
    try:
        trace.configure(directory,new=True)
    except FileExistsError:
        pass
    else:
        raise AssertionError("must not mix separate runs in a nonempty directory")
    finally:
        trace.shutdown()

request={"zodiac":"nirayana","search_window":{"start":"1759-10-24T03:46:07","end":"1759-10-24T03:46:07"}}
clock=trace.Clock("request")
x=run_request(request,telemetry=clock)
stats=clock.finish()
assert x==run_request(request) and x["status"]=="FORWARD_ONLY"
assert len(x["grahas"])==9
assert "forward_chart" in stats["stages_ns"]
assert sum(stats["stages_ns"].values())==stats["wall_ns"]
assert sum(stats["stages_cpu_ns"].values())==stats["cpu_ns"]
print("PASS: telemetry lifecycle, empty-directory guard, pickle restoration, stage partition, and exact forward chart.")
