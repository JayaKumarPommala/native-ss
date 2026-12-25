"""Opt-in, process-local diagnostic telemetry. Never changes solver data.

Exclusive stage times partition a task/parent timeline. Method-level timings
are inclusive and may nest inside each other and the stages. IPC wait timings
are not pure transport time. No instrumentation is installed on the normal path.
"""
from collections import Counter
from functools import wraps
import json
import logging
import os
from pathlib import Path
import threading
from time import perf_counter_ns, process_time_ns

LOG = logging.getLogger("native_ss.telemetry")
_DIRECTORY = None
_PARENT_PID = None
_ACTIVE = None
_IPC_INSTALLED = False
_DBM_INSTALLED = False
_IPC_ORIGINALS = []


def peak_rss_bytes():
    try:
        import resource
        import sys
        x = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        return int(x if sys.platform == "darwin" else x * 1024)
    except ImportError:
        return None


def configure(directory, parent_pid=None, *, new=False, ipc=True):
    global _DIRECTORY, _PARENT_PID
    _DIRECTORY = Path(directory).resolve()
    _PARENT_PID = parent_pid if parent_pid is not None else os.getpid()
    if new:
        _DIRECTORY.mkdir(parents=True, exist_ok=True)
        if any(_DIRECTORY.iterdir()):
            raise FileExistsError(f"telemetry directory must be empty: {_DIRECTORY}")
    if ipc:
        install_ipc()


def event(kind, **fields):
    # One append per event, one file per process. Parent threads may append to
    # the same file: O_APPEND and a single write avoid interleaved JSON records.
    pid = os.getpid()
    row = dict(event=kind, pid=pid, role="parent" if pid == _PARENT_PID else "worker",
               **fields)
    data = (json.dumps(row, separators=(",", ":"), allow_nan=False) + "\n").encode()
    path = _DIRECTORY / f"events-{pid}.jsonl"
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o600)
    try:
        written = os.write(fd, data)
        if written != len(data):
            raise OSError("short telemetry append")
    finally:
        os.close(fd)


class Clock:
    """Monotonic wall and CPU clocks with mutually exclusive stage buckets."""
    def __init__(self, stage):
        self.start_ns = self.last_ns = perf_counter_ns()
        self.start_cpu_ns = self.last_cpu_ns = process_time_ns()
        self.stage = stage
        self.stages_ns = Counter()
        self.stages_cpu_ns = Counter()
        self.stage_visits = Counter()
        self.detail_ns = Counter()
        self.detail_calls = Counter()
        self.detail_results = Counter()

    def mark(self, stage):
        now = perf_counter_ns()
        cpu = process_time_ns()
        if self.stage is not None:
            self.stages_ns[self.stage] += now - self.last_ns
            self.stages_cpu_ns[self.stage] += cpu - self.last_cpu_ns
            self.stage_visits[self.stage] += 1
        self.last_ns, self.last_cpu_ns, self.stage = now, cpu, stage

    def detail(self, name, duration_ns):
        self.detail_ns[name] += duration_ns
        self.detail_calls[name] += 1

    def finish(self):
        self.mark(None)
        return dict(start_ns=self.start_ns, end_ns=self.last_ns,
                    wall_ns=self.last_ns-self.start_ns, cpu_ns=self.last_cpu_ns-self.start_cpu_ns,
                    stages_ns=dict(self.stages_ns), stages_cpu_ns=dict(self.stages_cpu_ns),
                    stage_visits=dict(self.stage_visits),
                    detail_ns=dict(self.detail_ns), detail_calls=dict(self.detail_calls),
                    detail_results=dict(self.detail_results), peak_process_rss_bytes=peak_rss_bytes())


