"""Epoch-free inversion of variable obliquity at solar lower culmination.
Preserves V3 phase-family seed origin, using V4 true graha kernel.
No Julian conversion, historical year, modern ephemeris or bīja.
"""
import json,csv,logging,time
from pathlib import Path
from fractions import Fraction as F
from collections import Counter
import numpy as np
import pyarrow.parquet as pq
from native_model import *
P=Path(__file__).resolve().parent
V3=P.parent/'Birth_Chronology_Epoch_Free_V3'
logging.basicConfig(level=logging.INFO,format='%(asctime)s %(message)s',handlers=[logging.StreamHandler(),logging.FileHandler(P/'inverse.log',mode='a')])
log=logging.getLogger('inverse')
# Same inherited undated phase family as V3, not the dated Kali phase origin.
FAMILY_AP0={k:float((360*F(1953720000*v,4320000000))%360) for k,v in AC.items()}
FAMILY_AP0['Moon']=270.
DEG=np.pi/180;SR=np.sin(PHI);CR=np.cos(PHI)
KINDS=('geo','center','limb')
GRAHAS=('Sun','Moon','Mercury','Venus','Mars','Jupiter','Saturn','Rahu','Ketu')
class Family(Native):
    def __init__(self,numerics,seeds,geometry_only=False):
        super().__init__(numerics,1)
        z=np.asarray(seeds,dtype=np.int64).reshape(-1,3)
        object.__setattr__(self,'seeds',z)
        object.__setattr__(self,'slow',z[:,0])
        object.__setattr__(self,'sg',z[:,1])
        object.__setattr__(self,'anchor',z[:,2]%D)
        object.__setattr__(self,'base', {k:360.*((self.anchor*v)%D)/D+(180 if k=='Rahu' else 0) for k,v in REV.items() if not geometry_only or k in ('Sun','Moon','MoonA','Rahu')})
        object.__setattr__(self,'aps',{k:mod(FAMILY_AP0[k]+360.*(((self.anchor+D*self.slow)*v)%(1000*D))/(1000*D)) for k,v in AC.items() if not geometry_only or k=='Sun'})
        object.__setattr__(self,'lunar_ap',mod(FAMILY_AP0['Moon']+self.base['MoonA']))
        object.__setattr__(self,'ay0',360.*((self.anchor*600)%D)/D)
    def mean(self,t,k):return mod(self.base[k]+np.asarray(t)*RATE[k])
    def ap(self,t,k):
        return mod(self.lunar_ap+np.asarray(t)*RATE['MoonA']) if k=='Moon' else mod(self.aps[k]+np.asarray(t)*360*AC[k]/(1000*D))
    def ayana(self,t):
        a=mod(self.ay0+np.asarray(t)*600*360/D)
        return self.sg*.3*np.where(a<=90,a,np.where(a<=270,180-a,a-360))
    def theta(self,t):return mod(self.mean(t,'Sun')+self.ayana(t)+180+360*np.asarray(t)+DLON)
    def midnight(self,eps):
        e=np.asarray(eps)*DEG;t=np.zeros(len(self.anchor))
        for _ in range(7):
            a=self.ayana(t);ls=(self.lum(t,'Sun')+a)*DEG
            ra=np.arctan2(np.sin(ls)*np.cos(e),np.cos(ls))/DEG
            t=wrap(ra-self.mean(t,'Sun')-a-DLON)/360
        return t
    def geometry(self,eps,t=None,horizon_only=False):
        e=np.asarray(eps)*DEG
        if t is None:t=self.midnight(eps)
        a=self.ayana(t);S=self.lum(t,'Sun');M=self.lum(t,'Moon');R=self.mean(t,'Rahu')
        ls=(S+a)*DEG;lm=(M+a)*DEG
        # Native latitude law used in V3. This is model-generated, not an observed lunar latitude.
        beta=4.5*self.sine(M-R);b=beta*DEG
        th=self.theta(t)*DEG
        x=np.cos(b)*np.cos(lm);y=np.cos(b)*np.sin(lm)*np.cos(e)-np.sin(b)*np.sin(e);z=np.cos(b)*np.sin(lm)*np.sin(e)+np.sin(b)*np.cos(e)
        sh=np.clip(SR*z+CR*(x*np.cos(th)+y*np.sin(th)),-1,1)
        h=np.arcsin(sh)
        v=wrap(self.lum(t+.001,'Moon')-self.lum(t-.001,'Moon'))/.002/RATE['Moon']
        par=np.sqrt(10)*1600/324000*v
        top=np.arctan2(sh-par,np.cos(h))
        limb=top+np.arcsin(np.clip(np.pi*480/324000*v,-1,1))
        if horizon_only:return limb/DEG
        ra=np.arctan2(np.sin(ls)*np.cos(e),np.cos(ls))
        X=CR*np.cos(th);Y=CR*np.sin(th)*np.cos(e)+SR*np.sin(e)
        asc=mod(np.arctan2(X,-Y)/DEG-a)
        # residual apparent midnight, horizon residuals in degrees
        return dict(t=t,Sun=S,Moon=M,Rahu=R,beta=beta,ayana=a,elong=mod(M-S),yoga=mod(M+S),asc=asc,midres=wrap(th/DEG-ra/DEG-180),geo=h/DEG,center=top/DEG,limb=limb/DEG)
