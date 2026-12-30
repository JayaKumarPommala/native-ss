"""Partial-input native inverse solver. No observed epoch hint or calibration.
Candidate-dependent input conversion; analytic interval pruning; positive-path
and endpoint coverage. A boundary undecided at requested time resolution is
never misreported as accepted. Mean civil time only.
"""
import datetime as dt, json, logging
from pathlib import Path
import numpy as np
import blind_reverse as b
from native_model import Native, wrap, mod
from audit_fit import bound, AYA_LIP
from ss_accuracy import diagnostics as source_diagnostics

LOG=logging.getLogger('solver_v4')
SUPPORTED=('Sun','Moon','Mercury','Venus','Mars','Jupiter','Saturn','Rahu','Ketu')
def vec(m,t,names,obs,frame):
    p=m.positions(t,names)
    supplied=mod(obs-np.asarray(m.ayana(t))[...,None]) if frame=='tropical' else obs
    return wrap(p-supplied)
def ist_label(t):return b.native_to_datetime(t).isoformat(timespec='milliseconds')+'+05:30'
def speed(k,frame):
    if k in ('Rahu','Ketu'):
        from native_model import RATE
        return abs(RATE['Rahu'])+(AYA_LIP if frame=='tropical' else 0.)
    # Bound() includes ayana even when nirayana; conservative in that case.
    return bound(k)[0]
def merge(segs):
    out=[]
    for lo,hi in sorted(segs):
        if out and lo<=out[-1][1]+1e-12:out[-1][1]=max(out[-1][1],hi)
        else:out.append([float(lo),float(hi)])
    return out

def moon_brackets(g,moon,upper_speed):
    # Bound of 120 degrees gives ample headroom from the wrap ambiguity.
    # Retain V4's exact grid values, including the final partial span.
    if len(g)<2:return g[:0],g[:0]
    step=max(1,min(8,int(120/(upper_speed*np.max(np.diff(g))))))
    idx=np.arange(0,len(g)-1,step)
    idx=np.r_[idx,len(g)-1]
    rr=moon(g[idx])
    inc=wrap(np.diff(rr))
    # Fall back to the original screen if a future mode violates the bound.
    if not np.all((inc>0)&(inc<180)):
        rr=moon(g)
        increments=wrap(np.diff(rr))
        assert np.all((increments>0)&(increments<20))
        ix=np.flatnonzero((rr[:-1]<=0)&(rr[1:]>0))
        return g[ix].copy(),g[ix+1].copy()
    found=np.flatnonzero((rr[:-1]<=0)&(rr[1:]>0))
    l=idx[found].copy();h=idx[found+1].copy()
    while np.any(h-l>1):
        i=(l+h)//2
        # Do not move a bracket that has already reached adjacent indices.
        active=h-l>1; x=moon(g[i])
        right=active&(x<=0);left=active&~right
        l=np.where(right,i,l);h=np.where(left,i,h)
    return g[l].copy(),g[h].copy()