def install_dbm():
    """Wrap existing methods in diagnostic worker processes only."""
    global _DBM_INSTALLED
    if _DBM_INSTALLED:
        return
    import dbm
    def wrap(name, original, status=False):
        @wraps(original)
        def timed(*args, **kwargs):
            clock = _ACTIVE
            if clock is None:
                return original(*args, **kwargs)
            start = perf_counter_ns()
            try:
                result = original(*args, **kwargs)
                if status:
                    clock.detail_results[f"{name}:{result}"] += 1
                return result
            finally:
                clock.detail(name, perf_counter_ns() - start)
        return timed
    for method in ("__init__", "copy", "close", "witness"):
        name = "dbm." + method
        setattr(dbm.DBM, method, wrap(name, getattr(dbm.DBM, method), method == "close"))
    # This includes Python-to-native ctypes dispatch, not just C++ instructions.
    dbm.cl = wrap("dbm.native_close", dbm.cl)
    _DBM_INSTALLED = True


def worker_initializer(directory, parent_pid):
    configure(directory, parent_pid)
    install_dbm()


def profile_task(task, finder, count_witnesses=len):
    global _ACTIVE
    row, source = task
    clock = Clock("initialization")
    _ACTIVE = clock
    try:
        ct, rs = finder(task, telemetry=clock)
        fields = dict(status="ok", witnesses=count_witnesses(rs), counters=dict(ct))
        return ct, rs
    except BaseException as exc:
        fields = dict(status="error", error=type(exc).__name__)
        raise
    finally:
        _ACTIVE = None
        event("worker_task", source=source, seed=[int(x) for x in row[:3]],
              **fields, **clock.finish())


def install_ipc():
    """Measure actual multiprocessing pickle and pipe calls, without changing bytes.

    CPython multiprocessing internals are used only when telemetry is enabled.
    Pipe receive includes blocking for sender; send includes back-pressure.
    No inference of a standalone transport-only latency is made.
    """
    global _IPC_INSTALLED
    if _IPC_INSTALLED:
        return
    from multiprocessing.reduction import ForkingPickler
    from multiprocessing.connection import Connection

    old_dumps = ForkingPickler.dumps
    old_loads = ForkingPickler.loads
    _IPC_ORIGINALS.extend([(ForkingPickler,"dumps",ForkingPickler.__dict__["dumps"]),
                           (ForkingPickler,"loads",ForkingPickler.__dict__["loads"])])

    @classmethod
    def dumps(cls, obj, protocol=None):
        start = perf_counter_ns()
        result = old_dumps(obj, protocol)
        end = perf_counter_ns()
        event("ipc", operation="pickle_dumps", type=type(obj).__name__,
              bytes=len(result), start_ns=start, end_ns=end, thread=threading.current_thread().name)
        return result

    def loads(buf, *args, **kwargs):
        start = perf_counter_ns()
        result = old_loads(buf, *args, **kwargs)
        end = perf_counter_ns()
        event("ipc", operation="pickle_loads", type=type(result).__name__,
              bytes=len(buf), start_ns=start, end_ns=end, thread=threading.current_thread().name)
        return result

    ForkingPickler.dumps = dumps
    ForkingPickler.loads = staticmethod(loads)

    def pipe_wrap(operation, original):
        @wraps(original)
        def timed(self, *args, **kwargs):
            start = perf_counter_ns()
            result = original(self, *args, **kwargs)
            end = perf_counter_ns()
            size = len(args[0]) if operation == "pipe_send" else (
                result.getbuffer().nbytes if result is not None else 0)
            event("ipc", operation=operation, bytes=size, start_ns=start, end_ns=end,
                  thread=threading.current_thread().name)
            return result
        return timed
    # POSIX Connection implementation. Windows named-pipe endpoints may use
    # another class; pickle timings remain available there.
    for op, name in (("pipe_send", "_send_bytes"), ("pipe_receive", "_recv_bytes")):
        if hasattr(Connection, name):
            original=getattr(Connection,name)
            _IPC_ORIGINALS.append((Connection,name,original))
            setattr(Connection,name,pipe_wrap(op,original))
    _IPC_INSTALLED = True


def shutdown():
    """Restore the parent's standard multiprocessing functions after its pool closes."""
    global _DIRECTORY, _PARENT_PID, _IPC_INSTALLED
    for owner, name, original in reversed(_IPC_ORIGINALS):
        setattr(owner, name, original)
    _IPC_ORIGINALS.clear()
    _IPC_INSTALLED = False
    _DIRECTORY = _PARENT_PID = None
