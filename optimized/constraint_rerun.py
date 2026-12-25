"""Constraint-only rerun of existing native kernel. No epoch/date conversion.
Bounded independent sample + previously screened regression seeds; not exhaustive.
"""
import json, logging, collections, time, gzip
from pathlib import Path
import numpy as np
from scipy.optimize import brentq
from chronology import VW, a_cells, daylight, nominal, close, DBM, V, FreePhase, inside, mod, wrap, MAX, MAXH, SY, D, REV, EPS, BASE
from native_model import NAMES, RANGES, ROOT_DEG_TOL
from family_vector import Family
from concurrent.futures import ProcessPoolExecutor
P=Path(__file__).parent
log=logging.getLogger('constraint_rerun')
log.handlers=[];log.propagate=False;log.setLevel(logging.INFO)
for h in [logging.StreamHandler(),logging.FileHandler(P/'constraint_rerun.log',mode='w')]:
 h.setFormatter(logging.Formatter('%(asctime)s %(message)s'));log.addHandler(h)
C=collections.Counter
EPSD=float(np.degrees(EPS))
def k_candidates(seed,eps=EPSD,margin=48):
 m=Family('table',seed,geometry_only=True);S=m.lum(0,'Sun');M=m.lum(0,'Moon')
 c=inside(M,39,54.34)&inside(mod(M-S),263,277)&inside(mod(M+S),172.3,187.7)
 z=seed[c];m=Family('table',z,geometry_only=True);mid=m.midnight(eps)
 a=mid-margin/1440;b=mid+margin/1440
 ok=(m.geometry(eps,a,horizon_only=True)<=0)&(m.geometry(eps,b,horizon_only=True)>=0)
 z=z[ok];m=Family('table',z,geometry_only=True);a=a[ok];b=b[ok];mid=mid[ok]
 for _ in range(30):
  x=(a+b)/2;good=m.geometry(eps,x,horizon_only=True)>=0;b=np.where(good,x,b);a=np.where(good,a,x)
 t=(a+b)/2;g=m.geometry(eps,t)
 ok=inside(g['Moon'],40,53+1/3)&inside(g['elong'],264,276)&inside(g['asc'],30,60)&inside(g['yoga'],173+1/3,186+2/3)
 return np.column_stack((z[ok],t[ok],mid[ok],np.full(sum(ok),eps))),int(sum(c))
def age(q,mode):
 # Completed ages vs running ordinal years. Keep both separate.
 ages=[16,15,14] if mode=='completed' else [15,14,13]
 for i,a in zip((1,4,5),ages):
  q.interval(i,7,a*366,(a+1)*SY) if mode=='completed' else q.interval(i,7,a*366,(a+1)*SY)
 for i in range(1,5):q.add(i+1,i,0,True)
