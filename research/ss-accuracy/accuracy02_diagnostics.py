"""Controlled single-factor sensitivity; no fit, no default changes."""
import importlib.util,json,hashlib,sys
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'optimized'))
from native_model import Native,ANG,JYA,EPOCH,wrap
from blind_reverse import REF_LON
from ss_accuracy.source_rules import sine_recursion_commentary
from ss_recovered.api import _icre
archive=Path(sys.argv[1])/'extracted/UNVE_NATIVE_GRAHA_V07'
ref_file=archive/'inputs.npz'
ref=np.load(ref_file,allow_pickle=False)['reference'];jd=2378496.5+np.arange(len(ref))
spec=importlib.util.spec_from_file_location('archive_geometry',archive/'geometry.py');geometry=importlib.util.module_from_spec(spec);spec.loader.exec_module(geometry)
comment=np.array(sine_recursion_commentary()['computed_table'],dtype=float)
class AlternateSine(Native):
    def sine(self,x):
        x=wrap(x);return np.sign(x)*np.interp(np.minimum(abs(x),180-abs(x)),ANG,comment)/3438
    def inv(self,x):
        x=np.asarray(x)
        if np.any(abs(x[np.isfinite(x)])>1+1e-11):raise ArithmeticError('invalid inverse sine input')
        x=np.clip(x,-1,1);return np.sign(x)*np.interp(abs(x)*3438,comment,ANG)

def stats(x):return dict(rms_deg=float(np.sqrt(np.mean(x*x))),mae_deg=float(np.mean(abs(x))),max_abs_deg=float(np.max(abs(x))))
base,alt=Native('table',-1),AlternateSine('table',-1)
e=EPOCH-.5-REF_LON/360;ie=_icre().profile['epoch']['kali_epoch_jd_tt_approx'];t=jd-e
out={}
for body,i in {'Sun':0,'Moon':2,'Mercury':3,'Venus':4,'Mars':5,'Jupiter':6,'Saturn':7}.items():
    observed=geometry.sidereal_iau1976(jd,ref[:,i,:3]-ref[:,1,:3]);a=base.graha(t,body);b=alt.graha(t,body);c=base.graha(jd-ie,body)
    out[body]={'table_change_only':stats(wrap(b-a)),'epoch_shift_only':stats(wrap(c-a)),
      'archived_reference_residual_existing':stats(wrap(a-observed)),
      'archived_reference_residual_table_change_only':stats(wrap(b-observed)),
      'archived_reference_residual_epoch_shift_only':stats(wrap(c-observed))}
assert np.array_equal(JYA,np.array([0,225,449,671,890,1105,1315,1520,1719,1910,2093,2267,2431,2585,2728,2859,2978,3084,3179,3256,3321,3372,3401,3431,3438]))
payload={'dates':len(jd),'archive_sha256':hashlib.sha256(ref_file.read_bytes()).hexdigest(),
 'declared_origins_jd':{'V4':e,'ICRE_approx_TT':ie},'epoch_shift_days':ie-e,'bodies':out,
 'qualification':'Controlled V4 longitude calculation only. Alter sine/inverse interpolation in isolated subclass or change date origin separately. Same V07 archived fixed-origin IAU1976 comparator; not new observations or full native profiles, no physical validation or fit, no default promotion.'}
(ROOT/'research/ss-accuracy/ACCURACY02_SENSITIVITY.json').write_text(json.dumps(payload,indent=2)+'\n')
print(json.dumps({b:{'table_rms_deg':v['table_change_only']['rms_deg'],'epoch_rms_deg':v['epoch_shift_only']['rms_deg'],'existing_reference_rms_deg':v['archived_reference_residual_existing']['rms_deg']} for b,v in out.items()},indent=2))