def seedset(p,n):
    a=np.load(p/f'runs/events_{n}.npy')
    allseed=np.unique(a[:,:3].astype(np.int64),axis=0)
    # The strong tier records are the complete original 5-person strict Svati pool.
    q=pq.read_table(p/f'final_{n}/cells_{n}.parquet',columns=['slow','ayana_sign','base_day_phase','tier','svati'])
    arr=np.column_stack([q[k].to_numpy() for k in ('slow','ayana_sign','base_day_phase')])
    strong=set(map(tuple,np.unique(arr[(q['tier'].to_numpy()==3)&(q['svati'].to_numpy()==1)],axis=0)))
    return allseed,strong
def gates(g):
    return inside(g['Moon'],40,53+1/3)&inside(g['elong'],264,276)&inside(g['asc'],30,60)
def heights(m,e):
    g=m.geometry(e);return np.stack([g[k] for k in KINDS],axis=1)
def scan(n,seeds,strong):
    log.info('%s %d stored seeds, %d strict 5-person seeds',n,len(seeds),len(strong))
    # Coarse sign-change screen over the full geometric 0–90 degree domain,
    # endpoint 90 excluded due to degenerate equatorial geometry.
    # Each root is refined with self-consistent changing solar midnight.
    rows=[];grid=np.r_[np.arange(0,90,.5),89.99999]
    for start in range(0,len(seeds),8192):
      z=seeds[start:start+8192];m=Family(n,z);last=heights(m,grid[0]);brackets=[]
      for l,h in zip(grid[:-1],grid[1:]):
        now=heights(m,h)
        ii,kk=np.where((last*now<=0)&(last!=now))
        if len(ii):brackets.append((ii,kk,np.full(len(ii),l),np.full(len(ii),h),last[ii,kk]))
        last=now
      if brackets:
        ii,kk,lo,hi,fl=[np.concatenate([r[i] for r in brackets]) for i in range(5)]
        mm=Family(n,z[ii]);idx=np.arange(len(ii))
        for _ in range(36):
            e=(lo+hi)/2;f=heights(mm,e)[idx,kk];side=(f*fl>0)
            lo=np.where(side,e,lo);fl=np.where(side,f,fl);hi=np.where(side,hi,e)
        e=(lo+hi)/2;g=mm.geometry(e);f=np.stack([g[k] for k in KINDS],axis=1)[idx,kk]
        # Genuine rising root, not setting. Evaluate physically propagated state on both sides.
        dt=1/1440
        plus=mm.geometry(e,g['t']+dt);minus=mm.geometry(e,g['t']-dt)
        slopes=(np.stack([plus[k] for k in KINDS],axis=1)-np.stack([minus[k] for k in KINDS],axis=1))[idx,kk]/2
        ok=gates(g)&(slopes>0)&(abs(f)<1e-7)&(abs(g['midres'])<1e-7)
        for i in range(len(ii)):
            key=tuple(map(int,z[ii[i]]))
            row=dict(numerics=n,slow=key[0],sign=key[1],phase_day=key[2],strict_seed=key in strong,kind=KINDS[kk[i]],epsilon=float(e[i]),residual=float(f[i]),slope_deg_min=float(slopes[i]),passes=bool(ok[i]),harshana=bool(173+1/3<=g['yoga'][i]<186+2/3),**{k:float(v[i]) for k,v in g.items()})
            rows.append(row)
      log.info('%s processed %d/%d seeds, roots %d',n,min(start+8192,len(seeds)),len(seeds),len(rows))
    return rows
