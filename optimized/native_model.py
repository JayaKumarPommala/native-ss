"""Audited native SS mathematical kernel, preserving the previous parameters.
No mutable global numerical mode. Angles degrees; signed Kali civil day.
Fractional jyā interpolation (table) or smooth equivalent; spherical horizon model.
"""
from dataclasses import dataclass
from fractions import Fraction
import logging
import numpy as np
from scipy.optimize import brentq
D=1577917828
REV=dict(Sun=4320000,Moon=57753336,Mars=2296832,Mercury=4320000,Jupiter=364220,Venus=4320000,Saturn=146568,Rahu=-232238,MercuryS=17937060,VenusS=7022376,MoonA=488203)
RATE={k:360*v/D for k,v in REV.items()}
AC=dict(Sun=387,Mars=204,Mercury=368,Jupiter=900,Venus=535,Saturn=39)
# SS 1.45–47: years since creation at end of Krta; add Treta and Dvapara.
YUGA_YEARS=4320000
KRTA_END_YEARS=1953720000
KALI_START_YEARS=KRTA_END_YEARS+1296000+864000
MEAN0={k:float(360*Fraction(KALI_START_YEARS*v,YUGA_YEARS)%360) for k,v in REV.items()}
AP0={k:float(360*Fraction(KALI_START_YEARS*v,1000*YUGA_YEARS)%360) for k,v in AC.items()}
AP0['Moon']=MEAN0['MoonA']
# SS 1.43–44 (revolutions per kalpa, retrograde).
NODE_KALPA=dict(Mars=214,Mercury=488,Jupiter=174,Venus=903,Saturn=662)
NODE0={k:float(360*Fraction(-KALI_START_YEARS*v,1000*YUGA_YEARS)%360) for k,v in NODE_KALPA.items()}
def modular_phase(t,rev,den,origin=0):
    # Reduce the whole-day numerator before conversion to float.
    # The binary fractional day retains the precision of the caller's input.
    t=np.asarray(t,dtype=float)
    if not np.all(np.isfinite(t)) or np.any(np.abs(t)>=2**52):
        raise ValueError('native day must be finite and preserve fractional-day representation')
    integer=np.floor(t).astype(np.int64)
    fraction=t-integer
    r=np.remainder(np.remainder(integer,den)*rev,den)
    return mod(origin+360.*r/den+fraction*(360.*rev/den))

MP=dict(Sun=(14,14-1/3),Moon=(32,32-1/3),Mars=(75,72),Mercury=(30,28),Jupiter=(33,32),Venus=(12,11),Saturn=(49,48))
SP=dict(Mars=(235,232),Mercury=(133,132),Jupiter=(70,72),Venus=(262,260),Saturn=(39,40))
JYA=np.array([0,225,449,671,890,1105,1315,1520,1719,1910,2093,2267,2431,2585,2728,2859,2978,3084,3179,3256,3321,3372,3401,3431,3438],float)
ANG=np.arange(25)*3.75
EPS=np.arcsin(1397/3438);PHI=np.deg2rad(27.49);DLON=1.89
NAMES=('Mars','Mercury','Jupiter','Saturn');RANGES=np.array([[270.,300.],[150.,180.],[90.,120.],[180.,210.]])
COMBOS={'A':(0,2,3),'B':(0,1,2),'C':(0,1,3),'D':(1,2,3)}
BAND={'phase':(60.,72.),'node':(30.,60.),'lagna':(180.,210.),'svati':(186+2/3,200.),'solar_month':(120.,150.)}
ROOT_DEG_TOL=2e-7
LOG=logging.getLogger('birth_audit')
def mod(x):return np.remainder(x,360.)
def wrap(x):return mod(np.asarray(x)+180)-180
def inside(x,lo,hi):return (np.asarray(x)>=lo)&(np.asarray(x)<hi)
def jdn(y,m,d):
    a=(14-m)//12;Y=y+4800-a;M=m+12*a-3
    return d+(153*M+2)//5+365*Y+Y//4-32083
EPOCH=jdn(-3101,2,18)
def julian(a):
    c=EPOCH+int(a)+32082;d=(4*c+3)//1461;e=c-(1461*d)//4;m=(5*e+2)//153
    y=d-4800+m//10;return y,m+3-12*(m//10),e-(153*m+2)//5+1
def date(a):
    y,m,d=julian(a);return f'{1-y} BCE {m:02d}-{d:02d}' if y<=0 else f'{y} CE {m:02d}-{d:02d}'