def find(task):
 row,source=task;s,sg,d=map(int,row[:3]);k,mid,eps=map(float,row[3:6]);m=FreePhase('table',sg,d,s,eps);ct=C();out=[]
 limb_resid=None
 kt=m.months(k)
 if not kt:return ct, out
 ct['K_month']+=1
 # All eligible weekday-compatible B days; no fixed lunation or nodal sign.
 bd=np.arange(-740,0,dtype=float);bd=bd[bd.astype(int)%7==6]
 ph=m.ph(bd+.5);bd=bd[inside(ph,58,74)]
 if not len(bd):return ct,out
 l,h=m.middle_window(bd);B=np.linspace(l,h,17).T.ravel();state=m.lunar_state(B)
 ix=np.flatnonzero(inside(state['phase'],60,72)&inside(state['lagna'],180,210))
 ct['B_time_points']+=len(ix)
 if not len(ix):return ct,out
 hd=np.arange(0,741,dtype=float);he=m.ph(hd+.5);hm=m.lum(hd+.5,'Moon')
 hd=hd[inside(hm,119.3,134)&(inside(he,143.3,156.7)|inside(he,323.3,336.7))]
 H=m.solar_event(hd,True);he=m.ph(H);hm=m.lum(H,'Moon');j=m.pl(H,'Jupiter')
 Hs={p:H[inside(hm,120,133+1/3)&inside(he,*r)&inside(j,120,150)] for p,r in enumerate(((144,156),(324,336)))}
 if not any(map(len,Hs.values())):return ct,out
 ct['H_noon']+=1
 yd=np.arange(-740,0,dtype=float);yd=yd[inside(m.lum(yd+.5,'Moon'),226,240.7)]
 Y=m.solar_event(yd,True);Y=Y[inside(m.lum(Y,'Moon'),226+2/3,240)]
 # Arjuna's daytime and both Phalgunis, with conditional Phalguna month label.
 # Existing a_cells provides exact daylight/moon/month intervals.
 pre=[]
 for i in ix:
  b=float(B[i]);bt=set(m.months(b))&set(kt)
  for typ in bt:
   for b0,b1,bi in VW[typ][0]:
    for k0,k1,ki in VW[typ][1]:
     kl=max(k0,b0+k-b);kh=min(k1,b1+k-b)
     if kl>=kh:continue
     ct['BK_vj']+=1
     for p,hs in Hs.items():
      for hh in hs:
       hh=float(hh)
       if not k<hh<b+740:continue
       for h0,h1 in V.bhwins(kl+hh-k,kh+hh-k,p):
        aa=max(kl,h0-hh+k);bb=min(kh,h1-hh+k)
        if aa>=bb:continue
        for y in Y[(Y<b)&(Y>hh-740)]:
         y=float(y)
         for y0,y1 in V.starwins(aa+y-k,bb+y-k,226+2/3,240):
          lo=max(aa,y0-y+k);hi=min(bb,y1-y+k)
          if lo>=hi:continue
          for mode in ['completed','running']:
           q=DBM()
           for idx,T in ((1,y),(2,b),(3,k),(4,hh)):q.interval(0,idx,T,T,False,False)
           q.interval(0,5,hh,y+1100,True,True)
           for idx,win in ((1,(y0,y1)),(2,(b0,b1)),(3,(k0,k1)),(4,(h0,h1))):q.interval(6,idx,*win)
           age(q,mode)
           if close(q,ct):pre.append((typ,p,q,mode,bi,ki,bool(inside(state['moon'][i],186+2/3,200))))
 ct['pre']+=len(pre)
 if not pre:return ct,out
 alo=min(q.bounds(0,5)[0] for _,_,q,*_ in pre);ahi=max(q.bounds(0,5)[1] for _,_,q,*_ in pre)
 A=a_cells(m,alo,ahi,{r[0] for r in pre},ct)
 # OPT-02: batch only deterministic SS chart calculations. Preserve exact five-
 # time bit patterns, the original witness order, and per-witness VJ/DBM gates.
 # Bound the working set per task; no cross-seed/global or approximate cache.
 pending=[]
 def flush_witnesses():
  nonlocal limb_resid
  if not pending:return
  unique={};times=[];indices=[]
  for x,*_ in pending:
   ts=x[1:6];key=ts.tobytes()
   j=unique.get(key)
   if j is None:
    j=len(times);unique[key]=j;times.append(ts)
   indices.append(j)
  batch=np.stack(times)
  ss_batch=m.state(batch);venus=m.graha(batch,'Venus')
  for (x,tier,a_bounds,typ,p,mode,sv),j in zip(pending,indices):
   ts=x[1:6];v=ts-x[6];ss={name:values[j] for name,values in ss_batch.items()}
   vs=V.lon(v,V.S);vm=V.lon(v,V.M);ve=mod(vm-vs)
   # independent forward validation, exact angles and birth order.
   if not (np.all(np.diff(ts)>0) and inside(ss['moon'][0],226+2/3,240) and inside(ss['phase'][1],60,72) and inside(ss['lagna'][1],180,210) and inside(ss['moon'][2],40,53+1/3) and inside(ss['phase'][2],264,276) and inside(ss['yoga'][2],173+1/3,186+2/3) and inside(ss['lagna'][2],30,60) and inside(ss['moon'][3],120,133+1/3) and inside(ss['Jupiter'][3],120,150) and inside(ss['moon'][4],133+1/3,160) and inside(ve[1],60,72) and inside(ve[2],264,276) and inside(vm[2],40,53+1/3) and inside(vm[0],226+2/3,240) and inside(vm[3],120,133+1/3) and inside(vm[4],133+1/3,160)):ct['validation_failed']+=1;continue
   bd=int(np.floor(ts[1]));gap=-1-bd
   if gap%7:raise AssertionError('weekday mismatch')
   if limb_resid is None:
    limb_resid=float(m.hclock(k,'limb'))
    if abs(limb_resid)>ROOT_DEG_TOL:raise AssertionError('root mismatch')
   # state(ts) already computed these seven independent grahas. Reuse the
   # exact same arrays, rather than calculating each epicycle twice.
   planets={g:ss[{'Sun':'sun','Moon':'moon','Rahu':'node'}.get(g,g)]
            for g in ('Sun','Moon','Mercury','Mars','Jupiter','Saturn','Rahu')}
   planets['Venus']=venus[j]
   planets['Ketu']=mod(ss['node']+180)
   r=dict(source=source,seed=[s,sg,d],weekday=m.weekday(),epsilon=eps,mode=mode,tier=tier,month=typ,paksha=p,svati=sv and bool(inside(vm[1],186+2/3,200)),gap_sunrises=gap,midnight_delta_min=(k-mid)*1440,limb_resid_deg=limb_resid,relative=(ts-ts[0]).tolist(),local=ts.tolist(),A_bounds_relative=[u-ts[0] for u in a_bounds],arrival_ages=((x[7]-ts[[0,3,4]])/366).tolist(),VJ_origin=float(x[6]),SS={kk:np.asarray(vv).tolist() for kk,vv in ss.items()},VJ=dict(Sun=vs.tolist(),Moon=vm.tolist(),elong=ve.tolist()),grahas={g:np.asarray(planets[g]).tolist() for g in ('Sun','Moon','Mercury','Venus','Mars','Jupiter','Saturn','Rahu','Ketu')})
   out.append(r);ct[tier]+=1
  pending.clear()
 for typ,p,q0,mode,bi,ki,sv in pre:
  v0,v1,*_=q0.bounds(6,5)
  for a0,a1 in V.arwins(v0,v1,typ):
   for al,ah in A.get(typ,[]):
    q=q0.copy();q.interval(0,5,al,ah);q.interval(6,5,a0,a1)
    if not close(q,ct):continue
    ct['cells']+=1
    # annual calendar-year conditions as sensitivity, not literal interval.
    qs=[('order_and_ages',q)]
    qs.extend(('nominal_years',z) for z in nominal(m,q,q.bounds(0,1)[0],q.bounds(0,4)[0],ct))
    for tier,z in qs:
     x=z.witness()
     if x is None:continue
     pending.append((x,tier,z.bounds(0,5)[:2],typ,p,mode,sv))
     if len(pending)>=128:flush_witnesses()
 flush_witnesses()
 # avoid repeated time samples obscuring distinctly feasible branches.
 return ct,out
