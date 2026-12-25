"""Reproducible full-range audit with structured, reason-coded traces.
Run: python audit_scan.py --out run_full --step-min 1
K scan has no longitude envelope; B-first examines all days and uses conservative planet envelopes
after phase availability, then independently root-splits retained intervals. Dense replay compares 0.25-min roots.
"""
import argparse,csv,gzip,hashlib,json,logging,math,time,sys
from pathlib import Path
from collections import Counter,defaultdict
from functools import lru_cache
import numpy as np
from scipy.optimize import brentq,minimize_scalar
from native_model import *
LOGGER=logging.getLogger('birth_audit')
STAGE={'root':1,'sun':2,'moon':4,'tithi':8,'yoga':16,'lagna':32,'month':64,'wed_sunrise':128,'wed_midnight':256}
B_KEYS={'phase':[60,72],'node':[30,60],'lagna':[180,210],'svati':[186+2/3,200],'solar_month':[120,150],**{k:list(RANGES[i]) for i,k in enumerate(NAMES)}}
# 100°/day is deliberately very conservative for the four SS corrected planets; see audit report.
P_SPEED_GUARD=100.
def plain(v):
    if isinstance(v,np.generic):return plain(v.item())
    if isinstance(v,np.ndarray):return [plain(x) for x in v]
    if isinstance(v,float):return v if math.isfinite(v) else None
    if isinstance(v,dict):return {str(k):plain(x) for k,x in v.items()}
    if isinstance(v,(list,tuple,set)):return [plain(x) for x in v]
    return v
def csvwrite(path,rows,fields=None):
    rows=list(rows);keys=fields or list(dict.fromkeys(k for r in rows for k in r)) or ['status','count']
    with open(path,'w',newline='',encoding='utf8') as f:
        w=csv.DictWriter(f,fieldnames=keys);w.writeheader()
        if rows:
            for r in rows:w.writerow({k:(json.dumps(plain(v),separators=(',',':')) if isinstance(v,(dict,list,tuple,set)) else plain(v)) for k,v in r.items()})
        elif not fields:w.writerow({'status':'no_survivors','count':0})
class Trace:
    def __init__(self,out,detail=True):
        self.out=out;out.mkdir(parents=True,exist_ok=True);self.detail=detail
        self.f=gzip.open(out/'events.jsonl.gz','wt',encoding='utf8');self.n=0
    def event(self,trace_type,**kw):
        self.n+=1
        self.f.write(json.dumps(plain(dict(trace_type=trace_type,**kw)),separators=(',',':'),allow_nan=False)+'\n')
    def close(self):self.f.close()
def setup(out):
    LOGGER.handlers.clear();LOGGER.setLevel(logging.DEBUG);LOGGER.propagate=False
    fmt=logging.Formatter('%(asctime)s %(levelname)s %(message)s')
    h=logging.FileHandler(out/'audit.log',mode='w');h.setLevel(logging.DEBUG);h.setFormatter(fmt);LOGGER.addHandler(h)
    h=logging.StreamHandler(sys.stdout);h.setLevel(logging.INFO);h.setFormatter(fmt);LOGGER.addHandler(h)
def compact_state(m,t):
    st=m.state(t);return {k:float(v) for k,v in st.items()}
def flags(st):
    pf=[bool(inside(st[k],*RANGES[i])) for i,k in enumerate(NAMES)]
    return dict(phase=bool(inside(st['phase'],60,72)),nodes=bool(inside(st['node'],30,60)),lagna=bool(inside(st['lagna'],180,210)),svati=bool(inside(st['moon'],186+2/3,200)),planet_flags=pf,combos=combos(pf))
def signed_margin(x,lo,hi):
    # signed distance to nearest edge within a non-wrapping angular interval
    return (hi-lo)/2 - abs(float(wrap(x-(lo+hi)/2)))
