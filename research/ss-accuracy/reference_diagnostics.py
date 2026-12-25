"""Diagnostic comparisons, no fit or ephemeris substitution; archived references only."""
import csv,hashlib,importlib.util,json,sys
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'optimized'))
from native_model import Native,EPOCH,JYA
from blind_reverse import REF_LON
from ss_recovered import unve_native as u
from ss_recovered.api import _icre
from ss_recovered.icre_astro.surya_siddhanta import SuryaSiddhanta
BASE=Path(sys.argv[1])/'extracted'
V07=BASE/'UNVE_NATIVE_GRAHA_V07'
ICRE=BASE/'ICRE_SS_NATIVE_CHAPTER_CLOSURE_20261026/ICRE_SS_FROM_SCRATCH_V1_1'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def residual(x,y):return (np.asarray(x)-np.asarray(y)+180)%360-180
def stats(x):
    a=np.asarray(x)
    return {'count':a.size,'bias_deg':float(np.mean(a)),'mae_deg':float(np.mean(abs(a))),
            'rms_deg':float(np.sqrt(np.mean(a*a))),'p95_abs_deg':float(np.percentile(abs(a),95)),
            'max_abs_deg':float(np.max(abs(a)))}

# 56 traditional checkpoints, not independent physical observations.
source=ICRE/'reports/SOURCE_CHECKPOINTS_56.csv'
rows=list(csv.DictReader(source.open()))
ss=_icre();smooth=SuryaSiddhanta(ss.profile,use_text_sine=False)
check={}
for label,engine in [('ICRE_TABULAR',ss),('ICRE_SMOOTH',smooth)]:
    records=[]
    for row in rows:
        pos=engine.position(row['body'],float(row['ahargana']),with_velocity=False)
        records.append(float(residual(pos.true_longitude,float(row['corpus_true_longitude']))))
    check[label]=stats(records)
# 82,890 previously archived numerical modern reference vectors, no new JPL
# request or fit. Reuse exact archived IAU1976 / fixed-origin frame transform.
spec=importlib.util.spec_from_file_location('archive_geometry',V07/'geometry.py')
geometry=importlib.util.module_from_spec(spec);spec.loader.exec_module(geometry)
ref=np.load(V07/'inputs.npz',allow_pickle=False)['reference']
jd=2378496.5+np.arange(len(ref))
idx=np.unique(np.r_[np.arange(0,len(ref),100),len(ref)-1])
r94_t=jd;v4_epoch=EPOCH-.5-REF_LON/360;v4_t=jd-v4_epoch
icre_epoch=ss.profile['epoch']['kali_epoch_jd_tt_approx']
v4=Native('table',-1); names=list(u.P)
ref_bodies={'Sun':0,'Moon':2,'Mercury':3,'Venus':4,'Mars':5,'Jupiter':6,'Saturn':7}
result={};sample={}
for b,i in ref_bodies.items():
    geo=ref[:,i,:3]-ref[:,1,:3]
    truth=geometry.sidereal_iau1976(jd,geo)
    vv=v4.graha(v4_t,b)
    result.setdefault('V4_TABLE',{})[b]=stats(residual(vv,truth))
    sample.setdefault('V4_TABLE',{})[b]=stats(residual(vv[idx],truth[idx]))
    if b in names:
        v=u.position(r94_t,b,table=True)
        result.setdefault('UNVE_R94_TABLE',{})[b]=stats(residual(v,truth))
        sample.setdefault('UNVE_R94_TABLE',{})[b]=stats(residual(v[idx],truth[idx]))
    ic=np.array([ss.position(b.upper(),float(x-icre_epoch),with_velocity=False).true_longitude for x in jd[idx]])
    sample.setdefault('ICRE_TABLE_OWN_JD_ORIGIN',{})[b]=stats(residual(ic,truth[idx]))
payload={'source_checkpoints':{'sha256':sha(source),'count':len(rows),'qualification':'archived traditional-model checkpoints; not independent observations','profiles':check},
         'modern_reference':{'input_archive':'UNVE_NATIVE_GRAHA_V07/inputs.npz','input_sha256':sha(V07/'inputs.npz'),
     'geometry_source_sha256':sha(V07/'geometry.py'),'qualification':'archived modern reference vectors, nominal JD TT as model day; mean ecliptic of date IAU1976 and fixed J2000 Lahiri zero as original V07 audit. No new ephemeris, no fit, no claim of observed apparent longitude or historical UT/TT alignment.',
     'first_nominal_jd':float(jd[0]),'last_nominal_jd':float(jd[-1]),'full_dates':len(jd),'common_subset_dates':len(idx),
     'declared_jd_origins':{'V4':v4_epoch,'UNVE_R94':u.E,'ICRE_approx_TT':icre_epoch},
     'full_daily_profiles':result,'common_deterministic_subset':sample}}
(ROOT/'research/ss-accuracy/REFERENCE_DIAGNOSTICS.json').write_text(json.dumps(payload,indent=2)+'\n')
print(json.dumps({'traditional_checkpoints':check,'daily_reference_profiles':{p:{b:round(s['rms_deg'],6) for b,s in vals.items()} for p,vals in result.items()},
 'common_subset_profiles':{p:{b:round(s['rms_deg'],6) for b,s in vals.items()} for p,vals in sample.items()},'full_dates':len(jd),'subset_dates':len(idx)},indent=2))
