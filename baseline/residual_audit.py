"""Residual audit. No external ephemeris and no model parameter changes."""
import datetime as dt, hashlib, json, logging, math
from pathlib import Path
from fractions import Fraction
from itertools import product
import numpy as np
from scipy.optimize import brentq, minimize_scalar
import blind_reverse as b
import audit_fit as a
from native_model import Native, D, REV, RATE, wrap, mod

LOG=logging.getLogger('residual_audit')
N=b.NAMES
TARGET=b.TARGET
source=json.loads(Path('results.json').read_text())
q=source['moon_exact_primary']
T=q['native_day']
M=Native('table',-1)

def rms(x):return float(np.sqrt(np.mean(np.asarray(x)**2)))
def mapping(v):return dict(zip(N,map(float,v)))
def record(t,m=M,kind='diagnostic'):
    p=b.record(m,t,kind);p['offset_minutes_from_moon_root']=(t-T)*1440
    return p

def stage_trace():
    tr=M.trace_grahas(T); ay=M.ayana(T);target=mod(TARGET-ay)
    actual=b.residual(M,T);total=np.dot(actual,actual);rows=[]
    smooth=Native('smooth',-1)
    for i,k in enumerate(N):
        p=tr[k];mean=p['mean'];manda=p.get('manda',p.get('full_manda'));shighra=p.get('full_shighra',0.)
        # Exact rational arithmetic for the binary floating-point day input; no fitted constants.
        exact_mean=float((Fraction.from_float(T)*360*REV[k]/D)%360)
        mres=float(wrap(mean-target[i]));ares=float(wrap(mean+manda-target[i]));fres=float(wrap(p['true']-target[i]))
        assert abs(float(wrap(mean+manda+shighra-p['true'])))<1e-9
        assert abs(fres-actual[i])<1e-9
        row=dict(body=k,target_tropical=float(TARGET[i]),converted_target_nirayana=float(target[i]),mean_deg=mean,
                 mean_residual_deg=mres,mandocca_deg=p['mandocca'],manda_correction_deg=manda,
                 after_manda_residual_deg=ares,shighra_correction_deg=shighra,final_native_deg=p['true'],
                 final_residual_deg=fres,final_sse_share_percent=100*fres*fres/total,
                 mean_float_minus_rational_deg=float(wrap(mean-exact_mean)),
                 table_minus_smooth_same_time_deg=float(wrap(p['true']-smooth.graha(T,k))),
                 local_motion_deg_day=float(wrap(b.positions(M,T+.0005,[k])-b.positions(M,T-.0005,[k]))[0]/.001))
        rows.append(row)
    LOG.info('Stages: %s',rows)
    return rows

def clock_tests():
    def angle(t,key):return a.chart(M,t)[key]
    time_roots={}
    for i,k in enumerate(N[:2]):
        t=brentq(lambda t:float(b.residual(M,t)[i]),T-4,T+4,xtol=1e-9)
        time_roots[k]=record(t,kind=k+'_exact')
    for key,target in [('ascendant_tropical',70.85),('MC_tropical',331.9)]:
        t=brentq(lambda t:float(wrap(angle(t,key)-target)),T-.15,T+.15,xtol=1e-9)
        time_roots[key]=record(t,kind=key+'_exact')
        time_roots[key]['Native_ASC']=angle(t,'ascendant_tropical')
        time_roots[key]['Native_MC']=angle(t,'MC_tropical')
    a1=record(T-1,kind='minus_1_day');a2=record(T+1,kind='plus_1_day')
    # Local minimization ONLY diagnostic, common offset allowed but not applied:
    def rwith(t):
        r=b.residual(M,t);off=-float(r.mean())
        return rms(wrap(r+off)),off
    g=np.linspace(T-2,T+2,193)
    results=[]
    for lo,hi in zip(g[:-1],g[1:]):
        s=minimize_scalar(lambda off:rwith(lo+off)[0],bounds=(0,hi-lo),method='bounded',options={'xatol':1e-9})
        results.append((float(s.fun),lo+s.x))
    rr,tt=min(results);_,offset=rwith(tt)
    local=dict(time=record(tt),best_common_shift_deg=offset,diagnostic_rms_deg=rr,
               residual_after_shift=mapping(wrap(b.residual(M,tt)+offset)),window_days=4)
    LOG.info('Clock roots and constant-offset diagnostics: %s %s',time_roots,local)
    return dict(roots=time_roots,one_day_sensitivity=[a1,a2],joint_local_time_offset_diagnostic=local)