def roots_for_boundary(m,key,bound,g,values,stats):
    f=wrap(values-bound);cuts=[]
    def fun(t):
        # Evaluate only the field needed. Same numerical kernel.
        if key=='phase':v=m.ph(t)
        elif key=='node':v=m.mean(t,'Rahu')
        elif key=='lagna':v=m.loc(t)[1]
        elif key=='svati':v=m.lum(t,'Moon')
        elif key=='solar_month':v=m.lum(t,'Sun')
        else:v=m.pl(t,key)
        return float(wrap(v-bound))
    def add(a,b,fa,fb):
        if fa==0:cuts.append(float(a))
        if fb==0:cuts.append(float(b))
        if fa*fb<0 and abs(fa-fb)<180:
            r=brentq(fun,float(a),float(b),xtol=2e-11,rtol=9e-16)
            err=abs(fun(r))
            stats['max_root_error']=max(stats['max_root_error'],err)
            if err>ROOT_DEG_TOL:raise ArithmeticError(f'invalid boundary root {key}: {err}')
            cuts.append(r);stats['roots']+=1
    for i in np.flatnonzero((f[:-1]*f[1:]<=0)|(abs(f[:-1])<ROOT_DEG_TOL)|(abs(f[1:])<ROOT_DEG_TOL)):
        add(g[i],g[i+1],f[i],f[i+1])
    # Same-sign crossings near a station/extremum can be invisible to sign-only detection.
    # Unwrap the physical longitude; find local extrema, minimize/maximize residual in a local bracket.
    un=np.rad2deg(np.unwrap(np.deg2rad(values)));sl=np.diff(un)
    for i in np.flatnonzero(sl[:-1]*sl[1:]<=0)+1:
        if abs(sl[i-1])+abs(sl[i])<1e-12:continue
        if abs(f[i])>2.0:continue
        sign=1 if sl[i-1]<0 else -1
        if abs(f[i-1]-f[i+1])>=180:continue
        origin=float(g[i]);opt=minimize_scalar(lambda u:sign*fun(origin+u),bounds=(float(g[i-1])-origin,float(g[i+1])-origin),method='bounded',options={'xatol':1e-11})
        if not opt.success:raise ArithmeticError('extremum search failed')
        r=origin+float(opt.x);fr=fun(r);stats['extrema_checked']+=1
        add(g[i-1],r,f[i-1],fr);add(r,g[i+1],fr,f[i+1])
        # preserve a numerical tangency as an explicit boundary point
        if abs(fr)<ROOT_DEG_TOL:cuts.append(r);stats['near_tangencies']+=1
    return cuts
def b_partition(m,bday,lo,hi,step,stats):
    # Middle-fifth endpoints are exact verified roots; partition every predicate threshold.
    n=max(2,int(math.ceil((hi-lo)*1440/step))+1);g=np.linspace(lo,hi,n);st=m.state(g);cuts=[lo,hi]
    for key,bb in B_KEYS.items():
        for val in bb:cuts.extend(roots_for_boundary(m,key,val,g,np.asarray(st[key]),stats))
    cuts=sorted(cuts);clean=[]
    for t in cuts:
        if not clean or t-clean[-1]>1e-9:clean.append(float(t))
    out=[]
    for a,b in zip(clean,clean[1:]):
        if b<=a:continue
        t=(a+b)/2;st=compact_state(m,t);f=flags(st)
        # Lunar month constant within a bright Ṣaṣṭhī segment; solar month split explicitly.
        months=m.months(t) if f['phase'] else ()
        margins={k:signed_margin(st[k],*B_KEYS[k]) for k in B_KEYS}
        margins['middle']=float(min(m.middle_residual(t,-1),-m.middle_residual(t,1)))
        if margins['middle']<-1e-6:raise ArithmeticError('segment escaped middle-day interval')
        out.append(dict(lo=a,hi=b,t=t,state=st,flags=f,months=months,margins=margins))
    # Explicit boundary instants evaluated separately; distinguish zero-duration from interior.
    points=[]
    for t in clean:
        st=compact_state(m,t);f=flags(st)
        if f['phase'] and f['lagna'] and f['combos']:
            # no arbitrary epsilon expands sign/tithi half-open limits
            points.append(dict(t=t,state=st,flags=f,months=m.months(t),middle=float(min(m.middle_residual(t,-1),-m.middle_residual(t,1)))))
    stats['segments']+=len(out);stats['boundary_candidates']+=len(points)
    return out,points
