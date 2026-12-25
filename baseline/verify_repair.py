import datetime as dt
import json
import hashlib
from fractions import Fraction
from pathlib import Path
import numpy as np
import native_model as n
import baseline_native_model as old
import blind_reverse as b
from solver_v4 import run_request

T= json.loads(Path('solver_v4_results.json').read_text())['1906_blind'][0]['best_exact_moon_diagnostic']['native_day']
m=n.Native('table',-1);legacy=old.Native('table',-1)
assert n.D==1582237828-4320000
assert n.REV==old.REV and n.AC==old.AC and n.MP==old.MP and n.SP==old.SP
assert n.KALI_START_YEARS==1955880000
assert n.MEAN0['MoonA']==90 and n.MEAN0['Rahu']==180
rng=np.random.default_rng(20261225)
days=rng.uniform(-1e7,1e7,1000)
maxphase=0.
for day in days:
    for k,rev in n.REV.items():
        exact=float((360*rev*(Fraction(n.KALI_START_YEARS,n.YUGA_YEARS)+Fraction.from_float(float(day))/n.D))%360)
        error=abs(float(n.wrap(m.mean(day,k)-exact)));maxphase=max(maxphase,error)
        assert error<1e-10
    for k,rev in n.AC.items():
        exact=float((360*rev*(Fraction(n.KALI_START_YEARS,1000*n.YUGA_YEARS)+Fraction.from_float(float(day))/(1000*n.D)))%360)
        assert abs(float(n.wrap(m.ap(day,k)-exact)))<1e-10
    for k,rev in n.NODE_KALPA.items():
        exact=float((-360*rev*(Fraction(n.KALI_START_YEARS,1000*n.YUGA_YEARS)+Fraction.from_float(float(day))/(1000*n.D)))%360)
        assert abs(float(n.wrap(m.mean_node(day,k)-exact)))<1e-10
# Compare same time over signed days against the frozen prior kernel.
days=np.linspace(-50000,1900000,10001)
keys=['Sun','Moon','Mercury','Venus','Mars','Jupiter','Saturn','Rahu','Ketu']
delta={k:float(np.max(abs(n.wrap(m.graha(days,k)-legacy.graha(days,k))))) for k in keys}
assert max(delta.values())<1e-7
bhukti={}
for k in b.NAMES:
    d=float(n.wrap(m.graha(T+.0005,k)-m.graha(T-.0005,k))/.001)
    rate=float(m.native_bhukti(T,k))
    correction=float(m.bhujantara(T,k))
    assert np.sign(d)==np.sign(rate)
    bhukti[k]={'native_rule_deg_day':rate,'continuous_nirayana_derivative_deg_day':d,'bhujantara_deg_apparent_time_only':correction}
hist=[]
cases=[('1759 supplied chart',dt.datetime(1759,10,24,3,46,7),['Sun','Moon','Saturn'],[210.4333,252.5333,340.3833]),
       ('1906 closest candidate, timestamp not confirmed',b.native_to_datetime(T),b.NAMES,list(b.TARGET))]
for label,d,names,targets in cases:
    t=b.datetime_to_native(d);target=np.array(targets)
    def get(model):
        p=np.array([float(n.mod(model.graha(t,k)+model.ayana(t))) for k in names])
        r=n.wrap(p-target);return {'rms_deg':float(np.sqrt(np.mean(r*r))),'residual':dict(zip(names,map(float,r)))}
    hist.append({'label':label,'reference_time':d.isoformat(),'before':get(legacy),'after':get(m)})
# Fixed timestamp and omitted-target input paths.
def request(start,end,constraints):
    return {'zodiac':'nirayana','search_window':{'start':start,'end':end},'constraints':constraints,'solver':{}}
assert run_request(request('1500-01-01','1800-01-01',[{'body':'Moon','lon':None}]))['status']=='UNDERDETERMINED'
assert run_request(request('1500-01-01','1800-01-01',[{'body':'Sun','lon':90}]))['status']=='INSUFFICIENT_TIME_ANCHOR'
assert run_request(request('1759-10-24T03:46:07+05:30','1759-10-24T03:46:07+05:30',[]))['status']=='FORWARD_ONLY'
out={'unchanged_constants':True,'phase_test_days':len(range(1000)),'mean_phase_checks':1000*len(n.REV),
     'additional_apsis_node_phase_checks':1000*(len(n.AC)+len(n.NODE_KALPA)),
     'max_rational_mean_phase_error_deg':maxphase,'old_new_grid_points':10001,'old_new_longitude_max_delta':delta,
     'motion_and_apparent_time_1906':bhukti,'fixed_reference_comparisons':hist,
     'input_negatives_and_forward_passed':3,
     'kernel_hash_before':hashlib.sha256(Path('baseline_native_model.py').read_bytes()).hexdigest(),
     'kernel_hash_after':hashlib.sha256(Path('native_model.py').read_bytes()).hexdigest()}
Path('verification.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