def solve(targets,start,end,frame='tropical',m=Native('table',-1),tol=.02,rms_gate=.05,
          boundary_seconds=.02,telemetry=None):
    if telemetry:telemetry.mark("inverse_validate_inputs")
    if frame not in ('tropical','nirayana'):raise ValueError('invalid frame')
    names=[k for k,x in targets.items() if x is not None and k in SUPPORTED]
    if not names:return {'status':'UNDERDETERMINED','reason':'no supported numeric observations'}
    if 'Moon' not in names:return {'status':'INSUFFICIENT_TIME_ANCHOR','reason':'this exact inverse path requires Moon longitude'}
    obs=np.array([targets[k] for k in names],dtype=float)
    if not np.all(np.isfinite(obs)) or np.any((obs<0)|(obs>=360)):raise ValueError('longitude must be [0,360)')
    if tol<=0 or rms_gate<=0 or boundary_seconds<=0:raise ValueError('positive tolerance required')
    start,end=float(start),float(end)
    if not start<end:raise ValueError('nonempty window required')
    j=names.index('Moon')
    # Padding guarantees inclusion of any lunar tolerance band clipped at an
    # input endpoint, even when its exact lunar root falls outside the window.
    min_speed=bound('Moon')[1]
    radius=tol/min_speed+1e-8
    if telemetry:telemetry.mark('inverse_lunar_grid')
    g=np.linspace(start-radius,end+radius,int(np.ceil(end-start+2*radius))+1)
    moon=lambda t:vec(m,t,['Moon'],np.array([obs[j]]),frame)[...,0]
    # Analytic rate bounds already used by V4. On a <180-degree monotone
    # segment a negative-to-positive wrapped residual crosses exactly one
    # target. Recover the original daily brackets, not a new root lattice.
    if telemetry:telemetry.mark('inverse_moon_brackets')
    if type(m) is Native:
        lo,hi=moon_brackets(g,moon,bound('Moon')[0])
    else:
        # No coarse bound is asserted for independently overridden models.
        rr=moon(g);increments=wrap(np.diff(rr))
        assert np.all((increments>0)&(increments<20))
        ix=np.flatnonzero((rr[:-1]<=0)&(rr[1:]>0))
        lo,hi=g[ix].copy(),g[ix+1].copy()
    if telemetry:telemetry.mark("inverse_lunar_bisection")
    for _ in range(40):
        mid=(lo+hi)/2
        left=moon(mid)<0
        lo=np.where(left,mid,lo);hi=np.where(left,hi,mid)
        if np.all(np.nextafter(lo,hi)>=hi):
            break
    roots=(lo+hi)/2
    assert np.max(np.abs(moon(roots)),initial=0)<1e-7
    lo=np.maximum(start,roots-radius);hi=np.minimum(end,roots+radius)
    ok=(hi>=lo);roots,lo,hi=roots[ok],lo[ok],hi[ok]
    if telemetry:telemetry.mark("inverse_planetary_gate")
    v=np.array([speed(k,frame) for k in names])
    rv=vec(m,np.clip(roots,start,end),names,obs,frame)
    mid=(lo+hi)/2;pm=np.abs(vec(m,mid,names,obs,frame))
    low=np.maximum(0,pm-(hi-lo)[:,None]*v/2)
    gate=np.all(low<=tol,axis=1)&(np.sqrt(np.mean(low*low,axis=1))<=rms_gate)
    # Within each surviving root envelope, bracket all passing segments and
    # report any unresolved boundary pieces at a finite time resolution.
    if telemetry:telemetry.mark("inverse_interval_refinement")
    lo,hi=lo[gate],hi[gate];accepted=[];uncertain=[];excluded=0;nodes=0
    while len(lo):
        mid=(lo+hi)/2
        x=np.abs(vec(m,mid,names,obs,frame));rad=(hi-lo)[:,None]*v/2
        lower=np.maximum(0,x-rad);upper=np.minimum(180,x+rad)
        reject=np.any(lower>tol,axis=1)|(np.sqrt(np.mean(lower*lower,axis=1))>rms_gate)
        accept=np.all(upper<=tol,axis=1)&(np.sqrt(np.mean(upper*upper,axis=1))<=rms_gate)&~reject
        boundary=((hi-lo)*86400<=boundary_seconds)&~accept&~reject
        nodes+=len(lo);excluded+=int(reject.sum())
        accepted+=list(zip(lo[accept],hi[accept]));uncertain+=list(zip(lo[boundary],hi[boundary]))
        keep=~(reject|accept|boundary)
        l,h,c=lo[keep],hi[keep],mid[keep]
        if np.any((c<=l)|(c>=h)):raise ArithmeticError('time resolution exceeded')
        lo,hi=np.concatenate([l,c]),np.concatenate([c,h])
    if telemetry:telemetry.mark("inverse_result_build")
    a=merge(accepted);u=merge(uncertain)
    sr=np.sqrt(np.mean(rv*rv,axis=1));i=int(np.argmin(sr)) if len(sr) else None
    best=None if i is None else {'native_day':float(np.clip(roots[i],start,end)),'ist':ist_label(np.clip(roots[i],start,end)),
          'rms_deg':float(sr[i]),'residuals':dict(zip(names,map(float,rv[i])))}
    out=dict(status='FEASIBLE' if a else 'BOUNDARY_UNRESOLVED' if u else 'REJECTED',frame=frame,
             numeric_bodies=names,ignored_bodies=[k for k in targets if k not in SUPPORTED],window=[ist_label(start),ist_label(end)],
             root_count=len(roots),initial_band_count=int(gate.sum()),refinement_nodes=nodes,
             accepted_intervals=[{'native_days':j,'time_ist':list(map(ist_label,j))} for j in a],
             unresolved_boundary_intervals=[{'native_days':j,'time_ist':list(map(ist_label,j))} for j in u],
             best_exact_moon_diagnostic=best,tol=tol,rms_gate=rms_gate,boundary_seconds=boundary_seconds)
    LOG.info('solve %s %s %d roots %d potential bands %d accepted intervals %d boundary intervals best %s',m.numerics,frame,len(roots),gate.sum(),len(a),len(u),best)
    return out

