"""Structured diagnostics and immutable input checks for the mandocca audit."""
from contextlib import contextmanager
import hashlib
import json
import logging
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LOCK = '1f51078208abb70ed728cafacc1b569f9dbe29f05cb89e5de699bf46a3e1cc40'
LOG = logging.getLogger('ss.mandocca')


def event(name, level=logging.INFO, **fields):
    LOG.log(level, json.dumps(dict(event=name,level=logging.getLevelName(level),**fields),
                              sort_keys=True,ensure_ascii=False,allow_nan=False))


def require(ok, code, **fields):
    if not ok:
        event(code,logging.ERROR,**fields)
        raise ValueError(code)


def finite(value,field,**context):
    require(math.isfinite(value),'NONFINITE',field=field,**context)
    return value


@contextmanager
def stage(name,**context):
    event('START',stage=name,**context)
    try:
        yield
    except Exception as exc:
        event('FAILED',logging.ERROR,stage=name,exception=type(exc).__name__,detail=str(exc),**context)
        raise
    event('PASS',stage=name,**context)


def verify(root=ROOT,manifest=HERE/'freeze.json'):
    raw = manifest.read_bytes()
    require(hashlib.sha256(raw).hexdigest()==LOCK,'MANIFEST_CHANGED')
    data = json.loads(raw)
    for path,expected in data['sha256'].items():
        source = root/path
        require(source.is_file(),'FROZEN_FILE_MISSING',path=path)
        digest = hashlib.sha256(source.read_bytes()).hexdigest()
        require(digest==expected,'FROZEN_FILE_CHANGED',path=path,expected=expected,actual=digest)
    event('FREEZE_VERIFIED',commit=data['commit'],files=len(data['sha256']))
    return data['commit']


def main(fn):
    logging.basicConfig(level=logging.INFO,format='%(message)s')
    with stage('freeze'):
        revision = verify()
    with stage(fn.__name__):
        result = fn()
        require(verify()==revision,'FREEZE_MISMATCH')
        out = json.dumps(dict(base=revision,**result),indent=2,allow_nan=False)
    print(out)


if __name__=='__main__':
    logging.basicConfig(level=logging.INFO,format='%(message)s')
    with stage('freeze'):
        verify()
