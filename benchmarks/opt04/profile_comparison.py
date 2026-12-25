"""Same elapsed native-day diagnostic, not a calendar/observational comparison."""
import json
from pathlib import Path
import sys
import numpy as np
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'optimized'))
from native_model import Native, JYA
from ss_recovered import unve_native as u
from ss_recovered.api import _icre
ss=_icre()
m=Native('table',-1)
days=np.linspace(-100000,2100000,1024)
names=list(u.P)
v4=m.positions(days,names)
r94=np.column_stack([u.position(days+u.E,n,True)%360 for n in names])
icre=np.array([[ss.position(n.upper(),float(t),with_velocity=False).true_longitude for n in names] for t in days])
rows={}
for label,a,b in [('V4_vs_R94',v4,r94),('V4_vs_ICRE',v4,icre),('R94_vs_ICRE',r94,icre)]:
    delta=(a-b+180)%360-180
    rows[label]={n:{'rms_deg':float(np.sqrt(np.mean(delta[:,i]**2))), 'max_abs_deg':float(np.max(np.abs(delta[:,i])))}
                 for i,n in enumerate(names)}
result={'qualification':'1024 equal elapsed native-day arguments at each profile’s own declared origin; not asserted equal historical instants, no calibration or accuracy ranking',
        'dates':len(days),'first_elapsed_day':float(days[0]),'last_elapsed_day':float(days[-1]),
        'sine_table':{'V4':JYA.tolist(),'R94':u.J.tolist(),'ICRE':ss.sines},
        'R94_jd_epoch':u.E,'circular_longitude_differences':rows}
(ROOT/'benchmarks/opt04/profile_comparison.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(rows,indent=2))
