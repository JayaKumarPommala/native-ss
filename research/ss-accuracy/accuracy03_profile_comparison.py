"""Isolate numerical convention differences at identical elapsed Kali days.
Not a physical comparator or fitted phase adjustment.
"""
from pathlib import Path
import sys,json,math,random
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'optimized'))
from ss_accuracy import planet_rules as p
from ss_recovered.api import _icre
from ss_recovered import unve_native as u
from native_model import Native
rng=random.Random(123903)
days=[rng.randrange(-2000000,2000000) for _ in range(512)]
ss=_icre();v4=Native()
samples={}
def wrap(x):return (x+180)%360-180
for b in p.BODIES:
    c={'v4_same_table':[],'icre_same_table_different_inverse':[], 'r94_same_mean_inputs':[]}
    for t in days:
        z=p.planet_trace(t,'KALI_CIVIL_AHARGANA',b,'V4_DECLARED',motion_radius='TRIJYA')
        c['v4_same_table'].append(wrap(float(z['true_longitude_deg'])-v4.graha(t,b.title())))
        z=p.planet_trace(t,'KALI_CIVIL_AHARGANA',b,'ICRE_DECLARED',motion_radius='TRIJYA')
        c['icre_same_table_different_inverse'].append(wrap(float(z['true_longitude_deg'])-ss.position(b,t,with_velocity=False).true_longitude))
        if b in p.PLANETS:
            s=z['mean_state'];args=[float(s[k]) for k in ('mean_longitude_deg','sighrocca_deg','apsis_deg')]
            lon,_=u.stages(*args,u.P[b.title()],True)
            c['r94_same_mean_inputs'].append(wrap(float(z['true_longitude_deg'])-float(lon)))
    samples[b]={k:{'n':len(v),'rms_arcsec':3600*math.sqrt(sum(float(x)**2 for x in v)/len(v)),
                   'max_abs_arcsec':3600*max(abs(float(x)) for x in v)} for k,v in c.items() if v}
    assert samples[b]['v4_same_table']['max_abs_arcsec']<.000036
    if b in p.PLANETS: assert samples[b]['r94_same_mean_inputs']['max_abs_arcsec']<.0000036
out={'deterministic_sample_days':len(days),'ranges_kali_elapsed_days':[min(days),max(days)],'bodies':samples,
     'qualification':'Same elapsed mean phases; V4 uses table inverse, ICRE table forward but analytic inverse, R94 standalone planetary stages use table forward/inverse. R94 integrated luminaries have separately preserved continuous manda. Differences are not observational residuals.'}
(ROOT/'research/ss-accuracy/PROFILE_COMPARISON_03.json').write_text(json.dumps(out,indent=2)+'\n')
for b,s in samples.items():print(b, s)