def tests():
    # Same fixed 500–2026 search for each synthetic source vector; reference
    # dates enter only generation and post-search verification.
    start=b.datetime_to_native(dt.datetime(500,1,1));end=b.datetime_to_native(dt.datetime(2026,12,26))
    m=Native('table',-1);out=[]
    fixtures=[(dt.datetime(1759,10,24,3,46,7),'nirayana'),(dt.datetime(863,4,16,17,28,31),'nirayana'),
              (dt.datetime(2011,7,9,6,12,43),'nirayana'),(dt.datetime(1703,9,13,1,55,19),'tropical')]
    names=['Sun','Moon','Saturn']
    for d,frame in fixtures:
        t=b.datetime_to_native(d);offset=m.ayana(t) if frame=='tropical' else 0
        x={k:round(float(mod(m.graha(t,k)+offset)),4)%360 for k in names}
        s=solve(x,start,end,frame,m)
        assert s['status']=='FEASIBLE'
        assert len(s['accepted_intervals'])==1
        assert s['accepted_intervals'][0]['native_days'][0]<=t<=s['accepted_intervals'][0]['native_days'][1]
        assert abs(s['best_exact_moon_diagnostic']['native_day']-t)*86400<1
        out.append({'reference':d.isoformat(),'target':x,**s})
    # Positive cases where lunar center is outside the requested time window.
    t=b.datetime_to_native(dt.datetime(1703,9,13,1,55,19));x={k:float(m.graha(t,k)) for k in names}
    clipped=solve(x,t+1/86400,t+60/86400,'nirayana',m)
    assert clipped['status']=='FEASIBLE' and len(clipped['accepted_intervals'])==1
    out.append({'reference':'clipped lunar tolerance interval, center outside search window',**clipped})
    return out

def parse_time(value,ending=False):
    # Dates are whole civil dates, ISO timestamps are exact instants.
    d=dt.datetime.fromisoformat(value)
    if d.tzinfo is not None:
        d=d.astimezone(dt.timezone(dt.timedelta(hours=5.5))).replace(tzinfo=None)
    if ending and len(value)==10:d+=dt.timedelta(days=1)
    return b.datetime_to_native(d)

def run_request(req,telemetry=None):
    """Trace all routed modes when structured diagnostics are enabled."""
    if not source_diagnostics.LOG.isEnabledFor(logging.INFO):
        return _run_request(req,telemetry)
    mode=req.get('mode') if isinstance(req,dict) else None
    known={'time_conversion','physical_obliquity_research','ss_manda_karna','ss_lunar_reverse',
           'ss_lunar_amplitudes','ss_lunar_axes','ss_lunar_orbit','ss_solar_clock','ss_kapala',
           'ss_instruments','ss_inference','ss_gati','ss_dynamics','ss_attraction','ss_obliquity_inverse',
           'ss_obliquity_history','ss_geometry_trace','sky_geometry','birth_workflow','source_accuracy','source_procedure'}
    safe_mode=mode if isinstance(mode,str) and mode in known else '<other>'
    with source_diagnostics.trace('route',mode=safe_mode,stage='dispatch') as info:
        result=_run_request(req,telemetry)
        if isinstance(result,dict) and isinstance(result.get('status'),str):
            info['result_status']=result['status'][:80]
        return result