def certified_joint(m,grid,tseed,accuracy=1e-5):
    # Geodesic absolute residuals are Lipschitz in time; use existing analytic
    # bounds, including ayana, instead of a sampled daily speed guard.
    v=a.vel
    assert np.all(v>0)
    x=b.residual(m,grid);absx=np.abs(x);best_t=float(tseed);best=rms(b.residual(m,best_t))
    i=int(np.argmin(np.mean(x*x,axis=1)))
    cand=rms(x[i]);best,best_t=(cand,float(grid[i])) if cand<best else (best,best_t)
    lo,hi=grid[:-1],grid[1:]
    p0,p1=absx[:-1],absx[1:]
    count=0;tested=len(grid);levels=0;stats=[]
    while len(lo):
        width=hi-lo
        # At any t, each abs residual >= average of the two endpoint lower bounds.
        # Also use individual endpoint lower bounds over full interval.
        lower=np.maximum(0,np.maximum((p0+p1-width[:,None]*v)/2,np.maximum(p0,p1)-width[:,None]*v))
        lb=np.sqrt(np.mean(lower**2,axis=1))
        keep=lb<best-accuracy-1e-9
        count+=int((~keep).sum());stats.append([levels,len(lo),int(keep.sum()),float(best),float(lb.min())])
        if not keep.any():break
        lo,hi,p0,p1=[f[keep] for f in (lo,hi,p0,p1)]
        mid=(lo+hi)/2
        if np.any((mid<=lo)|(mid>=hi)):
            raise RuntimeError('floating resolution before requested fit proof')
        pm=np.abs(b.residual(m,mid));rs=np.sqrt(np.mean(pm**2,axis=1))
        i=int(np.argmin(rs))
        if rs[i]<best:best,best_t=float(rs[i]),float(mid[i])
        lo,hi=np.concatenate([lo,mid]),np.concatenate([mid,hi])
        p0,p1=np.concatenate([p0,pm]),np.concatenate([pm,p1])
        tested+=len(mid);levels+=1
        if levels>40:raise RuntimeError('bound refinement exceeded depth')
    out=dict(numerics=m.numerics,sign=m.sign,best=record(best_t,m,'certified_joint_best'),
             global_lower_bound_deg=best-accuracy-1e-9,global_upper_bound_deg=best,certification_gap_deg=accuracy+1e-9,
             grid_points=len(grid),evaluations=tested,pruned_intervals=count,levels=levels,level_stats=stats)
    LOG.info('Certified joint: %s sign %d best=%.9f lower=%.9f evaluated=%d levels=%d',m.numerics,m.sign,best,best-accuracy-1e-9,tested,levels)
    return out

def main():
    logging.basicConfig(level=logging.INFO,format='%(asctime)s %(message)s',handlers=[logging.StreamHandler(),logging.FileHandler('residual_audit.log','w')])
    r=b.residual(M,T);orig_trop=wrap(b.positions(M,T)-TARGET)
    assert np.max(np.abs(r-orig_trop))<1e-10
    off=-float(r.mean());relative=wrap(r-r[0])
    rows=stage_trace()
    summary=dict(candidate=q,mean_residual_deg=float(r.mean()),rms_deg=rms(r),
                 hypothetical_best_common_offset_deg=off,rms_after_common_offset_deg=rms(wrap(r+off)),
                 offset_residuals=mapping(wrap(r+off)),
                 relative_to_sun_residuals=mapping(relative),
                 rms_excluding_saturn_deg=rms(r[:-1]),saturn_sse_share_percent=100*float(r[-1]**2/np.dot(r,r)),
                 frame_algebra_max_difference_deg=float(np.max(np.abs(r-orig_trop))),
                 max_same_time_table_smooth_difference_deg=max(abs(row['table_minus_smooth_same_time_deg']) for row in rows),
                 max_mean_float_difference_deg=max(abs(row['mean_float_minus_rational_deg']) for row in rows),
                 stage_rows=rows)
    LOG.info('Summary: %s', {k:v for k,v in summary.items() if k not in ['stage_rows','candidate']})
    clocks=clock_tests()
    s0,s1=b.datetime_to_native(b.START),b.datetime_to_native(b.END)
    grid=np.linspace(s0,s1,round(s1-s0)+1)
    cert=[]
    for z in source['branches']:
        m=Native(z['numerics'],z['ayana_sign'])
        cert.append(certified_joint(m,grid,z['joint_best']['native_day']))
    out=dict(summary=summary,clock_diagnostics=clocks,certified_global_joint=cert,
             branch_note='Table -1 is primary native branch; alternate sign formal only',
             native_kernel_sha256=hashlib.sha256(Path('native_model.py').read_bytes()).hexdigest(),
             calibration=False,external_planet_ephemeris=False,observations_epoch_not_confirmed=True,
             method_note='Numbers diagnose differences from supplied chart only, not verified historical ephemeris errors. Common offset is hypothetical only. All times fixed IST proleptic Gregorian.')
    Path('residual_audit_results.json').write_text(json.dumps(out,indent=2)+'\n')
if __name__=='__main__':main()
