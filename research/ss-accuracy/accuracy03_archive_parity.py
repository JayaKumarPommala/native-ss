"""Isolated R94 SS-only parity against recovered archive (not modern runtime).
If numba unavailable, a no-JIT decorator permits archive imports. The test
executes only reference SS paths, never a physical integrator/compiled backend.
"""
from pathlib import Path
import hashlib,json,math,sys,types,random
from fractions import Fraction as Q
ROOT=Path(__file__).resolve().parents[2]
arc=Path(sys.argv[1]).resolve()/'extracted/UNVE_CORE_R94'
sys.path[:0]=[str(ROOT/'optimized'),str(arc)]
try:import numba
except ImportError:
    numba=types.ModuleType('numba')
    def njit(*args,**kwargs):
        return args[0] if args and callable(args[0]) else lambda fn:fn
    numba.njit=njit;sys.modules['numba']=numba
from ss_accuracy import r94_workflows as r
from ss_accuracy.api import _plain
import integrated as archived
import ss_source_parallax_rules as original_v
import ss_source_eclipse_rules as original_iv
import ss_eclipse_pipeline_r93 as original_pipeline
from services import Observer
from ss_recovered import ss_source_parallax_rules as new_v, ss_eclipse_pipeline_r93 as new_pipeline,ss_source_eclipse_rules as new_iv
a=archived.UNVE('SS_RECEIVED_CONTINUOUS')
old=a.native_core();new=r.Core()
assert a.native_path=='exact',a.native_path
rng=random.Random(711)
dates=[archived.SS_E,archived.SS_E-1,archived.REF2026,archived.SS_E+Q(1,10800)]+[archived.SS_E+Q(rng.randrange(-14000000,14000000),7) for _ in range(512)]
maximum={'phase_deg':0.,'corrected_deg':0.,'speed_deg_day':0.,'ayana_deg':0.}
count=0
for t in dates:
    z=old.reduced(t);w=new.reduced(t)
    for k in w:
        maximum['phase_deg']=max(maximum['phase_deg'],abs(z[k]-w[k]));count+=1
    for k in ('Sun','Moon','Rahu'):
        a0=old.corrected(t,k);a1=new.corrected(t,k)
        for f in a0:
            maximum['corrected_deg']=max(maximum['corrected_deg'],abs(a0[f]-a1[f]));count+=1
        maximum['speed_deg_day']=max(maximum['speed_deg_day'],abs(old.speed(t,k)-new.speed(t,k)));count+=1
    maximum['ayana_deg']=max(maximum['ayana_deg'],abs(old.ayana(t)-new.ayana(t)));count+=1
assert max(maximum.values())<=1e-10,maximum
obs=Observer(0,0,model='SS_NOMINAL');obs2=r.Observer(0,0,'SS_NOMINAL')
cases=[]
# Use the same new moon root for original vs integrated algorithms.
w=('2460762.5','2460766.5')
t=r.syzygies(*w,r.AXIS,'NEW_MOON')['events'][0]['jd']
for k in ('SS-P08','SS-P12','SS-P13'):
    x=original_v.SOURCE_RULES[k](old,t,obs,variant='NONAGESIMAL_GEOMETRIC')
    y=new_v.SOURCE_RULES[k](new,t,obs2,variant='NONAGESIMAL_GEOMETRIC')
    assert _plain(x)==_plain(y),k
    cases.append({'rule':k,'status':y['status'],'exact_output_match':True})
# Explicit latitude callback with unchanged original source arithmetic.
spec={'model':'LINEAR_DAILY_MOTION','moon_deg':0,'node_deg':0,'moon_daily_deg':13,'node_daily_deg':-.05}
cb=r.latitude_callback(spec)
for k,extra in [('SS-E11',{}),('SS-E14',{'source_obscuration_arcmin':15})]:
    args=dict(eclipsed_arcmin=30,occulter_arcmin=80,relative_arcmin_per_day=720,latitude_at_offset_ghatika=cb,**extra)
    x=original_iv.SOURCE_RULES[k](**args);y=new_iv.SOURCE_RULES[k](**args)
    assert _plain(x)==_plain(y),k
    cases.append({'rule':k,'status':y['status'],'exact_output_match':True})
# Original R93 projection pipeline on the same root provider compared exactly;
# separately compare archived event stream roots, which use absolute-JD float.
pipelines=[]
for kind,w in [('solar',('2460762.5','2460766.5')),('lunar',('2460731.5','2460771.5'))]:
    s=r.Session(*w)
    result=new_pipeline.source_eclipse_pipeline(s,obs2,kind=kind,variant='NONAGESIMAL_GEOMETRIC')
    # Original pipeline receives original core with exact same root input.
    class ArchiveSession:
        lo,hi,start,end=s.lo,s.hi,s.start,s.end
        e=types.SimpleNamespace(profile='SS_RECEIVED_CONTINUOUS',native_core=lambda:old)
        def events(self,name):return s.events(name)
    original=original_pipeline.source_eclipse_pipeline(ArchiveSession(),obs,kind=kind,variant='NONAGESIMAL_GEOMETRIC')
    assert _plain(original)==_plain(result),kind
    evkind='NEW_MOON' if kind=='solar' else 'FULL_MOON'
    a0=a.events(Q(w[0]),Q(w[1]),evkind)['events'];a1=s.events(evkind)['events']
    assert len(a0)==len(a1)
    residual=max(abs(float(x['jd']-y['jd']))*86400 for x,y in zip(a0,a1))
    assert residual<.01
    pipelines.append({'kind':kind,'status':result['status'],'events':len(result['events']),'exact_output_match_same_roots':True,'independent_archived_root_difference_seconds':residual})
# Byte-level source module checks; only package imports or extracted function.
files=[]
for name in ('source_lunar_events.py','ss_eclipse_pipeline_r93.py','ss_source_parallax_rules.py'):
    raw=(arc/name).read_bytes();v=raw
    for m in ('classical_parallax','ss_source_eclipse_rules','ss_source_parallax_rules','ss_source_projection_rules','source_lunar_events'):
        v=v.replace(('import '+m+' as ').encode(),('from . import '+m+' as ').encode()).replace(('from '+m+' import ').encode(),('from .'+m+' import ').encode())
    v=v.replace(b'from ss_geometry import disks',b'from .ss_geometry_disks import disks')
    actual=(ROOT/'optimized/ss_recovered'/name).read_bytes()
    assert v==actual,name
    files.append({'file':name,'archive_sha256':hashlib.sha256(raw).hexdigest(),'adapted_sha256':hashlib.sha256(actual).hexdigest(),'adaptation':'relative imports only'})
raw=(arc/'ss_geometry.py').read_text()
extracted=raw[raw.index('SUN_D='):raw.index('\ndef geometry')]
assert extracted in (ROOT/'optimized/ss_recovered/ss_geometry_disks.py').read_text()
out={'native_profile':'SS_RECEIVED_CONTINUOUS','nominal_dates':len(dates),'scalar_comparisons':count,'maximum_absolute_differences':maximum,
     'atomic_rule_cases':cases,'pipeline_cases':pipelines,'archive_modules':files,
     'qualification':'Original reference SS-only path parity; callback data and sampled roots not observed eclipse validation. Optional no-JIT import shim when numba absent.'}
(ROOT/'research/ss-accuracy/ARCHIVE_PARITY_03.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(out,indent=2))
