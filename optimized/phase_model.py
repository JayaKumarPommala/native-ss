"""Local coordinates on the archived epoch-free SS family. No calendrical year.
Integer base-day phase and slow apsidal index; t in days relative to base day.
Mean integer residues calculated exactly before converting to float.
"""
from native_model import *
from dataclasses import dataclass
from fractions import Fraction
# Retain phase origin of archived balarama_test.py. This is not the dated Kali model.
FAMILY_AP0={k:360*((v*1953720000)%4320000000)/4320000000 for k,v in AC.items()};FAMILY_AP0['Moon']=270.
BASE=int(Fraction(1953720000,4320000)*D)
SY=D/REV['Sun']; MAX=17*SY-14*366; MAXH=17*SY-15*366
@dataclass(frozen=True)
class PhaseModel(Native):
    anchor:object=0
    slow:int=0
    def __post_init__(self):
        super().__post_init__()
        if not 0<=self.slow<1000:raise ValueError('slow phase outside [0,1000)')
    def mean(self,t,k):
        d=np.asarray(self.anchor,np.int64)%D
        return mod(360.*((d*REV[k])%D)/D+np.asarray(t)*RATE[k]+(180 if k=='Rahu' else 0))
    def ap(self,t,k):
        d=np.asarray(self.anchor,np.int64)%D
        if k=='Moon':return mod(FAMILY_AP0[k]+360.*((d*REV['MoonA'])%D)/D+np.asarray(t)*RATE['MoonA'])
        denom=1000*D; full=(d+D*self.slow)*AC[k]
        return mod(FAMILY_AP0[k]+360.*(full%denom)/denom+np.asarray(t)*(360*AC[k]/denom))
    def ayana(self,t):
        d=np.asarray(self.anchor,np.int64)%D
        return self.sign*.3*np.rad2deg(np.arcsin(np.sin(np.deg2rad(mod(360.*((d*600)%D)/D+np.asarray(t)*(600*360/D))))))
    def month_at(self,t,typ,arjuna=False):
        if typ==2:return bool(inside(self.lum(t,'Sun'),*( (300,330) if arjuna else (120,150))))
        p=float(self.ph(t));forward=(typ==1 or p<180)
        fm=self.lum(self.phase_event(t,180,forward,strict=(typ==1 and abs(p-180)<1e-10)),'Moon')
        return bool(inside(fm, *((133+1/3,173+1/3) if arjuna else (306+2/3,346+2/3))))
    def solar_event(self,d,noon=False):
        anchor=np.asarray(d,dtype=float)+(.5 if noon else 0);t=anchor.copy()
        for _ in range(5):
            a=self.ayana(t);ra,_=self.radec(self.lum(t,'Sun'),a)
            t=anchor+wrap(ra-self.mean(t,'Sun')-a-DLON)/360
        if np.any(abs(self.solar_residual(t,noon))>ROOT_DEG_TOL):return super().solar_event(d,noon)
        return t
    def rise_window(self,mid,kind,tol=48):
        mid=np.asarray(mid,float);a=mid-tol/1440;b=mid+tol/1440;ha=self.hclock(a,kind);hb=self.hclock(b,kind);valid=(ha<=0)&(hb>=0)&np.isfinite(ha)&np.isfinite(hb)
        out=np.full(mid.shape,np.nan);res=np.full(mid.shape,np.nan);lo=a[valid];hi=b[valid]
        if len(lo):
            mm=PhaseModel(self.numerics,self.sign,np.asarray(self.anchor)[valid],self.slow)
            for _ in range(30):
                x=(lo+hi)/2;ok=mm.hclock(x,kind)>=0;hi=np.where(ok,x,hi);lo=np.where(ok,lo,x)
            t=(lo+hi)/2;r=mm.hclock(t,kind)
            if np.any(abs(r)>ROOT_DEG_TOL) or np.any(mm.hclock(t+1e-5,kind)<=mm.hclock(t-1e-5,kind)):raise ArithmeticError("invalid lunar rising root")
            out[valid]=t;res[valid]=r
        return out,res,ha,hb
    def weekday(self):return (BASE+int(self.anchor)+self.slow*(D%7)-1)%7
    def phase_event(self,t,target,forward=True,strict=False):
        # Sun-Moon phase strictly increases. Guard the fast fixed-point estimate with
        # direction, bracket and residual. Fall back to the audited bracket search.
        p=float(self.ph(t));delta=float(mod(target-p) if forward else mod(p-target))
        if delta<1e-10 or 360-delta<1e-10:
            if not strict:return float(t)
            delta=360.
        x=t+(delta if forward else -delta)/(RATE['Moon']-RATE['Sun'])
        for _ in range(12):x+=float(wrap(target-self.ph(x)))/(RATE['Moon']-RATE['Sun'])
        if abs(float(wrap(self.ph(x)-target)))<=ROOT_DEG_TOL and 0< (x-t if forward else t-x)<34:
            return x
        return super().phase_event(t,target,forward,strict)