def main():
 rng=np.random.default_rng(74187);N=2000000
 seeds=np.column_stack((rng.integers(0,1000,N),rng.choice([-1,1],N),rng.integers(0,D,N)))
 # Existing weekday origin explicitly retained. Not an absolute date clue.
 seeds=seeds[(BASE+seeds[:,2]+seeds[:,0]*(D%7)-1)%7==3]
 k,c=k_candidates(seeds);log.info('independent sample %d; reference Wednesday %d; K envelope %d; K geometric candidates %d',N,len(seeds),c,len(k))
 # Old reference seed is a regression only, no preference for its 371 gap.
 ar=np.load(P/'angular_seeds_table.npy');ar=ar[(BASE+ar[:,2]+ar[:,0]*(D%7)-1)%7==3]
 rng.shuffle(ar)
 ka,ca=k_candidates(ar[:10000]);log.info('archive regression sample %d; K envelope %d; candidates %d',min(len(ar),10000),ca,len(ka))
 known=np.array([[391,-1,42692305]],dtype=np.int64);kb,_=k_candidates(known)
 tasks=[(r,'independent') for r in k]+[(r,'regression') for r in kb]+[(r,'archive_sample') for r in ka[:250]]
 totals=C();reports={};nresults=0
 with gzip.open(P/'constraint_rerun_witnesses.jsonl.gz','wt',compresslevel=3) as stream, ProcessPoolExecutor(max_workers=6) as ex:
  for i,(ct,rs) in enumerate(ex.map(find,tasks,chunksize=3),1):
   totals.update(ct);nresults+=len(rs)
   for r in rs:
    stream.write(json.dumps(r,separators=(',',':'))+'\n')
    key=(r['source'],tuple(r['seed']),r['tier'],r['mode'],r['month'],r['paksha'],r['gap_sunrises'],r['svati'])
    if key not in reports:
     reports[key]={'count':0,'min':r['relative'][:],'max':r['relative'][:],'example':r}
    a=reports[key];a['count']+=1
    a['min']=np.minimum(a['min'],r['relative']).tolist();a['max']=np.maximum(a['max'],r['relative']).tolist()
    if abs(r['midnight_delta_min'])<abs(a['example']['midnight_delta_min']):a['example']=r
   if i%20==0 or i==len(tasks):log.info('processed %d/%d counters %s, witnesses %d, groups %d',i,len(tasks),dict(totals),nresults,len(reports))
 log.info('complete; %s',dict(totals))
 out={'scope':'sample, not exhaustive; fixed native epsilon; no dated calendar', 'counts':dict(totals),'tasks':len(tasks),'independent_seeds':N,'reference_wednesday':len(seeds),'independent_K_candidates':len(k),'archive_K_candidates':len(ka),'witness_count':nresults,'groups':list(reports.values())}
 (P/'constraint_rerun_results.json').write_text(json.dumps(out,indent=2))

if __name__=='__main__':main()
