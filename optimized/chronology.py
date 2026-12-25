"""Complete interval-cell enumeration on phase seeds, with no early-exit witness logic."""
from variable_phase import *
from dbm import DBM,TOL
import vj as V
from audit_scan import roots_for_boundary,stats_init,B_KEYS,flags
from solver_guards import angle_crossings
from collections import Counter,defaultdict
from scipy.optimize import brentq
import logging
LOG=logging.getLogger('chronology')
# All relative coordinates in local day of K reference; 0=reference day, 1 Y,2 B,3 K,4 H,5 A,6 VJ origin,7 arrival,8 death.
# Legacy five-year Lagadha origin: B in [0,1830) gives one cycle representative.
def vwindows(typ):
 bb=[];kk=[]
 for a,b,k in V.phases(0,1830,60,72):
  if typ!=2 and not V.month(k,typ,False,0):continue
  for l,h in (([(a,b)]) if typ!=2 else V.solwin(a,b,120,150)):bb.append((l,h,k))
 for a,b,k in V.phases(0,1830+MAX,264,276):
  for l,h in V.starwins(a,b,40,53+1/3):
   if typ!=2 and not V.month(k,typ,True,0):continue
   for x,y in ([(l,h)] if typ!=2 else V.solwin(l,h,120,150)):
    z0=2*V.S0+(V.S+V.M)*x;z1=2*V.S0+(V.S+V.M)*y
    for n in range(int(z0//360)-1,int(z1//360)+2):
     p,q=V.intersect(x,y,(360*n+173+1/3-2*V.S0)/(V.S+V.M),(360*n+186+2/3-2*V.S0)/(V.S+V.M))
     if p<q:kk.append((p,q,k))
 return bb,kk
VW=[vwindows(i) for i in range(3)]

def close(q,stats):
 status=q.close();stats['DBM_calls']+=1
 if status!=1:stats['DBM_strict_cycle' if status==-1 else 'DBM_negative_cycle']+=1;return False
 return True

def b_cells(m,step,stats):
 lo,hi=map(float,m.middle_window(-372.));n=int(np.ceil((hi-lo)*1440/step))+1;g=np.linspace(lo,hi,n);st=m.state(g);cuts=[lo,hi];s=stats_init()
 for key,bounds in B_KEYS.items():
  for edge in bounds:cuts.extend(roots_for_boundary(m,key,edge,g,np.asarray(st[key]),s))
 clean=[]
 for t in sorted(cuts):
  if not clean or t-clean[-1]>1e-9:clean.append(t)
 stats['B_root_count']+=s['roots'];stats['B_extrema']+=s['extrema_checked'];stats['B_partitions']+=1;stats['B_cells_examined']+=2*len(clean)-1
 stats['B_max_root_error_nano_deg']=max(stats['B_max_root_error_nano_deg'],int(np.ceil(s['max_root_error']*1e9)))
 # Intervals open at split points; evaluate each exact boundary separately.
 # Merge adjacent atoms with same combo, Svati and month membership if endpoint passes.
 t=np.array([v for a,b in zip(clean,clean[1:]) for v in (a,(a+b)/2)]+[clean[-1]])
 st=m.state(t);p=inside(st['phase'],60,72)&inside(st['node'],30,60)&inside(st['lagna'],180,210)
 ff=np.stack([inside(st[k],*r) for k,r in zip(NAMES,RANGES)],axis=-1);ix=np.flatnonzero(p&(ff.sum(axis=1)==3));states={}
 for i in ix:
  i=int(i);c=combos(ff[i]);assert len(c)==1
  sv=bool(inside(st['moon'][i],186+2/3,200));months=m.months(float(t[i]));
  if not months:continue
  states[i]=(c[0],sv,months)
 cells=[]
 for i,label in states.items():
  if i%2:
   a,b=clean[i//2:i//2+2];lop=states.get(i-1)!=label;hop=states.get(i+1)!=label;cells.append([a,b,lop,hop,*label]);
  elif states.get(i-1)!=label and states.get(i+1)!=label:cells.append([t[i],t[i],False,False,*label])
 # Merge adjacent equivalent cells when at least one includes the shared endpoint.
 cells.sort(key=lambda x:(x[0],x[1]));out=[]
 for z in cells:
  if out and abs(out[-1][1]-z[0])<1e-9 and out[-1][4:]==z[4:] and not(out[-1][3] and z[2]):out[-1][1]=z[1];out[-1][3]=z[3]
  else:out.append(z)
 stats['B_feasible_cells']+=len(out);return out

def mono_band(m,fun,lo,hi,l,h,stats,step=.5):
 # All cuts of monotone moving angle at endpoints l/h; unwrap and root-refine at crossing.
 grid=np.linspace(lo,hi,max(2,int(np.ceil((hi-lo)/step))+1));val=fun(grid);un=np.rad2deg(np.unwrap(np.deg2rad(val)));cuts=[lo,hi]
 if np.any(np.diff(un)<-1e-7):raise ArithmeticError('expected increasing angular field')
 for target in (l,h):
  for n in range(int(np.ceil((un[0]-target)/360)),int(np.floor((un[-1]-target)/360))+1):
   x=target+360*n;i=int(np.searchsorted(un,x,side='left'));j=max(0,i-1);i=min(i,len(grid)-1)
   if i==j:r=grid[i]
   else:r=brentq(lambda t:float(wrap(fun(t)-target)),grid[j],grid[i],xtol=2e-11,rtol=9e-16)
   err=abs(float(wrap(fun(r)-target)))
   if err>ROOT_DEG_TOL:raise ArithmeticError(f'angular root residual {err}')
   stats['monotonic_roots']+=1;stats['max_angular_nano_deg']=max(stats['max_angular_nano_deg'],int(np.ceil(err*1e9)));cuts.append(float(r))
 cuts=sorted(set(cuts));return [(a,b) for a,b in zip(cuts,cuts[1:]) if b>a and bool(inside(fun((a+b)/2),l,h))]

def daylight(m,days):
 no=m.solar_event(np.asarray(days,dtype=float),True);rs=[]
 for side in (-1,1):
  lo=no-.36 if side<0 else no.copy();hi=no.copy() if side<0 else no+.36
  def resid(t):
   hr,_,dl,_=m.loc(t);return hr-12-side*dl/2
  # +/-0.36d brackets dawn/dusk for Mathura.
  if np.any(resid(lo)>0) or np.any(resid(hi)<0):raise ArithmeticError('daylight bracket failed')
  for _ in range(32):
   mid=(lo+hi)/2;z=resid(mid)>=0;hi=np.where(z,mid,hi);lo=np.where(z,lo,mid)
  t=(lo+hi)/2
  if np.any(abs(resid(t))>2e-7):raise ArithmeticError('daylight residual failed')
  rs.append(t)
 return rs

def a_cells(m,lo,hi,typs,stats):
 moon=lambda t:m.lum(t,'Moon');stars=mono_band(m,moon,lo,hi,133+1/3,160,stats)
 out=defaultdict(list)
 if not stars:return out
 # OPT-02: solve all distinct civil-day dawn/dusk brackets in one vector call.
 # Daylight uses the original 32 bisections and residual checks independently
 # per day. Keep each lunar cell's original day grid, order and intersection.
 days=[np.arange(np.floor(a)-1,np.ceil(b)+1) for a,b in stars]
 all_days=np.unique(np.concatenate(days));all_dawn,all_dusk=daylight(m,all_days)
 for (a,b),d in zip(stars,days):
  # daylight exact; lunar naming switches at new Moon (amanta) / full Moon (purnimanta).
  ii=np.searchsorted(all_days,d);dawn=all_dawn[ii];dusk=all_dusk[ii]
  for typ in typs:
   if typ==2:
    bands=mono_band(m,lambda t:m.lum(t,'Sun'),a,b,300,330,stats)
   else:
    cuts=[a,b];target=0 if typ==0 else 180
    event=m.phase_event(a,target,True)
    if a+1e-9<event<b-1e-9:cuts.append(event)
    cuts.sort();bands=[(l,h) for l,h in zip(cuts,cuts[1:]) if m.month_at((l+h)/2,typ,True)]
   for l,h in bands:
    for dl,dh in zip(dawn,dusk):
     x,y=max(l,dl),min(h,dh)
     if x<y:out[typ].append((float(x),float(y)))
 return out

def add_age(q):
 for i,a in ((1,16),(4,15),(5,14)):q.interval(i,7,a*366,(a+1)*SY,False,True)
 for i in range(1,5):q.add(i+1,i,0,True)

def nominal(m,q,Y,H,stats):
 # local year boundaries of SS (mean Sun 0), with no historical year labels
 cycle,rem=divmod(int(m.anchor)*REV['Sun'],D);y0=cycle+int(np.floor((rem+Y*REV['Sun'])/D));h0=cycle+int(np.floor((rem+H*REV['Sun'])/D))
 if h0!=y0+1:return
 qq=q.copy();qq.interval(0,5,((y0+2)*D-int(m.anchor)*REV['Sun'])/REV['Sun'],((y0+3)*D-int(m.anchor)*REV['Sun'])/REV['Sun'])
 if not close(qq,stats):return
 v0,v1,*_=qq.bounds(6,1)
 for n in range(int(v0//366)-1,int(v1//366)+2):
  z=qq.copy()
  for i,o in ((1,0),(4,1),(5,2)):z.interval(6,i,(n+o)*366,(n+o+1)*366)
  if close(z,stats):yield z

def spring(m,q,stats):
 a,b,*_=q.bounds(0,7);a-=17;b-=16
 if a>=b:return
 windows=mono_band(m,lambda t:mod(m.lum(t,'Sun')+m.ayana(t)-330),a,b,0,60,stats,step=1.)
 v0,v1,*_=q.bounds(6,7);v0-=17;v1-=16
 for l,h in windows:
  for n in range(int(v0//366)-1,int(v1//366)+2):
   z=DBM(9);z.q[:8,:8]=q.q;z.o[:8,:8]=q.o;z.interval(8,7,16,17,False,False);z.interval(0,8,l,h);z.interval(6,8,n*366+61,n*366+122)
   if close(z,stats):yield z

def exactA(m,q,stats):
 a,b,*_=q.bounds(0,5)
 # Bound is at most an ordinary daylight interval. Reject opposite-meridian wrap.
 roots=angle_crossings(lambda t:m.lum(t,'Moon'),a,b,146+2/3,step=.25,tol=ROOT_DEG_TOL)
 v0,v1,*_=q.bounds(6,5)
 for r in roots:
  for n in range(int((V.S0+V.M*v0-146-2/3)//360)-1,int((V.S0+V.M*v1-146-2/3)//360)+2):
   vx=(360*n+146+2/3-V.S0)/V.M
   if v0-TOL<=vx<=v1+TOL:
    z=q.copy();z.interval(0,5,r,r,False,False);z.interval(0,6,r-vx,r-vx,False,False)
    if close(z,stats):yield z
def enumerate_group(data):
    """Every B/K event, VJ window, Y-noon, H-noon, A daylight interval and tier.
    The returned cells preserve correlations through the full strict DBM.
    """
    numeric,records,step,eps=data;stats=Counter();outputs=[];events=[];y,sg,d=map(int,records[0,:3]);m=FreePhase(numeric,sg,d,y,eps)
    stats['groups']=1;stats['events']=len(records)
    # Search H/Y noons before costly B roots; necessary broad reference-midday boxes.
    # At Mathura |true noon - reference noon| < .026d. Moon displacement < .45°,
    # tithi change < .50°. Use .60° slack and verify all retained actual noons.
    Bmax=-371.4;hmax=Bmax+MAXH
    hd=np.arange(-1,np.ceil(hmax)+1,dtype=float);hm=m.lum(hd+.5,'Moon');he=m.ph(hd+.5)
    c=inside(hm,119.4,133+1/3+.6)&(inside(he,143.4,156.6)|inside(he,323.4,336.6));hd=hd[c]
    Ht=m.solar_event(hd,True);hm=m.lum(Ht,'Moon');he=m.ph(Ht)
    c=(Ht>-.06)&(Ht<hmax)&inside(hm,120,133+1/3);Ht=Ht[c];he=he[c];jp=m.pl(Ht,'Jupiter')
    H={p:Ht[inside(jp,120,150)&inside(he,*r)] for p,r in enumerate(((144,156),(324,336)))}
    if not any(len(v) for v in H.values()):return outputs,stats,[(key.tolist(),'NO_SS_H_NOON',0) for key in records]
    stats['H_group_pass']+=1
    yd=np.arange(np.floor(-MAXH)-1,np.ceil(Bmax)+1,dtype=float);ym=m.lum(yd+.5,'Moon')
    yd=yd[inside(ym,226+2/3-.6,240+.6)];Yt=m.solar_event(yd,True);Yt=Yt[(Yt>=-MAXH-.1)&(Yt<Bmax)&inside(m.lum(Yt,'Moon'),226+2/3,240)]
    if not len(Yt):return outputs,stats,[(key.tolist(),'NO_SS_Y_NOON',0) for key in records]
    year_rem=(int(m.anchor)*REV['Sun'])%D
    yyears=np.floor((year_rem+Yt*REV['Sun'])/D)
    if not any(np.any(yyears==int(np.floor((year_rem+h*REV['Sun'])/D))-1) for hs in H.values() for h in hs):
        return outputs,stats,[(key.tolist(),'NO_SS_NOMINAL_YEAR',0) for key in records]
    stats['SS_year_group_pass']+=1
    B=b_cells(m,step,stats)
    if not B:return outputs,stats,[(key.tolist(),'B_NO_FEASIBLE_CELL',0) for key in records]
    Bmax=max(b[1] for b in B);Bmin=min(b[0] for b in B);hmax=Bmax+MAXH;amax=Bmax+MAX
    # Temporarily construct every jointly feasible Y/H/B/K/VJ branch, before A intervals.
    pre=[]
    for rec in records:
      mode=int(rec[3]);K=float(rec[4]);kt=m.months(K);stats['K_month_pass']+=bool(kt)
      if not kt:continue
      for bl,bh,bopen,hopen,c,sssv,btypes in B:
       for typ in set(kt)&set(btypes):
        for b0,b1,bi in VW[typ][0]:
         for k0,k1,ki in VW[typ][1]:
          kl=max(k0,b0+K-bh);kh=min(k1,b1+K-bl)
          if kl>kh+TOL:continue
          stats['BK_VJ_window_pairs']+=1
          for p,Hs in H.items():
           for h in Hs:
            if not K<h<bh+MAXH:continue
            for h0,h1 in V.bhwins(kl+h-K-1e-7,kh+h-K+1e-7,p):
             aa=max(kl,h0-h+K);bb=min(kh,h1-h+K)
             if aa>bb+TOL:continue
             # Y gate from Appendix age difference 16 vs 15.
             for yy in Yt[(Yt>=h-MAXH)&(Yt<bh)]:
              year_rem=(int(m.anchor)*REV['Sun'])%D
              if int(np.floor((year_rem+float(h)*REV['Sun'])/D))!=int(np.floor((year_rem+float(yy)*REV['Sun'])/D))+1:continue
              for y0,y1 in V.starwins(aa+yy-K-1e-7,bb+yy-K+1e-7,226+2/3,240):
               lo=max(aa,y0-yy+K);hi=min(bb,y1-yy+K)
               if lo>hi+TOL:continue
               # Close partial constraints before scanning the A month intervals.
               # A coordinates initially broad but ordered after H and before max age span.
               q=DBM();q.interval(0,1,float(yy),float(yy),False,False);q.interval(0,2,bl,bh,bopen,hopen);q.interval(0,3,K,K,False,False)
               q.interval(0,4,float(h),float(h),False,False);q.interval(0,5,float(h),float(yy)+MAX,True,True)
               for idx,window in ((1,(y0,y1)),(2,(b0,b1)),(3,(k0,k1)),(4,(h0,h1))):q.interval(6,idx,*window)
               add_age(q)
               if close(q,stats):
                # Exact necessary nominal-year constraints before A enumeration.
                for z in nominal(m,q,float(yy),float(h),stats):pre.append((rec,c,typ,p,sssv,z,bi,ki))
    stats['partial_YHBK_cells']+=len(pre)
    if not pre:return outputs,stats,[(key.tolist(),'NO_NOMINAL_VJ_Y_H_CELL',0) for key in records]
    typs=set(z[2] for z in pre);alo=min(z[5].bounds(0,5)[0] for z in pre);ahi=max(z[5].bounds(0,5)[1] for z in pre)
    A=a_cells(m,alo,ahi,typs,stats)
    # Cache seasonal intervals and exact boundary roots by identical projected interval
    # per group; actual strict DBM closure still evaluated for every branch.
    counts=Counter()
    for rec,c,typ,p,sssv,q0,bi,ki in pre:
     mode=int(rec[3]);K=float(rec[4]);aa,ab,*_=q0.bounds(0,5);v0,v1,*_=q0.bounds(6,5)
     if not np.isfinite(v0) or not np.isfinite(v1):raise ArithmeticError('unbounded A phase')
     for a0,a1 in V.arwins(v0-1e-7,v1+1e-7,typ):
      for al,ah in A.get(typ,[]):
       if al>=ab or ah<=aa:continue
       q=q0.copy();q.interval(0,5,al,ah);q.interval(6,5,a0,a1)
       if not close(q,stats):continue
       stats['nominal_pre_Svati_cells']+=1;counts[mode]+=1
       # Optional Svati: impose independently in SS AND Lagadha.
       qs=[(0,q)]
       if sssv:
        vb0,vb1,*_=q.bounds(6,2)
        for l,h in V.starwins(vb0-1e-7,vb1+1e-7,186+2/3,200):
         z=q.copy();z.interval(6,2,l,h)
         if close(z,stats):qs.append((1,z))
       for sv,z in qs:
        # Store complete matrices with open flags, no single representative per seed.
        meta=(y,sg,d,mode,int(rec[11]),c,typ,p,sv,bi,ki,float(K),float(rec[5]),float(rec[4]-rec[5])*1440)
        outputs.append((meta,1,z.q,z.o));stats['nominal_cells']+=1
        for S in spring(m,z,stats):
         outputs.append((meta,2,S.q,S.o));stats['nominal_spring_cells']+=1
         for X in exactA(m,S,stats):
          outputs.append((meta,3,X.q,X.o));stats['exact_cells']+=1
    for rec in records:events.append((rec.tolist(),'COMPLETE' if counts[int(rec[3])] else 'NO_A_CELL',counts[int(rec[3])]))
    return outputs,stats,events
