from phase_model import *
from dataclasses import dataclass
@dataclass(frozen=True)
class FreePhase(PhaseModel):
    eps_deg:float=23.975181903708638
    def radec(self,s,a):
        e=np.deg2rad(self.eps_deg);l=np.deg2rad(s+a)
        return np.rad2deg(np.arctan2(np.sin(l)*np.cos(e),np.cos(l))),np.arcsin(np.clip(np.sin(l)*np.sin(e),-1,1))
    def loc(self,t,s=None):
        e=np.deg2rad(self.eps_deg)
        if s is None:s=self.lum(t,'Sun')
        a=self.ayana(t);ra,dec=self.radec(s,a);th=np.deg2rad(self.theta(t));ha=wrap(self.theta(t)-ra)
        hr=mod(180+ha)/15;X=np.cos(PHI)*np.cos(th);Y=np.cos(PHI)*np.sin(th)*np.cos(e)+np.sin(PHI)*np.sin(e)
        asc=mod(np.rad2deg(np.arctan2(X,-Y))-a)
        dl=2*np.rad2deg(np.arccos(np.clip(-np.tan(PHI)*np.tan(dec),-1,1)))/15
        return hr,asc,dl,a
    def hclock(self,t,kind):
        e=np.deg2rad(self.eps_deg);m=self.lum(t,'Moon');a=self.ayana(t);b=np.deg2rad(4.5*self.sine(m-self.mean(t,'Rahu')));l=np.deg2rad(m+a);th=np.deg2rad(self.theta(t))
        X=np.cos(b)*np.cos(l);Y=np.cos(b)*np.sin(l)*np.cos(e)-np.sin(b)*np.sin(e);Z=np.cos(b)*np.sin(l)*np.sin(e)+np.sin(b)*np.cos(e)
        h=np.arcsin(np.clip(np.sin(PHI)*Z+np.cos(PHI)*(X*np.cos(th)+Y*np.sin(th)),-1,1))
        if kind=='geo':return np.rad2deg(h)
        v=wrap(self.lum(np.asarray(t)+.001,'Moon')-self.lum(np.asarray(t)-.001,'Moon'))/.002/RATE['Moon'];p=np.sqrt(10)*1600/324000*v
        top=np.arctan2(np.sin(h)-p,np.cos(h))
        if kind=='limb':top+=np.arcsin(np.clip(np.pi*480/324000*v,-1,1))
        return np.rad2deg(top)
    def middle_window(self,d):
        no=self.solar_event(d,True);out=[]
        for side in (-1,1):
            lo=no-.09 if side<0 else no.copy();hi=no.copy() if side<0 else no+.09
            if np.any(self.middle_residual(lo,side)>0) or np.any(self.middle_residual(hi,side)<0):raise ArithmeticError('middle-day bracket failed')
            for _ in range(32):
                q=(lo+hi)/2;ok=self.middle_residual(q,side)>=0;hi=np.where(ok,q,hi);lo=np.where(ok,lo,q)
            out.append((lo+hi)/2)
        return tuple(out)
