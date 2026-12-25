"""Exact source equality on all newly exposed recovered operations."""
from pathlib import Path
import hashlib,importlib,json,sys
ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT/'optimized'),str(ROOT/'tests')]
from test_ss_accuracy import ICRE_FIXTURES,r94_fixtures,invoke
from ss_accuracy.api import ICRE,UNVE,ICRE_METHODS,ICRE_FUNCTIONS,_plain
base=Path(sys.argv[1])/'extracted'
i=base/'ICRE_SS_NATIVE_CHAPTER_CLOSURE_20261026/ICRE_SS_FROM_SCRATCH_V1_1'
u=base/'UNVE_CORE_R94'
sys.path[:0]=[str(i.resolve()),str(u.resolve())]
from icre_astro.surya_siddhanta import SuryaSiddhanta
from icre_jyotisha import load_profile
from icre_astro.ss_partial_completion import SSPartialCompletions
ss=SuryaSiddhanta(load_profile(),use_text_sine=True)
old=SSPartialCompletions(ss)
results=[]
for op,args in ICRE_FIXTURES.items():
    if op in ICRE_METHODS:expected=getattr(old,op)(**args)
    else:
        module,inject=ICRE_FUNCTIONS[op]
        fn=getattr(importlib.import_module('icre_astro.'+module),op)
        expected=fn(*([ss] if inject else []),**args)
    actual=invoke(ICRE,op,args)
    assert _plain(expected)==actual,op
    results.append({'profile':ICRE,'operation':op,'result_sha256':hashlib.sha256(json.dumps(actual,sort_keys=True,allow_nan=False).encode()).hexdigest()})
rules={}
for m in ('ss_source_eclipse_rules','ss_source_parallax_rules','ss_source_projection_rules'):
    rules.update(importlib.import_module(m).SOURCE_RULES)
for op,args in r94_fixtures().items():
    expected=rules[op](**args); actual=invoke(UNVE,op,args)
    assert _plain(expected)==actual,op
    results.append({'profile':UNVE,'operation':op,'result_sha256':hashlib.sha256(json.dumps(actual,sort_keys=True,allow_nan=False).encode()).hexdigest()})
args=dict(sun_deg=30,latitude_deg=20,lst_deg=35,mean_relative_rate_deg_day=12)
original=importlib.import_module('classical_parallax')
actual=invoke(UNVE,'scalar_parallax',args)
assert _plain(original.scalar_parallax(**args))==actual
results.append({'profile':UNVE,'operation':'scalar_parallax','result_sha256':hashlib.sha256(json.dumps(actual,sort_keys=True,allow_nan=False).encode()).hexdigest()})
# Explicit source provenance and the one namespace-only packaging adaptation.
files=[]
for path,source in [
    ('optimized/ss_recovered/icre_astro/ss_partial_completion.py',i/'icre_astro/ss_partial_completion.py'),
    ('optimized/ss_recovered/classical_parallax.py',u/'classical_parallax.py'),
    ('optimized/ss_recovered/ss_source_parallax_rules.py',u/'ss_source_parallax_rules.py')]:
    a=(ROOT/path).read_bytes();b=source.read_bytes()
    adapted= b.replace(b'import classical_parallax as cp',b'from . import classical_parallax as cp').replace(b'from ss_geometry import disks',b'from .ss_geometry_disks import disks')
    assert a==b or a==adapted
    files.append({'repository_path':path,'archive':str(source.relative_to(base)),'source_sha256':hashlib.sha256(b).hexdigest(),
                  'repository_sha256':hashlib.sha256(a).hexdigest(),'adaptation':'none' if a==b else 'relative package import only'})
out={'archive_parity_cases':len(results),'results':results,'promoted_sources':files,
     'qualification':'Exact equality to recovered original operations, not independent astronomical accuracy validation.'}
(ROOT/'research/ss-accuracy'/ (sys.argv[2] if len(sys.argv)>2 else 'ARCHIVE_PARITY_RECHECK_03.json')).write_text(json.dumps(out,indent=2)+'\n')
print('Exact archived source comparisons:',len(results),'files:',len(files))
