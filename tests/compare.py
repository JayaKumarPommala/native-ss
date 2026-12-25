"""Hard promotion gate: exact tested outputs, never timing alone."""
import argparse, ast, json, hashlib, subprocess
from pathlib import Path
p=Path(__file__).resolve().parents[1]
parser=argparse.ArgumentParser();parser.add_argument('--benchmark-dir',type=Path,default=p/'benchmarks'/'opt02');args=parser.parse_args();b=args.benchmark_dir
def read(n):return json.loads((b/n).read_text())
a=read('reference.json');z=read('optimized.json')
assert a['counts']==z['counts'] and a['hashes']==z['hashes']
assert a['inverse']==z['inverse']
r=read('trajectory_baseline.json');s=read('trajectory_optimized.json')
for k in ('independent_draws','weekday_seeds','angular_envelope','geometric_candidates','candidate_hash','known_hash'):
    assert r[k]==s[k],k
assert len(r['full_tasks'])==len(s['full_tasks'])
for x,y in zip(r['full_tasks'],s['full_tasks']):
    for k in ('seed','counters','witness_count','sha256'):assert x[k]==y[k],k
for name in ('vj.py','phase_model.py','variable_phase.py','dbm.cpp','dbm.py','audit_scan.py','solver_guards.py','blind_reverse.py','audit_fit.py'):
    assert (p/'baseline'/name).read_bytes()==(p/'optimized'/name).read_bytes(),name
assert hashlib.sha256((p/'baseline/native_model.py').read_bytes()).hexdigest()=='15d6b80027a5f5c0de2b6ba830eb7350899dea329e2fbf1c4955508eccfbb637'
# The optimized chronology change is confined to a_cells; the root solver,
# nominal-year, DBM, and all other interval constraints must remain untouched.
def chronology_without_a_cells(path):
    tree=ast.parse(path.read_text())
    tree.body=[n for n in tree.body if not (isinstance(n,ast.FunctionDef) and n.name=='a_cells')]
    return ast.dump(tree,include_attributes=False)
assert chronology_without_a_cells(p/'baseline/chronology.py')==chronology_without_a_cells(p/'optimized/chronology.py')
# Every tracked byte of the baseline and seed data must remain frozen.
prior='70be435a8c6a3d2dae7c80c7237fefe6e49dd400'
subprocess.run(['git','-C',str(p),'diff','--exit-code',prior,'--','baseline','data'],check=True)
assert not subprocess.check_output(['git','-C',str(p),'status','--porcelain','--untracked-files=all','--','baseline','data'])
x=read('batched_baseline.json');y=read('batched_optimized.json')
for k in ('state_values','daylight_days','cell_cases','hashes'):assert x[k]==y[k],k
print(f"PASS: {x['state_values']:,} additional batched chart values, {x['daylight_days']} daylight days, {x['cell_cases']} exact cell probes.")
print('PASS: exact output parity; baseline source hash; unchanged Lagadha and solver constraint files.')
print(f"{a['checks']:,} numeric values, {len(a['inverse'])} inverse cases, {r['independent_draws']:,} generated seeds, {r['geometric_candidates']} identical geometric candidates, {sum(z['witness_count'] for z in r['full_tasks']):,} identical downstream witnesses.")
