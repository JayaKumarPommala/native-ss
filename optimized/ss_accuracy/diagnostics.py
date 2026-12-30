"""Opt-in structured diagnostics for the SS source API and V9 chapter execution."""
from contextlib import contextmanager
from contextvars import ContextVar
import json
import logging
from pathlib import Path
from threading import Lock
from time import perf_counter_ns
from uuid import uuid4

LOG = logging.getLogger('native_ss.accuracy')
LOG.addHandler(logging.NullHandler())
_request = ContextVar('ss_request', default=None)
_log_session = ContextVar('ss_log_session', default=None)
_session_lock = Lock()


class JsonLines(logging.Formatter):
    def format(self, record):
        return json.dumps(dict(level=record.levelname, event=record.getMessage(),
                               **record.ss_fields), ensure_ascii=False, allow_nan=False)


@contextmanager
def json_log(path, *, detail=False):
    """For a single diagnostic run. Detailed numerical traces are opt-in.

    Never truncate an existing log. Detailed records may contain event times
    and intermediate positions and should be treated as sensitive inputs.
    """
    if not _session_lock.acquire(blocking=False):
        raise RuntimeError('another structured diagnostic session is active')
    try:
        handler = logging.FileHandler(path, mode='x', encoding='utf-8')
        handler.setFormatter(JsonLines())
        session = object()
        handler.addFilter(lambda record: _log_session.get() is session)
        token = _log_session.set(session)
        level, propagate = LOG.level, LOG.propagate
        LOG.propagate = False
        LOG.setLevel(logging.DEBUG if detail else logging.INFO)
        LOG.addHandler(handler)
        try:
            yield
        finally:
            LOG.removeHandler(handler)
            LOG.setLevel(level)
            LOG.propagate = propagate
            _log_session.reset(token)
            handler.close()
    finally:
        _session_lock.release()


def event(name, level=logging.INFO, **fields):
    if LOG.isEnabledFor(level):
        LOG.log(level, name, extra={'ss_fields':dict(request_id=_request.get(), **fields)})


@contextmanager
def trace(name, **fields):
    """Keep the original exception and avoid recording input payloads or messages."""
    token = _request.set(uuid4().hex) if _request.get() is None else None
    start = perf_counter_ns()
    try:
        yield fields
    except Exception as exc:
        tb = exc.__traceback__
        while tb.tb_next:
            tb = tb.tb_next
        frame = tb.tb_frame.f_code
        event(name+'.error', logging.ERROR, **fields, error=type(exc).__name__,
              location=f'{Path(frame.co_filename).name}:{tb.tb_lineno}:{frame.co_name}',
              elapsed_ns=perf_counter_ns()-start)
        raise
    else:
        event(name+'.done', **fields, elapsed_ns=perf_counter_ns()-start)
    finally:
        if token is not None:
            _request.reset(token)


def limit_paths(value, limits, path='$'):
    """Report explicit source markers, keeping eclipse classifications separate."""
    if isinstance(value,dict):
        for key,child in value.items():
            yield from limit_paths(child,limits,f'{path}.{key}')
    elif isinstance(value,(tuple,list)):
        for i,child in enumerate(value):
            yield from limit_paths(child,limits,f'{path}[{i}]')
    elif isinstance(value,str):
        if value=='PARTIAL' and path.endswith('.classification'):
            yield dict(path=path,marker=value,kind='classification')
        elif value=='PARTIAL_CANDIDATE' and path.endswith('.candidate'):
            yield dict(path=path,marker=value,kind='candidate')
        elif value in limits or value.startswith(('PARTIAL','UNRESOLVED','NOT_CERTIFIED')):
            yield dict(path=path,marker=value[:80],kind='source_limit')