def sunrise_v(r):return (int(r)+4)%7
def local_midnight_day(r,t,mid):return int(r)-int(t<mid-1e-10)
def b_day(r,t,mid,rule):
    # 371 sunrise boundaries: K near nominal midnight r belongs to sunrise day r−1.
    if rule in ('sunrise','unrestricted'):return int(r)-372
    if rule=='midnight_date':return local_midnight_day(r,t,mid)-371
    raise ValueError(rule)
def elapsed_sunrises(r,bday):return int(r)-1-int(bday)
def weekday_k(r,t,mid,rule):
    return sunrise_v(r) if rule!='midnight_date' else (local_midnight_day(r,t,mid)+5)%7
def weekday_b(bday):return (int(bday)+5)%7
def mean_exact(a,k):
    # SS I.53–58: retain signed fractional civil days and every native
    # creation-derived initial phase, including the lunar apsis.
    # Do not use MEAN0's rounded binary64 origin in the rational calculation.
    if isinstance(a,(float,np.floating)):
        t=Fraction.from_float(float(a))
    elif isinstance(a,np.integer):
        t=Fraction(int(a))
    else:
        t=Fraction(a)
    rev=REV[k]
    origin=Fraction(360*KALI_START_YEARS*rev,YUGA_YEARS)
    return float((origin+t*Fraction(360*rev,D))%360)
def combos(flags):
    flags=np.asarray(flags,dtype=bool)
    return tuple(name for name,idx in COMBOS.items() if flags.sum()==3 and np.all(flags[list(idx)]))
