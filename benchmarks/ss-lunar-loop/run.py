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


def stream(cmd,env,path):
    """Forward events immediately, including failures that prevent publication."""
    with path.open('wb') as out, path.with_suffix('.jsonl').open('w',encoding='utf8') as log:
        def emit(line):
            print(line,file=sys.stderr,flush=True)
            print(line,file=log)
        with subprocess.Popen([sys.executable,*cmd],cwd=HERE,env=env,stdout=out,
                              stderr=subprocess.PIPE,encoding='utf8',errors='replace') as proc:
            for line in proc.stderr:
                line = line.rstrip()
                try:
                    json.loads(line)
                except ValueError:
                    line = json.dumps(dict(event='CHILD_STDERR',stage=path.stem,detail=line))
                emit(line)
            code = proc.wait()
            if code:
                emit(json.dumps(dict(event='CHILD_FAILED',level='ERROR',stage=path.stem,code=code)))
                raise SystemExit(code)
    return json.loads(path.read_bytes())


def run():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--offline',action='store_true',help='native regression only')
    parser.add_argument('--trace',action='store_true',help='log SS inputs and intermediate values for each screen group')
    parser.add_argument('--save',action='store_true',help='replace the paired archives on success')
    args = parser.parse_args()
    if args.save and args.offline:
        parser.error('Saving requires the paired replay')
    dirs = [BENCH.parent/'optimized',BENCH/'ss-mandocca',BENCH/'ss-instant-speed',BENCH/'ss-lunar-velocity']
    env = dict(os.environ,PYTHONPATH=os.pathsep.join(map(str,dirs)),PYTHONDONTWRITEBYTECODE='1',
               SS_LUNAR_TRACE='1' if args.trace else '0',PYTHONIOENCODING='utf8')
    with tempfile.TemporaryDirectory(dir=HERE if args.save else None) as tmp:
        native_path = Path(tmp)/'native.json'
        native = stream(['-S','check.py'],env,native_path)
        for year,row in native['solar_path'].items():
            changes = row['changed']
            print(f'{year}–{int(year)+19}  {row["comparisons"]} pairs at fixed anomaly  '
                  f'elongation changed {changes["elongation_deg"]}  '
                  f'lunar correction changed {changes["longitude_correction_deg"]}  '
                  f'II.46 time correction projection {row["clock_projection_deg"]:.8f}°')
        if not args.offline:
            external = stream(['compare_loop.py',str(native_path)],env,Path(tmp)/'comparison.json')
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