def k_masks(m,t,valid):
    st=m.state(t)
    bits=valid.astype(np.uint16)
    for name,key,lo,hi in [('sun','sun',120,150),('moon','moon',40,53+1/3),('tithi','phase',264,276),('yoga','yoga',173+1/3,186+2/3),('lagna','lagna',30,60)]:
        bits|=(valid&inside(st[key],lo,hi)).astype(np.uint16)*STAGE[name]
    return bits,st
def stats_init():return {'roots':0,'max_root_error':0.,'extrema_checked':0,'near_tangencies':0,'segments':0,'boundary_candidates':0}
def fullscan(args):
    out=Path(args.out);out.mkdir(parents=True,exist_ok=True);setup(out);trace=Trace(out)
    days=np.arange(jdn(1-args.start,1,1)-EPOCH,jdn(2-args.end,1,1)-EPOCH,dtype=np.int64)
    # End is exclusive Jan 1 of following year. For 3100 BCE, astro year −3099 is current.
    LOGGER.info('run start=%s BCE end=%s BCE days=%s range=[%s,%s) step_min=%s',args.start,args.end,len(days),days[0],days[-1]+1,args.step_min)
    trace.event('configuration',start=args.start,end=args.end,days=len(days),epoch_jdn=EPOCH,constants=REV,apogees=AP0,step_min=args.step_min,tolerance_min=args.tol,envelope_step_min=args.envelope_step_min,planet_speed_guard=P_SPEED_GUARD,stage_bits=STAGE,month_codes={'0':'amanta','1':'purnimanta','2':'solar_sun_simha'},nodes='conditional Taurus/Scorpio',middle='central fifth daylight',gap='371 sunrises; separate 371 local midnight dates')
    counts=[];k_rows=[];b_rows=[];pairs=[];b_first=[];b_sum=[];root_rows=[];part_stats=[]
    with gzip.open(out/'day_trace.csv.gz','wt',newline='') as fday,gzip.open(out/'b_day_trace.csv.gz','wt',newline='') as fb:
      dayfields=['numerics','ayana_sign','a','midnight_residual_deg','midnight_mask','limb_mask','geo_mask','center_mask','limb_minutes','geo_minutes','center_minutes']
      dw=csv.writer(fday);dw.writerow(dayfields)
      bw=csv.writer(fb);bw.writerow(['numerics','ayana_sign','B_day','phase_possible','possible_planets_mask','possible_three','sampled_speed_guard_max_deg_day','reason'])
      for numeric in ('table','smooth'):
       for sg in (1,-1):
        m=Native(numeric,sg);stats=stats_init();tic=time.perf_counter()
        mid=m.solar_event(days);mr=m.solar_residual(mid);events={'midnight':mid};resid={}
        for kind in ('limb','geo','center'):
            t,r,ha,hb=m.rise_window(mid,kind,args.tol);events[kind]=t;resid[kind]=r
            rr=dict(numerics=numeric,ayana_sign=sg,event=kind,all_days=len(days),bracketed_rises=int(np.isfinite(t).sum()),max_residual_deg=float(np.nanmax(abs(r))) if np.any(np.isfinite(r)) else 0.)
            root_rows.append(rr);trace.event('root_check',**rr);LOGGER.info('%s %+d %s all_days=%s bracketed=%s max_residual_deg=%.3g',numeric,sg,kind,len(days),rr['bracketed_rises'],rr['max_residual_deg'])
        event_masks={};event_records={}
        for kind,tt in events.items():
            v=np.isfinite(tt);bits,st=k_masks(m,tt,v)
            complete=(bits&63)==63
            # Verify weekday on actual event day. Avoid NaN comparison contamination.
            pre=tt<mid-1e-10
            bits|=((days+4)%7==3).astype(np.uint16)*STAGE['wed_sunrise']
            bits|=((days+5-pre.astype(int))%7==3).astype(np.uint16)*STAGE['wed_midnight']
            records=[]
            for i in np.flatnonzero(complete):
                d=int(days[i]);t=float(tt[i]);months=m.months(t)
                if months:bits[i]|=STAGE['month']
                st1={k:float(x[i]) for k,x in st.items()}
                rec=dict(numerics=numeric,ayana_sign=sg,event=kind,a=d,reference_midnight_date=date(d),event_local_midnight_date=date(local_midnight_day(d,t,float(mid[i]))),t=t,midnight_t=float(mid[i]),event_minus_mid_min=float((t-mid[i])*1440),
                         limb_minus_mid_min=float((events['limb'][i]-mid[i])*1440),geo_minus_mid_min=float((events['geo'][i]-mid[i])*1440),center_minus_mid_min=float((events['center'][i]-mid[i])*1440),
                         limb_altitude_at_event_deg=float(m.hclock(t,'limb')),sunrise_weekday=sunrise_v(d),midnight_weekday=weekday_k(d,t,float(mid[i]),'midnight_date'),month_options=months,**st1)
                records.append(rec);k_rows.append(rec);trace.event('K_complete_angular_gates',**rec,graha_stages=m.trace_grahas(t))
            event_masks[kind]=bits;event_records[kind]=records
        del st
        for i,d in enumerate(days):
            dw.writerow([numeric,sg,int(d),float(mr[i]),*[int(event_masks[k][i]) for k in ('midnight','limb','geo','center')],*[(float((events[k][i]-mid[i])*1440) if np.isfinite(events[k][i]) else '') for k in ('limb','geo','center')]])
        # cache B partitions by actual B day, independent of K event type or weekday rule
        @lru_cache(maxsize=None)
        def parts(d):
            lo,hi=m.middle_window(float(d));return b_partition(m,d,float(lo),float(hi),args.step_min,stats)
        def pos_flags(z):
            return z['flags']
        def segment_pass(z,need_nodes=True,typ=None):
            f=z['flags'];return f['phase'] and f['lagna'] and bool(f['combos']) and (f['nodes'] or not need_nodes) and bool(z['months']) and (typ is None or typ in z['months'])
        for kind,recs in event_records.items():
          bits=event_masks[kind]
          for rule,flag in [('sunrise',STAGE['wed_sunrise']),('midnight_date',STAGE['wed_midnight']),('unrestricted',0)]:
            w=(bits&flag)!=0 if flag else np.ones(len(bits),bool)
            row=dict(numerics=numeric,ayana_sign=sg,event=kind,weekday_rule=rule,nights=len(days),core=int(sum(w&((bits&15)==15))),harshana=int(sum(w&((bits&31)==31))),lagna=int(sum(w&((bits&63)==63))),K_month=0,B_phase_middle=0,B_phase_nodes=0,B_phase_nodes_lagna=0,B_exaltation_triple_without_nodes=0,B_exaltation_triple_with_nodes=0,B_same_month_without_nodes=0,B_same_month_with_nodes=0,**{c:0 for c in COMBOS})
            for rec in recs:
                d=rec['a'];t=rec['t'];m0=rec['midnight_t']
                if rule!='unrestricted' and weekday_k(d,t,m0,rule)!=3:continue
                if not rec['month_options']:continue
                row['K_month']+=1;bd=b_day(d,t,m0,rule);seg,points=parts(bd)
                phs=[z for z in seg if z['flags']['phase']];nd=[z for z in phs if z['flags']['nodes']]
                nl=[z for z in nd if z['flags']['lagna']]
                ex0=[z for z in phs if z['flags']['lagna'] and z['flags']['combos']]
                ex1=[z for z in ex0 if z['flags']['nodes']]
                rel=[z for z in ex0 if set(z['months'])&set(rec['month_options'])]
                strict=[z for z in rel if z['flags']['nodes']]
                # include a genuine zero-width feasible boundary separately, no widening.
                pp=[]
                for p in points:
                    pf=p['flags']
                    if p['middle']>=-1e-8 and pf['phase'] and pf['lagna'] and pf['combos'] and set(p['months'])&set(rec['month_options']):pp.append(p)
                row['B_phase_middle']+=bool(phs);row['B_phase_nodes']+=bool(nd);row['B_phase_nodes_lagna']+=bool(nl)
                row['B_exaltation_triple_without_nodes']+=bool(ex0);row['B_exaltation_triple_with_nodes']+=bool(ex1)
                row['B_same_month_without_nodes']+=bool(rel or pp);row['B_same_month_with_nodes']+=bool(strict or any(z['flags']['nodes'] for z in pp))
                reason='pass' if strict or any(z['flags']['nodes'] for z in pp) else ('B_PHASE' if not phs else 'B_NODES' if not nd else 'B_LAGNA' if not nl else 'B_EXALTATION' if not ex1 else 'B_MONTH')
                reachable=set()
                for z in strict:
                    for c in z['flags']['combos']:
                        reachable.add(c);pairs.append(dict(**rec,weekday_rule=rule,B_day=bd,B_date=date(bd),elapsed_sunrises=elapsed_sunrises(d,bd),combo=c,common_months=sorted(set(z['months'])&set(rec['month_options'])),B_lo=z['lo'],B_hi=z['hi'],B_t=z['t'],B_state=z['state'],B_flags=z['flags']))
                for p in pp:
                    if p['flags']['nodes']:
                        for c in p['flags']['combos']:
                            reachable.add(c);pairs.append(dict(**rec,weekday_rule=rule,B_day=bd,B_date=date(bd),elapsed_sunrises=elapsed_sunrises(d,bd),combo=c,common_months=sorted(set(p['months'])&set(rec['month_options'])),B_lo=p['t'],B_hi=p['t'],B_t=p['t'],B_state=p['state'],B_flags=p['flags']))
                for c in reachable:row[c]+=1
                if rule!='unrestricted' and weekday_b(bd)!=3:raise AssertionError('dual weekday bridge mismatch')
                # Candidate-level trace: all elementary intervals, margins, and all individual planets.
                best=max(seg,key=lambda z:min(z['margins'][k] for k in ('phase','node','lagna'))) if seg else None
                b_rows.append(dict(numerics=numeric,ayana_sign=sg,event=kind,weekday_rule=rule,K_a=d,B_day=bd,B_date=date(bd),sunrise_gap=elapsed_sunrises(d,bd),K_weekday=weekday_k(d,t,m0,rule),B_weekday=weekday_b(bd),first_failure=reason,**{k:bool(v) for k,v in [('B_phase',phs),('B_nodes',nd),('B_lagna',nl),('B_exalt_without_nodes',ex0),('B_exalt_with_nodes',ex1),('B_month_relaxed',rel),('B_month_strict',strict)]},best_joint_margins=best['margins'] if best else {},best_state=best['state'] if best else {}))
                trace.event('BK_candidate',model=numeric,sign=sg,event_kind=kind,weekday_rule=rule,K_a=d,B_day=bd,sunrise_gap=elapsed_sunrises(d,bd),reason=reason,segments=seg,boundary_points=points,graha_stages=(m.trace_grahas(best['t']) if best else {}))
            counts.append(row);LOGGER.info('K-first %s %+d %s %s core=%d K=%d B_phase=%d B_nodes=%d joint=%d',numeric,sg,kind,rule,row['core'],row['K_month'],row['B_phase_middle'],row['B_phase_nodes'],row['B_same_month_with_nodes'])
            trace.event('K_first_counts',**row)
        # Independent B-first: all actual middle-fifth intervals; phase possible by
        # monotone true elongation (check endpoints & midpoint), no ascendant/node prefilter.
        blo,bhi=m.middle_window(days);e0=m.ph(blo);em=m.ph((blo+bhi)/2);e1=m.ph(bhi)
        delta=wrap(e1-e0);dm=wrap(em-e0)
        if np.any(delta<=0)|np.any(dm<0)|np.any(dm>delta):raise ArithmeticError('B phase monotonicity audit failed')
        phase_possible=(e0<72)&(e0+delta>=60)
        ids=np.flatnonzero(phase_possible)
        # dense 17-point planetary enclosure: uncertainty buffer based on 100 deg/day.
        # No angular lagna or node gate until root-partition stage.
        p_mask=np.zeros(len(days),np.uint8);speed=np.zeros(len(days));triple=np.zeros(len(days),bool)
        for chunk in np.array_split(ids,max(1,len(ids)//2048+1)):
            if not len(chunk):continue
            n=17 if args.envelope_step_min==0 else max(17,int(np.ceil(np.max(bhi[chunk]-blo[chunk])*1440/args.envelope_step_min))+1)
            g=blo[chunk,None]+(bhi[chunk]-blo[chunk])[:,None]*np.linspace(0,1,n)
            dt=(bhi[chunk]-blo[chunk])/(n-1);maxv=np.zeros(len(chunk))
            for i,k in enumerate(NAMES):
                p=m.pl(g,k);v=abs(wrap(np.diff(p,axis=1))/dt[:,None]).max(axis=1)
                maxv=np.maximum(maxv,v)
                if np.any(v>P_SPEED_GUARD):raise ArithmeticError('planet speed violated guard')
                dist=np.maximum(0,abs(wrap(p-(RANGES[i].mean())))-15)
                yes=dist.min(axis=1)<=P_SPEED_GUARD*dt/2+1e-8
                p_mask[chunk]|=yes.astype(np.uint8)*(1<<i)
            speed[chunk]=maxv;triple[chunk]=np.array([int(x).bit_count()>=3 for x in p_mask[chunk]])
        for i,d in enumerate(days):
            why='B_PHASE' if not phase_possible[i] else 'PLANET_INTERVAL_ENVELOPE' if not triple[i] else 'ROOT_PARTITION'
            bw.writerow([numeric,sg,int(d),int(phase_possible[i]),int(p_mask[i]),int(triple[i]),float(speed[i]),why])
        kval=defaultdict(list)
        for k,rs in event_records.items():
            for r in rs:kval[r['a']].append(r)
        starts=Counter();stage_days=defaultdict(set)
        for d in days[triple]:
            bd=int(d);seg,points=parts(bd)
            for z in seg:
                f=z['flags']
                for c in f['combos']:
                    stage_days[(c,'triple_middle')].add(bd)
                    if f['phase']:stage_days[(c,'phase_middle')].add(bd)
                    if f['phase'] and f['lagna']:stage_days[(c,'phase_lagna_middle')].add(bd)
                    if segment_pass(z,False):stage_days[(c,'month_without_nodes')].add(bd)
                    if segment_pass(z,True):stage_days[(c,'month_with_nodes')].add(bd)
                    if segment_pass(z,True) and weekday_b(bd)==3:stage_days[(c,'month_nodes_wed')].add(bd)
                    match=[r for r in kval[bd+372] if set(z['months'])&set(r['month_options']) and r['event']!='midnight' and r['sunrise_weekday']==3]
                    if segment_pass(z,True) and weekday_b(bd)==3 and match:stage_days[(c,'joint_actual_rise')].add(bd)
                    if f['phase']:
                        b_first.append(dict(numerics=numeric,ayana_sign=sg,B_day=bd,B_date=date(bd),combo=c,B_lo=z['lo'],B_hi=z['hi'],middle=True,lagna=f['lagna'],month_options=z['months'],nodes=f['nodes'],weekday=weekday_b(bd),state=z['state'],margins=z['margins'],K_matching_actual_rises=len(match)))
            for p in points:
                pf=p['flags']
                if p['middle']>=-1e-8:
                    for c in pf['combos']:
                        if pf['phase'] and pf['lagna']:
                            stage_days[(c,'phase_lagna_middle')].add(bd)
                            if p['months']:stage_days[(c,'month_without_nodes')].add(bd)
                            if p['months'] and pf['nodes']:
                                stage_days[(c,'month_with_nodes')].add(bd)
                                if weekday_b(bd)==3:
                                    stage_days[(c,'month_nodes_wed')].add(bd)
                                    if any(r['event']!='midnight' and r['sunrise_weekday']==3 and set(p['months'])&set(r['month_options']) for r in kval[bd+372]):stage_days[(c,'joint_actual_rise')].add(bd)
            trace.event('B_first_partition',model=numeric,sign=sg,B_day=bd,segments=seg,boundary_points=points)
        for c in COMBOS:
            r=dict(numerics=numeric,ayana_sign=sg,combo=c,phase_possible_days=int(len(ids)),triple_envelope_days=int(triple.sum()),max_sampled_planet_speed_deg_day=float(speed.max()),**{stage:len(stage_days[(c,stage)]) for stage in ('triple_middle','phase_middle','phase_lagna_middle','month_without_nodes','month_with_nodes','month_nodes_wed','joint_actual_rise')})
            b_sum.append(r);trace.event('B_first_counts',**r);LOGGER.info('B-first %s %+d %s triple+phase=%d lagna=%d full=%d',numeric,sg,c,r['phase_middle'],r['phase_lagna_middle'],r['joint_actual_rise'])
        part_stats.append(dict(numerics=numeric,ayana_sign=sg,**stats,unique_B_partitions=parts.cache_info().currsize,elapsed_s=time.perf_counter()-tic));trace.event('partition_stats',**part_stats[-1])
        parts.cache_clear()
    csvwrite(out/'k_first_counts.csv',counts);csvwrite(out/'k_candidates.csv',k_rows);csvwrite(out/'bk_diagnostics.csv',b_rows);csvwrite(out/'bk_survivors.csv',pairs,fields=list(pairs[0]) if pairs else ['numerics','ayana_sign','event','a','reference_midnight_date','event_local_midnight_date','t','midnight_t','event_minus_mid_min','weekday_rule','B_day','B_date','elapsed_sunrises','combo','common_months','B_lo','B_hi','B_t','B_state','B_flags']);csvwrite(out/'b_first_counts.csv',b_sum);csvwrite(out/'b_first_partial_intervals.csv',b_first);csvwrite(out/'root_verification.csv',root_rows);csvwrite(out/'partition_stats.csv',part_stats)
    # Explicit downstream gate: no false claim to have executed a Y/H/A search.
    downstream=dict(status='BLOCKED_EMPTY_BK_SET' if not pairs else 'B_K_SURVIVORS_REQUIRE_DOWNSTREAM_SOLVER',pairs=len(pairs),Lagadha='not applied to empty seed set' if not pairs else 'pending',twins='deferred',archive='unchanged')
    (out/'downstream_status.json').write_text(json.dumps(downstream,indent=2));trace.event('downstream_gate',**downstream)
    LOGGER.info('DONE %s; detailed JSON trace records=%s',downstream,trace.n);trace.close()
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--start',type=int,default=3500);p.add_argument('--end',type=int,default=3100);p.add_argument('--step-min',type=float,default=1.);p.add_argument('--tol',type=float,default=48.);p.add_argument('--out',default='run_full');p.add_argument('--envelope-step-min',type=float,default=0,help='0=17 samples; positive value=dense maximum step in minutes')
    a=p.parse_args()
    if not(1<=a.end<=a.start and 0<a.step_min<=2 and 0<a.tol<=90 and 0<=a.envelope_step_min<=10):p.error('invalid scan limits')
    try:fullscan(a)
    except Exception:
        LOGGER.exception('AUDIT FAILED; do not use incomplete outputs');raise