def check_halfopen(x,lo,hi):return bool(lo<=x<hi)
@dataclass(frozen=True)
class Native:
    # WitnessNative supplies its selected table per instance. The default
    # and the traditional bhukti in smooth mode retain the original table.
    table=JYA
    numerics:str='table'
    sign:int=1
    def __post_init__(self):
        if self.numerics not in ('table','smooth') or self.sign not in (-1,1):raise ValueError('invalid model')
    def sine(self,x):
        if self.numerics=='smooth':return np.sin(np.deg2rad(x))
        x=wrap(x);return np.sign(x)*np.interp(np.minimum(abs(x),180-abs(x)),ANG,self.table)/3438
    def inv(self,x):
        x=np.asarray(x)
        if np.any(abs(x[np.isfinite(x)])>1+1e-11):raise ArithmeticError('invalid inverse sine input')
        x=np.clip(x,-1,1)
        if self.numerics=='smooth':return np.rad2deg(np.arcsin(x))
        return np.sign(x)*np.interp(abs(x)*3438,self.table,ANG)
    def mean(self,t,k):return modular_phase(t,REV[k],D,MEAN0[k])
    def ap(self,t,k):return modular_phase(t,REV['MoonA'],D,AP0[k]) if k=='Moon' else modular_phase(t,AC[k],1000*D,AP0[k])
    def mean_node(self,t,k):return self.mean(t,'Rahu') if k=='Moon' else modular_phase(t,-NODE_KALPA[k],1000*D,NODE0[k])
    def mcor(self,x,k):
        si=self.sine(x);p,q=MP[k];return self.inv((p+(q-p)*abs(si))/360*si)
    def scor(self,x,k):
        si=self.sine(x);p,q=SP[k];rho=(p+(q-p)*abs(si))/360
        num=rho*si;den=1+rho*self.sine(x+90)
        if np.any(den<=0):raise ArithmeticError('invalid śīghra triangle')
        return self.inv(num/np.hypot(num,den))
    def lum(self,t,k):
        # The same deterministic mean phase was evaluated twice in V4.
        x=self.mean(t,k)
        return mod(x+self.mcor(self.ap(t,k)-x,k))
    def planet_stages(self,t,k):
        return self._planet(t,k,True)
    def _planet(self,t,k,trace=False,mean_sun=None):
        x=self.mean(t,k);a=self.ap(t,k);q=self.mean(t,k+'S') if k in ('Mercury','Venus') else (self.mean(t,'Sun') if mean_sun is None else mean_sun)
        return self.planet_from_phases(k,x,a,q,trace)

    def planet_from_phases(self,k,x,a,q,trace=False):
        """Apply the existing four stages to supplied mean, apsis and conjunction."""
        s1=self.scor(q-x,k)/2;v=x+s1;m1=self.mcor(a-v,k)/2;z=v+m1
        m2=self.mcor(a-z,k);w=x+m2;s2=self.scor(q-w,k)
        if not trace:return mod(w+s2)
        return dict(mean=x,mandocca=a,shighrocca=q,half_shighra=s1,half_manda=m1,intermediate=z,full_manda=m2,after_manda=mod(w),full_shighra=s2,true=mod(w+s2))
    def pl(self,t,k):
        if type(self).planet_stages is not Native.planet_stages:
            return self.planet_stages(t,k)['true']
        return self._planet(t,k)
    def positions(self,t,names):
        # Call-local sharing only; no cache across requests or epochs.
        # A subclass may supply a different graha/planet/mean implementation.
        if type(self) is not Native:
            return np.stack([self.graha(t,k) for k in names],axis=-1)
        meansun=None
        out={}
        for k in names:
            if k in out:continue
            if k=='Sun':
                if meansun is None:meansun=self.mean(t,'Sun')
                out[k]=mod(meansun+self.mcor(self.ap(t,k)-meansun,k))
            elif k in ('Mars','Jupiter','Saturn'):
                if meansun is None:meansun=self.mean(t,'Sun')
                out[k]=self._planet(t,k,mean_sun=meansun)
            else:out[k]=self.graha(t,k)
        return np.stack([out[k] for k in names],axis=-1)
    def graha(self,t,k):
        if k in ('Sun','Moon'):return self.lum(t,k)
        if k=='Rahu':return self.mean(t,k)
        if k=='Ketu':return mod(self.mean(t,'Rahu')+180)
        return self.pl(t,k)
    def ayana(self,t):
        # SS 3.9–10: signed bhuja, a triangular arc, not a physical sine law.
        phase=modular_phase(t,600,D)
        signed_bhuja=np.where(phase<=90,phase,np.where(phase<=270,180-phase,phase-360))
        return self.sign*.3*signed_bhuja
    def native_bhukti(self,t,k,trace=False):
        # SS 2.47–51, literal tabular daily-motion approximation.
        # This is reported separately from the derivative of the continuous
        # interpolated longitude function; it does not alter true longitude.
        if k not in ('Sun','Moon','Mars','Mercury','Jupiter','Venus','Saturn'):
            raise ValueError('bhukti supported only for seven classical planets')
        if k in ('Sun','Moon'):
            anomaly=self.ap(t,k)-self.mean(t,k)
        else:
            st=self.planet_stages(t,k)
            anomaly=st['mandocca']-st['intermediate']
        u=wrap(anomaly)
        acute=np.minimum(abs(u),180-abs(u))
        ix=np.clip(np.floor(acute/3.75).astype(int),0,23)
        dy=self.table[ix+1]-self.table[ix]
        p,q=MP[k]
        circle=p+(q-p)*abs(self.sine(anomaly))
        relative=RATE[k]-RATE['MoonA'] if k=='Moon' else RATE[k]
        manda_motion=-np.where(abs(u)<90,1.,-1.)*relative*(dy/225.)*circle/360.
        bh=RATE[k]+manda_motion
        shighra_motion=np.zeros_like(bh)
        if k not in ('Sun','Moon'):
            ka=st['shighrocca']-st['after_manda']
            s=self.sine(ka)
            p,q=SP[k];rho=(p+(q-p)*abs(s))/360.
            hyp=np.hypot(rho*s,1+rho*self.sine(ka+90.))
            qrate=RATE[k+'S'] if k in ('Mercury','Venus') else RATE['Sun']
            shighra_motion=(qrate-bh)*(hyp-1.)/hyp
        motion=bh+shighra_motion
        if trace:return dict(mean_rate=RATE[k],manda_motion=manda_motion,shighra_motion=shighra_motion,traditional_bhukti=motion)
        return motion
    def bhujantara(self,t,k):
        # SS 2.46: solar base-sine result (arcminutes) × daily motion / 21600.
        # Apply only when the supplied time argument is apparent-solar, never
        # as another correction on a fixed mean civil-time (e.g. IST) instant.
        anomaly=self.ap(t,'Sun')-self.mean(t,'Sun')
        si=self.sine(anomaly);p,q=MP['Sun']
        solar_bahu_arcmin=3438.*(p+(q-p)*abs(si))*si/360.
        return self.native_bhukti(t,k)*solar_bahu_arcmin/21600.
    def apparent_solar_place(self,t,k):
        return mod(self.graha(t,k)+self.bhujantara(t,k))

    def radec(self,s,a):
        l=np.deg2rad(s+a);return np.rad2deg(np.arctan2(np.sin(l)*np.cos(EPS),np.cos(l))),np.arcsin(np.clip(np.sin(l)*np.sin(EPS),-1,1))
    def theta(self,t):return mod(self.mean(t,'Sun')+self.ayana(t)+180+360*np.remainder(t,1)+DLON)
    def loc(self,t,s=None):
        if s is None:s=self.lum(t,'Sun')
        a=self.ayana(t);ra,dec=self.radec(s,a);theta=self.theta(t);ha=wrap(theta-ra)
        hr=mod((180+ha))/15;th=np.deg2rad(theta)
        X=np.cos(PHI)*np.cos(th);Y=np.cos(PHI)*np.sin(th)*np.cos(EPS)+np.sin(PHI)*np.sin(EPS)
        asc=mod(np.rad2deg(np.arctan2(X,-Y))-a)
        day=2*np.rad2deg(np.arccos(np.clip(-np.tan(PHI)*np.tan(dec),-1,1)))/15
        return hr,asc,day,a
    def solar_residual(self,t,noon=False):
        ra,_=self.radec(self.lum(t,'Sun'),self.ayana(t))
        return wrap(self.theta(t)-ra-(0 if noon else 180))
    def solar_event(self,d,noon=False):
        anchor=np.asarray(d,dtype=float)+(.5 if noon else 0);t=anchor.copy()
        for _ in range(8):
            a=self.ayana(t);ra,_=self.radec(self.lum(t,'Sun'),a)
            t=anchor+wrap(ra-self.mean(t,'Sun')-a-DLON)/360
        res=self.solar_residual(t,noon);bad=abs(res)>ROOT_DEG_TOL
        if np.any(bad):
            LOG.warning('solar fixed-point fallback count=%s max_residual_deg=%s',np.sum(bad),np.max(abs(res)))
            t=np.array(t,copy=True);flat=t.reshape(-1);anc=np.asarray(anchor).reshape(-1)
            for i in np.flatnonzero(np.asarray(bad).reshape(-1)):
                flat[i]=brentq(lambda x:float(self.solar_residual(x,noon)),anc[i]-.12,anc[i]+.12,xtol=2e-11,rtol=9e-16)
        if np.any(abs(self.solar_residual(t,noon))>ROOT_DEG_TOL):raise ArithmeticError('solar root residual failed')
        return t
    def middle_residual(self,t,side):
        hr,_,dl,_=self.loc(t);return hr-12-side*dl/10
    def middle_window(self,d):
        no=self.solar_event(d,True);out=[]
        for side in (-1,1):
            lo=no-.09 if side<0 else no.copy();hi=no.copy() if side<0 else no+.09
            if np.any(self.middle_residual(lo,side)>0) or np.any(self.middle_residual(hi,side)<0):raise ArithmeticError('middle-day bracket failed')
            for _ in range(30):
                mid=(lo+hi)/2;ok=self.middle_residual(mid,side)>=0
                hi=np.where(ok,mid,hi);lo=np.where(ok,lo,mid)
            t=(lo+hi)/2
            if np.any(abs(self.middle_residual(t,side))>2e-7):raise ArithmeticError('middle-day residual failed')
            out.append(t)
        return tuple(out)
    def hclock(self,t,kind):
        if kind not in ('geo','center','limb'):raise ValueError(kind)
        m=self.lum(t,'Moon');a=self.ayana(t);bl=np.deg2rad(4.5*self.sine(m-self.mean(t,'Rahu')));l=np.deg2rad(m+a)
        th=np.deg2rad(self.theta(t))
        X=np.cos(bl)*np.cos(l);Y=np.cos(bl)*np.sin(l)*np.cos(EPS)-np.sin(bl)*np.sin(EPS);Z=np.sin(bl)*np.cos(EPS)+np.sin(l)*np.cos(bl)*np.sin(EPS)
        h=np.arcsin(np.clip(np.sin(PHI)*Z+np.cos(PHI)*(X*np.cos(th)+Y*np.sin(th)),-1,1))
        if kind=='geo':return np.rad2deg(h)
        v=wrap(self.lum(np.asarray(t)+.001,'Moon')-self.lum(np.asarray(t)-.001,'Moon'))/.002/RATE['Moon']
        par=np.sqrt(10)*1600/324000*v
        top=np.arctan2(np.sin(h)-par,np.cos(h))
        if kind=='limb':top=top+np.arcsin(np.clip(np.pi*480/324000*v,-1,1))
        return np.rad2deg(top)
    def rise_window(self,mid,kind,tol=48):
        # No longitude envelope: all midnights evaluated at both ±tol endpoints.
        mid=np.asarray(mid,dtype=float);half=tol/1440
        a=mid-half;b=mid+half;ha=self.hclock(a,kind);hb=self.hclock(b,kind)
        valid=(ha<=0)&(hb>=0)&np.isfinite(ha)&np.isfinite(hb)
        out=np.full(mid.shape,np.nan);res=np.full(mid.shape,np.nan)
        lo=a[valid];hi=b[valid]
        for _ in range(36):
            x=(lo+hi)/2;ok=self.hclock(x,kind)>=0
            hi=np.where(ok,x,hi);lo=np.where(ok,lo,x)
        t=(lo+hi)/2;r=self.hclock(t,kind)
        if np.any(abs(r)>ROOT_DEG_TOL):raise ArithmeticError(f'{kind} rise root residual {np.max(abs(r))}')
        if np.any(self.hclock(t+1e-5,kind)<=self.hclock(t-1e-5,kind)):raise ArithmeticError('non-rising root')
        out[valid]=t;res[valid]=r
        return out,res,ha,hb
    def ph(self,t):return mod(self.lum(t,'Moon')-self.lum(t,'Sun'))
    def phase_event(self,t,target,forward=True,strict=False):
        # Direction-preserving bracket, not a fixed iteration which can jump a lunation.
        p=float(self.ph(t));delta=float(mod(target-p) if forward else mod(p-target))
        if delta<1e-10 or 360-delta<1e-10:
            if not strict:return float(t)
            delta=360.
        # Phase progresses positively; use unwrapped delta between consecutive sampled points.
        maxdays=34.;g=np.linspace(t,t+(maxdays if forward else -maxdays),137)
        p_un=np.rad2deg(np.unwrap(np.deg2rad(self.ph(g))))
        target_un=p_un[0]+(delta if forward else -delta)
        f=p_un-target_un
        ids=np.flatnonzero(f[:-1]*f[1:]<=0)
        if not len(ids):raise ArithmeticError('phase root not bracketed')
        i=int(ids[0]);lo,hi=sorted((float(g[i]),float(g[i+1])))
        root=brentq(lambda x:float(wrap(self.ph(x)-target)),lo,hi,xtol=2e-11,rtol=9e-16)
        if abs(float(wrap(self.ph(root)-target)))>ROOT_DEG_TOL or (forward and root<t-1e-8) or (not forward and root>t+1e-8):
            raise ArithmeticError('phase root verification failed')
        return root
    def month(self,t,typ):
        if typ==2:return bool(inside(self.lum(t,'Sun'),120,150))
        if typ not in (0,1):raise ValueError(typ)
        p=float(self.ph(t));forward=(typ==1 or p<180)
        # exact full Moon belongs to new pūrṇimānta month; next full Moon strictly later.
        fm=self.lum(self.phase_event(t,180,forward,strict=(typ==1 and abs(p-180)<1e-10)),'Moon')
        return bool(inside(fm,306+2/3,346+2/3))
    def months(self,t):return tuple(i for i in range(3) if self.month(t,i))
    def lunar_state(self,t):
        # A deliberately limited state, not a full planetary chart.
        sun=self.lum(t,'Sun');moon=self.lum(t,'Moon');hr,asc,dl,aya=self.loc(t,sun)
        return {'sun':sun,'moon':moon,'phase':mod(moon-sun),'yoga':mod(moon+sun),'node':self.mean(t,'Rahu'),'lagna':asc,'svati':moon,'solar_month':sun,'hours':hr,'daylight':dl,'ayana':aya}
    def state(self,t):
        base=self.lunar_state(t)
        p=np.stack([self.pl(t,k) for k in NAMES],axis=-1)
        return {**base,**{k:p[...,i] for i,k in enumerate(NAMES)}}
    def trace_grahas(self,t):
        values={}
        for k in ('Sun','Moon'):
            m=self.mean(t,k);a=self.ap(t,k);c=self.mcor(a-m,k);values[k]={'mean':float(m),'mandocca':float(a),'manda':float(c),'true':float(mod(m+c))}
        for k in ('Mars','Mercury','Jupiter','Venus','Saturn'):values[k]={name:float(x) for name,x in self.planet_stages(t,k).items()}
        for k in ('Rahu','Ketu'):values[k]={'true':float(self.graha(t,k))}
        return values