def lagadha():
    # Exact fractional-day intervals in a 5-year mean yuga. Origin free.
    s0=F(880,3);s=F(60,61);m=F(804,61);e=m-s
    out=[]
    for k in range(62):
      l=(360*k+264)/e;h=(360*k+276)/e
      for j in range(68):
        a=max(l,(360*j+40-s0)/m,F(0));b=min(h,(360*j+F(160,3)-s0)/m,F(1830))
        if a>=b:continue
        for x in range(75):
          c=max(a,(360*x+F(520,3)-2*s0)/(s+m));d=min(b,(360*x+F(560,3)-2*s0)/(s+m))
          if c<d:out.append({'lunation':k+1,'start_day':float(c),'end_day':float(d),'exact_start':str(c),'exact_end':str(d),'Sun_start':float((s0+s*c)%360),'Moon_start':float((s0+m*c)%360),'elong_start':float(e*c%360),'Sun_end':float((s0+s*d)%360),'Moon_end':float((s0+m*d)%360),'elong_end':float(e*d%360)})
    return out
def wc(name,rows):
    with (P/name).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(dict.fromkeys(k for r in rows for k in r)));w.writeheader();w.writerows(rows)
def main():
    allrows=[];stats=[];examples=[]
    for n in ('table','smooth'):
        seeds,strong=seedset(V3,n)
        rows=scan(n,seeds,strong);allrows.extend(rows)
        for scope in ('all','strict'):
          for kind in KINDS:
            a=[r for r in rows if r['passes'] and r['kind']==kind and (scope=='all' or r['strict_seed'])]
            for b in (a,[r for r in a if 22<=r['epsilon']<=25]):
                rec=dict(numerics=n,scope=scope,kind=kind,band='all' if b is a else '22-25',seed_count=len(seeds) if scope=='all' else len(strong),roots=len(b),distinct_seeds=len({(r['slow'],r['sign'],r['phase_day']) for r in b}),minimum=min((r['epsilon'] for r in b),default=None),maximum=max((r['epsilon'] for r in b),default=None))
                stats.append(rec);log.info('%s',rec)
                if b:
                    # closest to classical rule only as sensitivity diagnostic, never used to solve or select a year
                    q=min(b,key=lambda r:abs(r['epsilon']-EPS/DEG));examples.append(q)
    # Retain full model-generated Navagraha positions for every feasible root,
    # recomputed at its own midpoint and independent epsilon; no fixed star observation.
    for n in ('table','smooth'):
        rr=[r for r in allrows if r['passes'] and r['numerics']==n]
        if rr:
            m=Family(n,[[r['slow'],r['sign'],r['phase_day']] for r in rr]);t=np.array([r['t'] for r in rr])
            for k in GRAHAS:
                vv=m.graha(t,k)
                for r,v in zip(rr,vv):r[k]=float(v)
    wc('roots.csv',allrows);wc('summary.csv',stats);wc('lagadha_intervals.csv',lagadha())
    (P/'results.json').write_text(json.dumps(dict(stats=stats,examples=examples,lagadha=lagadha()),indent=2))
if __name__=='__main__':main()