def _run_request(req,telemetry=None):
    if req.get("mode") == "time_conversion":
        if telemetry:telemetry.mark("time_conversion")
        from ss_accuracy.birth_time import run_time_conversion
        return run_time_conversion(req)
    if req.get("mode") == "physical_obliquity_research":
        if telemetry:telemetry.mark("physical_obliquity_research")
        from physical_obliquity import run_physical_obliquity
        return run_physical_obliquity(req)
    if req.get("mode") == "ss_manda_karna":
        if telemetry:telemetry.mark("ss_manda_karna")
        from ss_accuracy.manda_karna import run
        return run(req)
    if req.get("mode") == "ss_lunar_reverse":
        if telemetry:telemetry.mark("ss_lunar_reverse")
        from ss_accuracy.lunar_reverse import run
        return run(req)
    if req.get("mode") == "ss_lunar_amplitudes":
        if telemetry:telemetry.mark("ss_lunar_amplitudes")
        from ss_accuracy.lunar_amplitudes import run
        return run(req)
    if req.get("mode") == "ss_lunar_axes":
        if telemetry:telemetry.mark("ss_lunar_axes")
        from ss_accuracy.lunar_axes import run
        return run(req)
    if req.get("mode") == "ss_lunar_orbit":
        if telemetry:telemetry.mark("ss_lunar_orbit")
        from ss_accuracy.lunar_orbit import run
        return run(req)
    if req.get("mode") == "ss_solar_clock":
        if telemetry:telemetry.mark("ss_solar_clock")
        from ss_accuracy.solar_clock import run
        return run(req)
    if req.get("mode") == "ss_kapala":
        if telemetry:telemetry.mark("ss_kapala")
        from ss_accuracy.kapala import run
        return run(req)
    if req.get("mode") == "ss_instruments":
        if telemetry:telemetry.mark("ss_instruments")
        from ss_accuracy.instruments import run
        return run(req)
    if req.get("mode") == "ss_inference":
        if telemetry:telemetry.mark("ss_inference")
        from ss_accuracy.ss_inference import run
        return run(req)
    if req.get("mode") == "ss_gati":
        if telemetry:telemetry.mark("ss_gati")
        from ss_accuracy.gati import run
        return run(req)
    if req.get("mode") == "ss_dynamics":
        if telemetry:telemetry.mark("ss_dynamics")
        from ss_accuracy.dynamics import run
        return run(req)
    if req.get("mode") == "ss_attraction":
        if telemetry:telemetry.mark("ss_attraction")
        from ss_accuracy.attraction import run
        return run(req)
    if req.get("mode") == "ss_obliquity_inverse":
        if telemetry:telemetry.mark("ss_obliquity_inverse")
        from ss_accuracy.obliquity_inverse import run
        return run(req)
    if req.get("mode") == "ss_obliquity_history":
        if telemetry:telemetry.mark("ss_obliquity_history")
        from ss_accuracy.obliquity_history import run_obliquity_history
        return run_obliquity_history(req)
    if req.get("mode") == "ss_geometry_trace":
        if telemetry:telemetry.mark("ss_geometry_trace")
        from ss_accuracy.geometry_rules import run_geometry_trace
        return run_geometry_trace(req)
    if req.get("mode") == "sky_geometry":
        if telemetry:telemetry.mark("sky_geometry")
        from ss_accuracy.sky_geometry import run_sky_geometry
        return run_sky_geometry(req)
    if req.get("mode") == "birth_workflow":
        from ss_accuracy.birth_workflow import run_birth_workflow
        return run_birth_workflow(req,telemetry)
    if req.get("mode") == "source_accuracy":
        if telemetry:telemetry.mark("source_accuracy")
        from ss_accuracy.api import run_accuracy_request
        return run_accuracy_request(req)
    if req.get("mode") == "source_procedure":
        if telemetry:telemetry.mark("recovered_source_profile")
        from ss_recovered.api import run_source_request
        return run_source_request(req)
    if telemetry:telemetry.mark("request_validation_conversion")
    cfg=req.get('solver',{})
    if cfg.get('allow_constant_calibration') or cfg.get('allow_modern_ephemeris_substitution'):
        raise ValueError('V4 is strictly native and uncalibrated')
    frame=req.get('zodiac','nirayana').lower()
    if frame=='sidereal':frame='nirayana'
    if frame not in ('nirayana','tropical'):raise ValueError('unsupported zodiac frame')
    sw=req['search_window'];start=parse_time(sw['start']);end=parse_time(sw['end'],True)
    targets={x['body']:x.get('lon') for x in req.get('constraints',[])}
    tol=req.get('tolerances',{}).get('planet_longitude_error_deg',.02)
    rms=req.get('fit_gate',{}).get('max_rms_deg',.05)
    m=Native('table',-1)
    if abs(end-start)<1e-14:
        if telemetry:telemetry.mark('forward_chart')
        a=m.ayana(start) if frame=='tropical' else 0.
        return {'status':'FORWARD_ONLY','time_ist':ist_label(start),'zodiac':frame,
                'grahas':{k:float(mod(m.graha(start,k)+a)) for k in SUPPORTED},
                'note':'A fixed timestamp is not a blind search.'}
    result=solve(targets,start,end,frame,m,tol,rms,telemetry=telemetry)
    if telemetry:telemetry.mark("request_metadata")
    result['constraint_scope']='Supported numeric longitudes only. Houses, star references and motion flags are separately reported, never silently treated as validated.'
    result['native_time_basis']='Fixed IST (UTC+05:30); SS 2.46 apparent-time routine is not added to a mean civil-time input.'
    result['tolerance_defaulted']=('planet_longitude_error_deg' not in req.get('tolerances',{}) or 'max_rms_deg' not in req.get('fit_gate',{}))
    return result

