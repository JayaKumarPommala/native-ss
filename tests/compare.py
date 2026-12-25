"""Hard promotion gate: exact tested outputs, never timing alone."""
import json, hashlib
from pathlib import Path
p=Path(__file__).resolve().parents[1];b=p/'benchmarks'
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
for name in ('vj.py','phase_model.py','variable_phase.py','dbm.cpp','dbm.py','chronology.py','audit_scan.py','solver_guards.py','blind_reverse.py','audit_fit.py'):
    assert (p/'baseline'/name).read_bytes()==(p/'optimized'/name).read_bytes(),name
assert hashlib.sha256((p/'baseline/native_model.py').read_bytes()).hexdigest()=='15d6b80027a5f5c0de2b6ba830eb7350899dea329e2fbf1c4955508eccfbb637'
print('PASS: exact output parity; baseline source hash; unchanged Lagadha and solver constraint files.')
print(f"{a['checks']:,} numeric values, {len(a['inverse'])} inverse cases, {r['independent_draws']:,} generated seeds, {r['geometric_candidates']} identical geometric candidates, {sum(z['witness_count'] for z in r['full_tasks']):,} identical downstream witnesses.")
