"""Run the entire bounded diagnosis. Only publish a completed set of outputs."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
BENCH = HERE.parent


def run():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--offline',action='store_true',help='native regression only')
    parser.add_argument('--save',action='store_true',help='replace the paired archives on success')
    args = parser.parse_args()
    if args.save and args.offline:
        parser.error('Saving requires the paired replay')
    dirs = [BENCH.parent/'optimized',BENCH/'ss-mandocca',BENCH/'ss-instant-speed',BENCH/'ss-lunar-velocity']
    env = dict(os.environ,PYTHONPATH=os.pathsep.join(map(str,dirs)),PYTHONDONTWRITEBYTECODE='1')
    with tempfile.TemporaryDirectory(dir=HERE if args.save else None) as tmp:
        def execute(name,cmd):
            path = Path(tmp)/(name+'.json')
            with path.open('wb') as out:
                proc = subprocess.run([sys.executable,*cmd],cwd=HERE,env=env,stdout=out,stderr=subprocess.PIPE)
            sys.stderr.buffer.write(proc.stderr)
            proc.check_returncode()
            path.with_suffix('.jsonl').write_bytes(proc.stderr)
            return json.loads(path.read_bytes())
        native = execute('native',['-S','check.py'])
        if not args.offline:
            external = execute('comparison',['compare_loop.py',str(Path(tmp)/'native.json')])
            if external['base']!=native['base']:
                raise RuntimeError('Input revision changed during replay')
            for y,r in external['windows'].items():
                print(f'{y}–{int(y)+19}  SS {native["windows"][y]["longitude_deg"]:.6f}°  Swiss {r["longitude_deg"]:.6f}°')
        if args.save:
            for path in Path(tmp).iterdir():
                os.replace(path,HERE/path.name)
        print(f'{native["status"]}  {native["rejected"]}/{native["checked"]} without an angular response')


if __name__=='__main__':
    run()