if __name__=='__main__':
    import argparse,itertools
    parser=argparse.ArgumentParser();parser.add_argument('--input');parser.add_argument('--output',default='solver_v4_results.json');parser.add_argument('--telemetry-dir',help='Write opt-in inverse request stage telemetry to an empty directory')
    parser.add_argument('--log-level',choices=['DEBUG','INFO','WARNING','ERROR'],default='INFO')
    parser.add_argument('--log-file',default='solver_v4.log',help='Path for this run log (overwritten)')
    parser.add_argument('--trace-json',help='Write opt-in structured request/operation traces to a new JSONL file')
    parser.add_argument('--trace-detail',action='store_true',help='Include event times and numerical eclipse-stage fields; requires --trace-json')
    args=parser.parse_args()
    logging.basicConfig(level=getattr(logging,args.log_level),format='%(asctime)s %(levelname)s %(name)s %(message)s',
                        handlers=[logging.StreamHandler(),logging.FileHandler(args.log_file,'w')])
    metrics=None
    if args.telemetry_dir:
        if not args.input:parser.error('--telemetry-dir requires --input')
        import engine_telemetry as trace
        trace.configure(args.telemetry_dir,new=True,ipc=False)
        metrics=trace.Clock('request_file_read')
    if args.input:
        request_text=Path(args.input).read_text()
        if metrics:metrics.mark('request_json_decode')
        if args.trace_detail and not args.trace_json:parser.error('--trace-detail requires --trace-json')
        if args.trace_json:
            with source_diagnostics.json_log(args.trace_json,detail=args.trace_detail):
                results=run_request(json.loads(request_text),telemetry=metrics)
        else:
            results=run_request(json.loads(request_text),telemetry=metrics)
    else:
        if args.trace_json or args.trace_detail:parser.error('structured tracing requires --input')
        start=b.datetime_to_native(b.START);end=b.datetime_to_native(b.END)
        results={'synthetic_tests':tests(),'1906_blind':[solve(b.TARGETS,start,end,'tropical',Native(n,s)) for n,s in itertools.product(['table','smooth'],[-1,1])]}
    if metrics:metrics.mark('response_json_encode')
    response=json.dumps(results,indent=2)+'\n'
    if metrics:metrics.mark('response_file_write')
    Path(args.output).write_text(response)
    if metrics:
        stats=metrics.finish()
        trace.event('inverse_run',status=results['status'],output_bytes=Path(args.output).stat().st_size,root_count=results.get('root_count',0),initial_band_count=results.get('initial_band_count',0),refinement_nodes=results.get('refinement_nodes',0),**stats)
        LOG.info('telemetry saved to %s; inverse major stages (seconds): %s',args.telemetry_dir,{k:round(v/1e9,4) for k,v in sorted(stats['stages_ns'].items(),key=lambda x:-x[1])[:6]})
        trace.shutdown()
