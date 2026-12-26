"""Partial-constraint inverse birth workflow, based on frozen SS positions.

Vectorized interval screening uses analytic Lipschitz bounds for continuous
angular quantities. Time at the reference meridian is native mean civil time.
No empirical accuracy, date prior, modern precession, or calibration asserted.
"""
from dataclasses import dataclass
from fractions import Fraction
import math
import logging
import unicodedata
import numpy as np
from native_model import Native, ANG, MP, SP, AC, NODE_KALPA, RATE, D, mod, wrap
from . import exact, planet_rules, ss_only, epoch_rules, geometry_rules
from .birth_diagnostics import IntervalTrace, finite
from .birth_calendar import EPOCH_JD, REFERENCE_LONGITUDE_DEG, year_range, label
from .birth_time import (location_clock, Output, OffsetSeries, parse_instant, primary_label,
                         unix_native, exact_native, TZDB_VERSION)

PROFILE='SS_BIRTH_WORKFLOW_V1'
LOG=logging.getLogger('ss.birth_workflow')
BODIES=('Sun','Moon','Mercury','Venus','Mars','Jupiter','Saturn','Rahu','Ketu')
FRAMES=('nirayana','tropical')
SIGN_NAMES='MESHA VRISHABHA MITHUNA KARKA SIMHA KANYA TULA VRISCHIKA DHANUS MAKARA KUMBHA MINA'.split()
EN_SIGNS='ARIES TAURUS GEMINI CANCER LEO VIRGO LIBRA SCORPIO SAGITTARIUS CAPRICORN AQUARIUS PISCES'.split()
NAKS='ASVINI BHARANI KRTTIKA ROHINI MRGASIRSA ARDRA PUNARVASU PUSYA ASLESA MAGHA PURVA_PHALGUNI UTTARA_PHALGUNI HASTA CITRA SVATI VISAKHA ANURADHA JYESTHA MULA PURVA_ASADHA UTTARA_ASADHA SRAVANA SRAVISTHA SATABHISA PURVA_BHADRAPADA UTTARA_BHADRAPADA REVATI'.split()
ALIASES={'ASHWINI':'ASVINI','ASHVINI':'ASVINI','KRITTIKA':'KRTTIKA','MRIGASHIRSHA':'MRGASIRSA','MRIGASHIRSA':'MRGASIRSA','PUSHYA':'PUSYA','ASHLESHA':'ASLESA','CHITRA':'CITRA','SWATI':'SVATI','VISHAKHA':'VISAKHA','JYESHTHA':'JYESTHA','DHANISHTHA':'SRAVISTHA','SHATABHISHA':'SATABHISA','VRISHCHIKA':'VRISCHIKA','MEENA':'MINA'}
AYA_RATE=.3*600*360/D
NUMERIC_GUARD=1e-7
TABLES={'GRETIL_NUMBER_WORDS':'V4_DECLARED','RANGANATHA_RECURRENCE':'UNVE_R94_DECLARED'}
CATALOG={r['name']:r for r in ss_only.star_catalogue()['junction_stars']+ss_only.star_catalogue()['other_stars']}

def normal(x):
    if not isinstance(x,str):raise ValueError('name must be text')
    k=''.join(c for c in unicodedata.normalize('NFD',x) if not unicodedata.combining(c)).strip().upper().replace(' ','_').replace('-','_')
    return ALIASES.get(k,k)

def num(x,name,lo=None,hi=None):
    if isinstance(x,bool):raise ValueError(name+' must be numeric')
    try:y=float(x)
    except (ValueError,TypeError,OverflowError):raise ValueError(name+' must be finite numeric')
    if not math.isfinite(y) or (lo is not None and y<lo) or (hi is not None and y>hi):
        raise ValueError(name+' outside supported range')
    return y

def integer(x,name,lo,hi):
    if type(x) is not int or not lo<=x<=hi:raise ValueError(name+' outside integer range')
    return x

def obj(x,allowed,required=(),name='object'):
    if not isinstance(x,dict) or set(x)-set(allowed) or set(required)-set(x):
        raise ValueError(f'invalid {name}: missing {sorted(set(required)-set(x) if isinstance(x,dict) else required)}, unexpected {sorted(set(x)-set(allowed) if isinstance(x,dict) else [])}')
    return x

def frame(x):
    if x not in FRAMES:raise ValueError('frame must be nirayana or tropical')
    return x

def body(x,asc=False):
    x=x.title() if isinstance(x,str) else x
    if x not in BODIES and not (asc and x=='Ascendant'):raise ValueError('unsupported SS body: '+str(x))
    return x

def index(x,values,name):
    if type(x) is int:return integer(x,name,1,len(values))-1
    k=normal(x)
    if name=='sign' and k in EN_SIGNS:return EN_SIGNS.index(k)
    if k not in values:raise ValueError('unknown '+name+': '+str(x))
    return values.index(k)

class WitnessNative(Native):
    """Same frozen V4 phase/epicycle stages; only explicit jyā witness differs."""
    def __init__(self,witness,sign):
        super().__init__('table',sign)
        object.__setattr__(self,'witness',witness)
        object.__setattr__(self,'table',np.asarray(exact.TABLES[TABLES[witness]],dtype=float))
    def sine(self,x):
        x=wrap(x)
        return np.sign(x)*np.interp(np.minimum(abs(x),180-abs(x)),ANG,self.table)/3438
    def inv(self,x):
        x=np.asarray(x)
        if np.any(abs(x)>1+1e-11):raise ArithmeticError('inverse jyā outside domain')
        return np.sign(x)*np.interp(np.minimum(abs(x),1)*3438,self.table,ANG)
    def beta(self,t,k,st=None):
        """II.56–57 latitude, same signed inclination rule as planet_rules."""
        if k in ('Sun','Rahu','Ketu'):return np.zeros_like(t,dtype=float)
        b=planet_rules.BETA[k.upper()]/60.
        if k=='Moon':return b*self.sine(self.graha(t,k)-self.mean_node(t,k))
        st=self.planet_stages(t,k) if st is None else st
        ka=st['shighrocca']-st['after_manda'];si=self.sine(ka);p,q=SP[k]
        rho=(p+(q-p)*abs(si))/360;hyp=np.hypot(rho*si,1+rho*self.sine(ka+90))
        nd=self.mean_node(t,k)
        arg=st['shighrocca']-nd+st['full_manda'] if k in ('Mercury','Venus') else st['true']-nd-st['full_shighra']
        return b*self.sine(arg)/hyp

def bounds(m):
    """Witness-specific analytic derivative bounds; all rates in degrees/day."""
    table=m.table/3438
    sl=float(np.max(np.diff(table)/np.diff(ANG)))
    invsl=np.diff(ANG)/np.diff(table)
    def invlip(z):return float(np.max(invsl[table[:-1]<=min(z,1)]))
    lons={};lats={};comm={}
    for k in BODIES:
        if k in ('Rahu','Ketu'):lons[k]=abs(RATE['Rahu']);lats[k]=0.;continue
        u=RATE[k];a=RATE['MoonA'] if k=='Moon' else 360*AC[k]/(1000*D)
        p,q=MP[k];sm=invlip(max(p,q)/360)*(max(p,q)+abs(q-p))/360*sl
        if k in ('Sun','Moon'):
            lons[k]=u+sm*abs(a-u)
            lats[k]=0. if k=='Sun' else (planet_rules.BETA['MOON']/60)*sl*(lons[k]+abs(RATE['Rahu']))
            continue
        f=RATE[k+'S'] if k in ('Mercury','Venus') else RATE['Sun']
        p,q=SP[k];rho=max(p,q)/360
        # Normalized śīghra hypotenuse h >= 1-rho, and |num/h| <= rho/hypot(rho,1-rho).
        hmin=1-rho;zmax=rho/math.hypot(rho,hmin)
        vec_lip=math.sqrt(2)*(max(p,q)+abs(p-q))/360*sl
        ss=invlip(zmax)*vec_lip/hmin
        v=u+ss*abs(f-u)/2
        z=v+sm*(abs(a)+v)/2
        d3=sm*(abs(a)+z);w=u+d3;d4=ss*(f+w)
        lons[k]=w+d4;comm[k]=f+w
        node=360*NODE_KALPA[k]/(1000*D)
        arg=(f+node+d3) if k in ('Mercury','Venus') else (lons[k]+node+d4)
        dl=vec_lip*(f+w)
        lats[k]=planet_rules.BETA[k.upper()]/60*(sl*arg/hmin+dl/hmin**2)
    # Guard against binary rounding in coefficients.
    return ({k:v*1.000001+1e-10 for k,v in lons.items()},
            {k:v*1.000001+1e-10 for k,v in lats.items()},
            {k:v*1.000001+1e-10 for k,v in comm.items()})

@dataclass(frozen=True)
class Constraint:
    id:str
    kind:str
    args:tuple
    center:float
    radius:float
    circular:bool
    speed:float
    unit:str='deg'
    def residual(self,x):
        return wrap(x-self.center) if self.circular else x-self.center

@dataclass(frozen=True)
class Star:
    name:str
    lon:float
    lat:float|None
    mode:str

class Config:
    def __init__(self,req):
        obj(req,('mode','profile','search_window','location','obliquity_deg','obliquity_mode','coordinate_origin','witness','ayana_sign','constraints','stars','solver','zodiac','output','geometry'),
            ('mode','search_window','location','constraints'),'birth request')
        if req['mode']!='birth_workflow' or req.get('profile',PROFILE)!=PROFILE:raise ValueError('invalid birth workflow profile')
        self.witness=req.get('witness','GRETIL_NUMBER_WORDS')
        if self.witness not in TABLES:raise ValueError('explicit supported SS table witness required')
        self.sign=integer(req.get('ayana_sign',-1),'ayana_sign',-1,1)
        if self.sign==0:raise ValueError('ayana_sign must be -1 or 1')
        self.default_frame=frame(req.get('zodiac','nirayana'))
        self.m=WitnessNative(self.witness,self.sign)
        self.lb,self.bb,self.cb=bounds(self.m)
        loc=obj(req['location'],('latitude_deg','longitude_deg','utc_offset_minutes','timezone'),('latitude_deg','longitude_deg'),'location')
        self.lat=num(loc['latitude_deg'],'latitude',-90,90);self.lon=num(loc['longitude_deg'],'longitude',-180,180)
        self.eps,self.obliquity=geometry_rules.resolve_obliquity(req,self.witness)
        self.coordinate_system=geometry_rules.coordinate_origin(req)
        self.primary_zone=location_clock(loc)
        self.offset=float(self.primary_zone.fixed/86400) if self.primary_zone.fixed is not None else None
        self.clock=('IANA_TIME_ZONE' if self.offset is None else
                    'LOCAL_MEAN_SOLAR_TIME' if self.primary_zone.name in ('LOCAL_MEAN_TIME','LMT') else 'FIXED_UTC_OFFSET')
        self.output=Output(req.get('output'),self.primary_zone,self.lon)
        sw=obj(req['search_window'],('start_year','end_year','calendar','start_native_day','end_native_day','start','end'),name='search window')
        if set(sw) in ({'start_year','end_year'},{'start_year','end_year','calendar'}):
            sy,ey=sw['start_year'],sw['end_year']
            # Preserve V1 fixed-clock Gregorian boundaries for old requests.
            cal=sw.get('calendar','GREGORIAN')
            if type(sy) is not int or type(ey) is not int or not -10000<=sy<=ey<=10000 or ey-sy>10000:
                raise ValueError('supported calendar years -10000..10000, at most 10001 years per search')
            if self.offset is not None and 'calendar' not in sw:
                self.start,self.end=year_range(sy,ey,self.offset)
                self.end=float(np.nextafter(self.end,-np.inf))
            else:
                a,b=(parse_instant({'calendar':cal,'year':y,'month':1,'day':1},self.primary_zone,self.lon) for y in (sy,ey+1))
                self.start,self.end=float(a),float(b)
                if exact_native(self.start)<a:self.start=float(np.nextafter(self.start,np.inf))
                if exact_native(self.end)>=b:self.end=float(np.nextafter(self.end,-np.inf))
            self.window_basis='INCLUSIVE_LOCAL_CALENDAR_YEARS'
            self.window_calendar=cal
        elif set(sw)=={'start_native_day','end_native_day'}:
            self.start=num(sw['start_native_day'],'start native day',-5e6,5e6);self.end=num(sw['end_native_day'],'end native day',-5e6,5e6)
            self.window_basis='CLOSED_NATIVE_DAY_INTERVAL'
            self.window_calendar=None
        elif set(sw)=={'start','end'}:
            a,b=(parse_instant(sw[k],self.primary_zone,self.lon) for k in ('start','end'))
            self.start,self.end=float(a),float(b)
            if not -5e6<=self.start<=self.end<=5e6:raise ValueError('search native-day endpoints outside supported range')
            self.window_basis='CLOSED_CONVERTED_INSTANT_INTERVAL'
            self.window_calendar=None
        else:raise ValueError('provide exactly one complete search-window pair')
        if not 0<self.end-self.start<=3660000:raise ValueError('nonempty search window, at most about 10000 years')
        opt=obj(req.get('solver',{}),('resolution_seconds','max_nodes','max_results','result_offset','initial_cell_days','strategy','max_clock_windows','trace_diagnostics'),name='solver')
        self.strategy=opt.get('strategy','INTERVAL_SCREEN')
        self.trace=opt.get('trace_diagnostics',False)
        if type(self.trace) is not bool:raise ValueError('trace_diagnostics must be boolean')
        if self.strategy not in ('INTERVAL_SCREEN','SECTOR_CLOCK'):raise ValueError('solver strategy must be INTERVAL_SCREEN or SECTOR_CLOCK')
        self.clock_budget=integer(opt.get('max_clock_windows',200000),'max clock windows',1,250000)
        self.res=num(opt.get('resolution_seconds',60),'resolution seconds',.1,86400)/86400
        self.budget=integer(opt.get('max_nodes',1000000),'max nodes',1,5000000)
        self.limit=integer(opt.get('max_results',100),'max results',1,1000)
        self.page=integer(opt.get('result_offset',0),'result offset',0,5000000)
        self.cell=num(opt.get('initial_cell_days',32),'initial cell days',.125,365)
        self.stars={}
        if not isinstance(req.get('stars',[]),list) or len(req.get('stars',[]))>64:raise ValueError('stars must be a list of at most 64 entries')
        for z in req.get('stars',[]):
            obj(z,('name','coordinate_mode','longitude_deg','latitude_deg'),('name','coordinate_mode'),'star')
            name=normal(z['name']);mode=z['coordinate_mode']
            if not name or name in self.stars:raise ValueError('empty or duplicate star name')
            if mode=='FIXED_NIRAYANA_ECLIPTIC':
                lon=num(z.get('longitude_deg'),'star longitude',0,360)%360
                lat=num(z.get('latitude_deg'),'star latitude',-90,90) if 'latitude_deg' in z else None
            elif mode=='SOURCE_POLAR_LONGITUDE_PROXY':
                if set(z)!={'name','coordinate_mode'} or name not in CATALOG:raise ValueError('named SS VIII polar catalogue proxy only')
                lon=float(CATALOG[name]['polar_longitude_deg']);lat=None
            else:raise ValueError('star coordinate_mode must be FIXED_NIRAYANA_ECLIPTIC or SOURCE_POLAR_LONGITUDE_PROXY')
            self.stars[name]=Star(name,lon,lat,mode)
        self.theta_rate=360+abs(RATE['Sun'])+AYA_RATE
        cs=req['constraints']
        if not isinstance(cs,list) or not 1<=len(cs)<=64:raise ValueError('1..64 explicit constraints required')
        self.constraints=[self.parse_constraint(z,i) for i,z in enumerate(cs)]
        if len({c.id for c in self.constraints})!=len(self.constraints):raise ValueError('duplicate constraint IDs')
        used={a for c in self.constraints for a in c.args if isinstance(a,str) and a in self.stars}
        if set(self.stars)-used:raise ValueError('star supplied without an associated constraint: '+str(sorted(set(self.stars)-used)))
        self.offset_series=(OffsetSeries(self.primary_zone,self.start,self.end) if self.offset is None and any(c.kind=='local_time' and c.args==('OUTPUT_CLOCK',) for c in self.constraints) else None)
        from .sky_geometry import options, derived_pairs
        self.geometry=options(req.get('geometry'))
        self.geometry_pairs=derived_pairs(self) if self.geometry else []
    def local_label(self,t):
        return label(t,self.offset) if self.offset is not None else primary_label(t,self.primary_zone)
    def lonrate(self,b,f):
        if b=='Ascendant':
            c=math.cos(math.radians(self.lat));s=math.sin(math.radians(self.lat));eps=math.radians(self.eps)
            lower=c*math.cos(eps)-abs(s*math.sin(eps))
            if lower<=1e-6:raise ValueError('ascendant constraint requires |latitude| + obliquity < 90 degrees (nondegenerate horizon)')
            return c*self.theta_rate/lower+(AYA_RATE if f=='nirayana' else 0)
        return self.lb[b]+(AYA_RATE if f=='tropical' else 0)
    def parse_constraint(self,z,i):
        if not isinstance(z,dict):raise ValueError('constraint must be object')
        kind=z.get('kind');id=z.get('id',f'C{i+1:02d}')
        if not isinstance(id,str) or not id.strip():raise ValueError('constraint ID required')
        f=frame(z.get('frame','nirayana' if kind in ('nakshatra','yoga') else self.default_frame));args=();circ=True;unit='deg'
        common={'id','kind','frame'}
        if kind=='longitude':
            obj(z,common|{'body','longitude_deg','tolerance_deg'},('body','longitude_deg','tolerance_deg'),'longitude constraint')
            b=body(z['body'],True);args=(b,f);center=num(z['longitude_deg'],'longitude',0,360)%360
            radius=num(z['tolerance_deg'],'tolerance',1e-7,180);speed=self.lonrate(b,f)
        elif kind in ('rasi','nakshatra'):
            obj(z,common|{'body','name','pada'},('body','name'),'sector constraint')
            b=body(z['body'],True)
            if kind=='nakshatra' and f!='nirayana':raise ValueError('nakshatra requires nirayana frame')
            sector=index(z['name'],SIGN_NAMES if kind=='rasi' else NAKS,'sign' if kind=='rasi' else 'nakshatra')
            size=30. if kind=='rasi' else 360/27;lower=sector*size
            if 'pada' in z:
                if kind!='nakshatra':raise ValueError('pada only for nakshatra')
                size/=4;lower+=(integer(z['pada'],'pada',1,4)-1)*size
            args=(b,f);center=(lower+size/2)%360;radius=size/2;speed=self.lonrate(b,f)
        elif kind in ('tithi','karana','yoga'):
            obj(z,common|{'number'},('number',),'calendar sector')
            if kind=='yoga' and f!='nirayana':raise ValueError('yoga requires nirayana frame')
            n={'tithi':30,'karana':60,'yoga':27}[kind];size=360/n
            center=(integer(z['number'],kind,1,n)-.5)*size;radius=size/2
            args=(f,);speed=self.lonrate('Moon',f)+self.lonrate('Sun',f)
        elif kind=='relative_longitude':
            obj(z,common|{'first','second','difference_deg','tolerance_deg'},('first','second','difference_deg','tolerance_deg'),'relative longitude')
            a,b=body(z['first'],True),body(z['second'],True)
            if a==b:raise ValueError('distinct relative bodies required')
            args=(a,b,f);center=num(z['difference_deg'],'difference',-360,360)%360;radius=num(z['tolerance_deg'],'tolerance',1e-7,180)
            speed=self.lonrate(a,f)+self.lonrate(b,f)
        elif kind=='star_conjunction':
            obj(z,common|{'body','star','difference_deg','tolerance_deg'},('body','star','tolerance_deg'),'star longitude comparison')
            b=body(z['body'],True);name=normal(z['star'])
            if name not in self.stars:raise ValueError('declare star coordinates or explicit SS polar proxy')
            star=self.stars[name]
            if star.mode=='SOURCE_POLAR_LONGITUDE_PROXY' and f!='nirayana':raise ValueError('source polar proxy requires nirayana comparison')
            args=(b,name,f);center=num(z.get('difference_deg',0),'difference',-360,360)%360;radius=num(z['tolerance_deg'],'tolerance',1e-7,180)
            speed=self.lonrate(b,f)+(AYA_RATE if f=='tropical' else 0)
        elif kind=='star_separation':
            obj(z,{'id','kind','body','star','separation_deg','tolerance_deg'},('body','star','separation_deg','tolerance_deg'),'star angular separation')
            b=body(z['body']);name=normal(z['star'])
            if b in ('Rahu','Ketu'):raise ValueError('node is not a physical disc')
            star=self.stars.get(name)
            if star is None or star.mode!='FIXED_NIRAYANA_ECLIPTIC' or star.lat is None:raise ValueError('star separation requires caller supplied nirayana ecliptic longitude AND latitude')
            args=(b,name);center=num(z['separation_deg'],'separation',0,180);radius=num(z['tolerance_deg'],'tolerance',1e-7,180)
            circ=False;speed=self.lb[b]+self.bb[b]
        elif kind=='ecliptic_latitude':
            obj(z,{'id','kind','body','latitude_deg','tolerance_deg'},('body','latitude_deg','tolerance_deg'),'planet latitude')
            b=body(z['body'])
            if b in ('Rahu','Ketu'):raise ValueError('node latitude not a separate measurement')
            args=(b,);center=num(z['latitude_deg'],'planet latitude',-90,90);radius=num(z['tolerance_deg'],'tolerance',1e-7,180)
            circ=False;speed=self.bb[b]
        elif kind in ('altitude','star_altitude'):
            key='body' if kind=='altitude' else 'star'
            obj(z,{'id','kind',key,'altitude_deg','tolerance_deg'},(key,'altitude_deg','tolerance_deg'),'horizon constraint')
            if kind=='altitude':
                b=body(z[key])
                if b in ('Rahu','Ketu'):raise ValueError('node altitude not supported')
                speed=self.theta_rate+self.lb[b]+self.bb[b]+AYA_RATE
            else:
                b=normal(z[key]);star=self.stars.get(b)
                if star is None or star.mode!='FIXED_NIRAYANA_ECLIPTIC' or star.lat is None:raise ValueError('star altitude requires caller supplied nirayana ecliptic longitude AND latitude')
                speed=self.theta_rate+AYA_RATE
            args=(b,);center=num(z['altitude_deg'],'altitude',-90,90);radius=num(z['tolerance_deg'],'tolerance',1e-7,180);circ=False
        elif kind=='declination':
            obj(z,{'id','kind','body','declination_deg','tolerance_deg','basis'},('body','declination_deg','tolerance_deg','basis'),'declination observation')
            b=body(z['body']);basis=z['basis']
            if b in ('Rahu','Ketu') or basis not in ('SS_ADDITIVE','SPHERICAL_GEOCENTRIC'):
                raise ValueError('declination requires a physical graha and SS_ADDITIVE or SPHERICAL_GEOCENTRIC basis')
            args=(b,basis);center=num(z['declination_deg'],'declination',-90,90)
            radius=num(z['tolerance_deg'],'tolerance',1e-7,180);circ=False
            if basis=='SS_ADDITIVE':
                table=self.m.table/3438
                # Derivative bound of tabular inverse restricted to II.28 domain.
                inv_slope=float(np.max((np.diff(ANG)/np.diff(table))[table[:-1]<=geometry_rules.PARAMAKRANTI_JYA/3438]))
                slope=float(np.max(np.diff(table)/np.diff(ANG)))
                speed=(self.lb[b]+AYA_RATE)*slope*inv_slope*geometry_rules.PARAMAKRANTI_JYA/3438+self.bb[b]
            else:speed=self.lb[b]+AYA_RATE+self.bb[b]
            speed=speed*1.000001+1e-10
        elif kind=='obliquity':
            obj(z,{'id','kind','obliquity_deg','tolerance_deg','basis'},('obliquity_deg','tolerance_deg'),'obliquity observation')
            basis=z.get('basis','SS_TABULAR')
            if basis not in ('SS_TABULAR','SS_CONTINUOUS'):
                raise ValueError('obliquity observation requires SS_TABULAR or SS_CONTINUOUS basis')
            predicted=self.obliquity['ss_tabular_deg' if basis=='SS_TABULAR' else 'ss_continuous_deg']
            args=(basis,predicted);center=num(z['obliquity_deg'],'observed obliquity',0,90)
            radius=num(z['tolerance_deg'],'tolerance',1e-7,90);circ=False;speed=0.
            LOG.info('FIXED_OBLIQUITY_CONSTRAINT id=%s basis=%s predicted=%g observed=%g tolerance=%g compatible=%s epoch_sensitive=false',
                     id,basis,predicted,center,radius,abs(predicted-center)<=radius)
        elif kind=='local_time':
            obj(z,{'id','kind','hour','tolerance_minutes','basis'},('hour','tolerance_minutes'),'local clock constraint')
            basis=z.get('basis','LOCAL_MEAN')
            if basis not in ('LOCAL_MEAN','OUTPUT_CLOCK'):raise ValueError('invalid local time basis')
            args=(basis,);center=num(z['hour'],'hour',0,24)*15%360;radius=num(z['tolerance_minutes'],'minutes',.0001,720)/4;speed=360.;unit='clock_deg'
        elif kind=='commutation_motion':
            obj(z,{'id','kind','body','state'},('body','state'),'commutation motion constraint')
            b=body(z['body']);state=z['state']
            if b not in self.cb or state not in ('DIRECT','RETROGRADE'):raise ValueError('five SS planets and DIRECT/RETROGRADE required')
            threshold=planet_rules.THRESH[b.upper()]
            args=(b,);center=180. if state=='RETROGRADE' else 0.;radius=180-threshold if state=='RETROGRADE' else float(threshold);speed=self.cb[b]
        else:raise ValueError('unknown constraint kind: '+str(kind))
        return Constraint(id,kind,args,center,radius,circ,speed,unit)

SECTORS={'rasi','nakshatra','tithi','karana','yoga','commutation_motion'}
def passes(c,x):
    r=c.residual(x)
    return (r>=-c.radius)&(r<c.radius if c.kind in SECTORS else r<=c.radius)

class Evaluator:
    """Call-local vector calculations. No cross-request cache or mutable model."""
    def __init__(self,cfg,t):
        self.cfg=cfg;self.t=np.atleast_1d(np.asarray(t,dtype=float));self.m=cfg.m
        self._st={};self._lon={};self._lat={};self._comm={};self._aya=None;self._theta=None;self._asc=None
    def stages(self,b):
        if b not in self._st:self._st[b]=self.m.planet_stages(self.t,b)
        return self._st[b]
    def aya(self):
        if self._aya is None:self._aya=self.m.ayana(self.t)
        return self._aya
    def theta(self):
        if self._theta is None:
            self._theta=mod(self.m.mean(self.t,'Sun')+self.aya()+180+360*np.remainder(self.t,1)+self.cfg.lon-REFERENCE_LONGITUDE_DEG)
        return self._theta
    def asc(self):
        if self._asc is None:
            phi,eps,th=np.deg2rad(self.cfg.lat),np.deg2rad(self.cfg.eps),np.deg2rad(self.theta())
            x=np.cos(phi)*np.cos(th);y=np.cos(phi)*np.sin(th)*np.cos(eps)+np.sin(phi)*np.sin(eps)
            self._asc=mod(np.rad2deg(np.arctan2(x,-y)))
        return self._asc
    def lon(self,b,f='nirayana'):
        if b=='Ascendant':return mod(self.asc()-self.aya()) if f=='nirayana' else self.asc()
        if b not in self._lon:
            self._lon[b]=self.stages(b)['true'] if b in self.cfg.cb else self.m.graha(self.t,b)
        return mod(self._lon[b]+self.aya()) if f=='tropical' else self._lon[b]
    def latitude(self,b):
        if b not in self._lat:self._lat[b]=self.m.beta(self.t,b,self.stages(b) if b in self.cfg.cb else None)
        return self._lat[b]
    def commutation(self,b):
        if b not in self._comm:
            st=self.stages(b);self._comm[b]=mod(st['shighrocca']-st['after_manda'])
        return self._comm[b]
    def star_lon(self,s,f):
        return mod(s.lon+self.aya()) if f=='tropical' else np.full_like(self.t,s.lon)
    @staticmethod
    def unit(lon,lat):
        l,b=np.broadcast_arrays(np.deg2rad(lon),np.deg2rad(lat))
        return np.stack((np.cos(l)*np.cos(b),np.sin(l)*np.cos(b),np.sin(b)),axis=-1)
    @staticmethod
    def separation(u,v):
        return np.rad2deg(np.arctan2(np.linalg.norm(np.cross(u,v),axis=-1),np.sum(u*v,axis=-1)))
    def altitude(self,l,b):
        u=self.unit(l,b);x,y,z=np.moveaxis(u,-1,0);e=np.deg2rad(self.cfg.eps)
        u=np.stack((x,y*np.cos(e)-z*np.sin(e),y*np.sin(e)+z*np.cos(e)),axis=-1)
        return 90-self.separation(u,self.unit(self.theta(),self.cfg.lat))
    def value(self,c):
        a=c.args;k=c.kind
        if k in ('longitude','rasi','nakshatra'):return self.lon(*a)
        if k in ('tithi','karana','yoga'):
            moon,sun=self.lon('Moon',a[0]),self.lon('Sun',a[0])
            return mod(moon+sun if k=='yoga' else moon-sun)
        if k=='relative_longitude':return mod(self.lon(a[0],a[2])-self.lon(a[1],a[2]))
        if k=='star_conjunction':return mod(self.lon(a[0],a[2])-self.star_lon(self.cfg.stars[a[1]],a[2]))
        if k=='star_separation':
            s=self.cfg.stars[a[1]]
            return self.separation(self.unit(self.lon(a[0]),self.latitude(a[0])),self.unit(s.lon,s.lat))
        if k=='ecliptic_latitude':return self.latitude(a[0])
        if k=='altitude':return self.altitude(self.lon(a[0],'tropical'),self.latitude(a[0]))
        if k=='star_altitude':
            s=self.cfg.stars[a[0]];return self.altitude(self.star_lon(s,'tropical'),s.lat)
        if k=='declination':
            b,basis=a;l=self.lon(b,'tropical');lat=self.latitude(b)
            if basis=='SS_ADDITIVE':
                return self.m.inv(self.m.sine(l)*geometry_rules.PARAMAKRANTI_JYA/3438)+lat
            u=self.unit(l,lat);e=np.deg2rad(self.cfg.eps)
            x,y,z=np.moveaxis(u,-1,0)
            return np.rad2deg(np.arctan2(y*np.sin(e)+z*np.cos(e),np.hypot(x,y*np.cos(e)-z*np.sin(e))))
        if k=='obliquity':return np.full_like(self.t,a[1])
        if k=='local_time':
            if a[0]=='LOCAL_MEAN':off=self.cfg.lon/360
            elif self.cfg.offset is not None:off=self.cfg.offset
            elif len(self.t)==1:off=self.cfg.primary_zone.info(unix_native(float(self.t[0])))['offset_seconds']/86400
            else:off=self.cfg.offset_series.at(self.t)
            return mod(360*(np.remainder(self.t,1)+off-REFERENCE_LONGITUDE_DEG/360))
        if k=='commutation_motion':return self.commutation(a[0])
        raise AssertionError(k)

def source_replay(cfg,t):
    """Independently re-evaluate all grahas using existing rational source routes."""
    ev=Evaluator(cfg,[t]);q=Fraction.from_float(float(t))
    diffs=[];ph=ss_only.phase_state(q)
    def compare(body,field,delta):
        delta=float(delta);finite(delta,stage='source_replay',constraint=f'{body}.{field}',native_day=[t])
        diffs.append((delta,body,field))
        if cfg.trace:LOG.debug('SOURCE_REPLAY body=%s field=%s native_day=%.12f difference_deg=%.12g',body,field,t,delta)
    def compare_stage(body,field,vector,source,circular=True):
        v=float(vector);r=float(source)
        finite([v,r],stage='source_stage',constraint=f'{body}.{field}',native_day=[t,t])
        delta=abs(float(wrap(v-r))) if circular else abs(v-r)
        LOG.debug('SOURCE_STAGE body=%s field=%s native_day=%.12f vector_deg=%.12g source_deg=%.12g difference_deg=%.12g',
                  body,field,t,v,r,delta)
        compare(body,field,delta)
    for b in BODIES:
        if b in ('Rahu','Ketu'):
            lon=float(ph[b.lower()+'_deg']);lat=0.
        else:
            st=ss_only.planet_state(q,b.upper(),cfg.witness,motion_radius='TRIJYA')
            lon=float(st['true_longitude_deg']);lat=float(st['latitude_arcmin']/60)
            if cfg.trace:
                mean=st['mean_state'];stages=st['stages']
                compare_stage(b,'mean',cfg.m.mean(ev.t,b)[0],mean['mean_longitude_deg'])
                compare_stage(b,'mandocca',cfg.m.ap(ev.t,b)[0],mean['apsis_deg'])
                if mean['node_deg'] is not None:
                    compare_stage(b,'node',cfg.m.mean_node(ev.t,b)[0],mean['node_deg'])
                if b in cfg.cb:
                    v=ev.stages(b)
                    compare_stage(b,'shighrocca',v['shighrocca'][0],mean['sighrocca_deg'])
                    for key,src in (('half_shighra','first_sighra'),('half_manda','first_manda'),
                                    ('full_manda','third_manda'),('full_shighra','fourth_sighra')):
                        divisor=2 if key.startswith('half_') else 1
                        compare_stage(b,key,v[key][0],stages[src]['equation_deg']/divisor,False)
                    compare_stage(b,'intermediate',v['intermediate'][0],stages['half_corrected_longitude_deg'])
                    compare_stage(b,'after_manda',v['after_manda'][0],stages['manda_corrected_longitude_deg'])
                else:
                    compare_stage(b,'single_manda',cfg.m.mcor(cfg.m.ap(ev.t,b)-cfg.m.mean(ev.t,b),b)[0],
                                  stages['single_manda']['equation_deg'],False)
            if b in cfg.cb:
                a=float(st['stages']['fourth_sighra']['argument_deg']%360)
                compare(b,'commutation',abs(float(wrap(a-ev.commutation(b)[0]))));ev._comm[b]=np.array([a])
        compare(b,'longitude',abs(float(wrap(lon-ev.lon(b)[0]))))
        compare(b,'latitude',abs(lat-ev.latitude(b)[0]))
        ev._lon[b]=np.array([lon]);ev._lat[b]=np.array([lat])
    aya_q=ss_only.ayanamsa(q,first_correction='ADD' if cfg.sign==1 else 'SUBTRACT')['ayanamsa_deg']
    aya=float(aya_q)
    compare('frame','ayana',abs(aya-ev.aya()[0]));ev._aya=np.array([aya])
    # Replay declared declination semantics independently of the candidate
    # vector path. The source approximation and spherical rotation are
    # deliberately not asserted equal.
    for c in cfg.constraints:
        if c.kind!='declination':continue
        b,basis=c.args
        st=ss_only.planet_state(q,b.upper(),cfg.witness,motion_radius='TRIJYA')
        if basis=='SS_ADDITIVE':
            ref=planet_rules.declination(st['true_longitude_deg'],aya_q,st['latitude_arcmin'],
                                        ss_only.wkey(cfg.witness))['source_true_declination_deg']
        else:
            l,bt,e=map(math.radians,(float(st['true_longitude_deg']+aya_q),float(st['latitude_arcmin']/60),cfg.eps))
            z=math.sin(bt)*math.cos(e)+math.cos(bt)*math.sin(e)*math.sin(l)
            # Use a stable scalar spherical evaluation even at a pole.
            xy=math.hypot(math.cos(bt)*math.cos(l),math.cos(bt)*math.sin(l)*math.cos(e)-math.sin(bt)*math.sin(e))
            ref=math.degrees(math.atan2(z,xy))
        compare(b,'declination_'+basis,abs(float(ref)-float(ev.value(c)[0])))
    # Local spherical geometry is evaluated on replayed source longitudes,
    # not claimed as independent authentication of horizon observations.
    maxdiff,body,field=max(diffs)
    if maxdiff>NUMERIC_GUARD:
        LOG.error('SOURCE_REPLAY_MISMATCH body=%s field=%s native_day=%.12f difference_deg=%.12g limit_deg=%g',
                  body,field,t,maxdiff,NUMERIC_GUARD)
        raise ArithmeticError(f'source replay disagrees with vector kernel: {body}.{field} by {maxdiff} deg')
    return ev,maxdiff

def merge_intervals(parts):
    if not parts:return []
    items=np.concatenate(parts,axis=0) if isinstance(parts[0],np.ndarray) else np.asarray(parts)
    if not len(items):return []
    items=items[np.argsort(items[:,0],kind='stable')]
    result=[]
    for lo,hi in items:
        if result and lo<=result[-1][1]:result[-1][1]=max(result[-1][1],float(hi))
        else:result.append([float(lo),float(hi)])
    return result

def _groups(confirmed,boundary):
    seq=sorted([(a,b,True) for a,b in confirmed]+[(a,b,False) for a,b in boundary])
    groups=[]
    for a,b,c in seq:
        if groups and a<=groups[-1]['hi']:
            g=groups[-1];g['hi']=max(g['hi'],b)
        else:
            g={'lo':a,'hi':b,'confirmed':[],'boundary':[]};groups.append(g)
        g['confirmed' if c else 'boundary'].append([a,b])
    return groups

def _screen(cfg,telemetry=None):
    """Interval branch and bound. No sampled-only exclusion, even across wrap."""
    if telemetry:telemetry.mark('birth_interval_screen')
    # Coarsen extreme user cell counts to avoid allocating an unbounded grid.
    clock_diagnostic=None
    if cfg.strategy=='SECTOR_CLOCK':
        from .phase_clock import prepare, initial_cells
        if telemetry:telemetry.mark('birth_phase_clock')
        ranges,clock_diagnostic=prepare(cfg)
        pending,cell_actual=initial_cells(ranges,cfg.cell)
        n=len(pending)
        if telemetry:telemetry.mark('birth_true_interval_refinement')
    else:
        n=min(250000,max(1,math.ceil((cfg.end-cfg.start)/cfg.cell)))
        edges=np.linspace(cfg.start,cfg.end,n+1)
        pending=np.stack((edges[:-1],edges[1:]),axis=-1)
        cell_actual=(cfg.end-cfg.start)/n
    accepted=[];boundary=[];not_screened=[]
    stats={'initial_cells':n,'initial_cell_days_actual':cell_actual,
           'evaluated_intervals':0,'rejected_intervals':0,'confirmed_intervals':0,
           'boundary_intervals':0,'subdivided_intervals':0,'waves':0,'constraint_evaluations':{c.id:0 for c in cfg.constraints}}
    if clock_diagnostic is not None:stats['phase_clock']=clock_diagnostic
    by_cost=lambda item:item[0].speed/max(item[0].radius,1e-10)
    # Geometry relationships are tested first, then the original observations.
    order=(sorted([(c,True) for c in cfg.geometry_pairs],key=by_cost)+
           sorted([(c,False) for c in cfg.constraints],key=by_cost))
    trace=IntervalTrace(order) if cfg.trace else None
    if cfg.geometry:
        stats['geometry_prefilter']={'derived_constraints':len(cfg.geometry_pairs),'excluded_intervals':0,'evaluations':{c.id:0 for c in cfg.geometry_pairs}}
    while len(pending):
        stats['waves']+=1;nextlevel=[]
        LOG.debug('interval wave=%d pending=%d screened=%d budget=%d',stats['waves'],len(pending),stats['evaluated_intervals'],cfg.budget)
        available=cfg.budget-stats['evaluated_intervals']
        if available<len(pending):
            not_screened.append(pending[max(0,available):]);pending=pending[:max(0,available)]
        for start in range(0,len(pending),8192):
            seg=pending[start:start+8192]
            stats['evaluated_intervals']+=len(seg)
            mid=seg[:,0]+(seg[:,1]-seg[:,0])/2;half=np.maximum(mid-seg[:,0],seg[:,1]-mid)
            ev=Evaluator(cfg,mid);alive=np.ones(len(seg),dtype=bool);inside=np.ones(len(seg),dtype=bool)
            # Reuse evaluations on the whole chunk, skipping later constraints
            # only when every interval in that chunk has already been excluded.
            for c,derived in order:
                if not np.any(alive):break
                values=ev.value(c)
                finite(values,stage='true_position',constraint=c.id,native_day=mid)
                d=np.abs(c.residual(values))
                if derived:stats['geometry_prefilter']['evaluations'][c.id]+=len(seg)
                else:stats['constraint_evaluations'][c.id]+=len(seg)
                excursion=np.zeros_like(half) if c.kind=='obliquity' else c.speed*half+NUMERIC_GUARD
                dmin=dmax=d
                if cfg.offset_series is not None and c.kind=='local_time' and c.args==('OUTPUT_CLOCK',):
                    # Bound every potentially active offset at a clock jump;
                    # using just midpoint offset could lose a repeated hour.
                    dmin,dmax=cfg.offset_series.clock_distances(seg[:,0],seg[:,1],mid,c.center,d)
                    finite(dmin,stage='clock_bounds_min',constraint=c.id,native_day=mid)
                    finite(dmax,stage='clock_bounds_max',constraint=c.id,native_day=mid)
                if c.circular and c.radius==180 and c.kind not in SECTORS:continue
                rejected=alive & (dmin-excursion>c.radius)
                if trace is not None:trace.record(c,derived,alive,rejected,seg,mid,values,dmin,excursion)
                if derived:
                    stats['geometry_prefilter']['excluded_intervals']+=int(np.sum(rejected))
                    alive &= ~rejected
                else:
                    alive &= dmin-excursion<=c.radius
                    inside &= (dmax<=c.radius if c.kind=='obliquity' else dmax+excursion<c.radius)
            valid=alive&inside
            if np.any(valid):accepted.append(seg[valid])
            ambiguous=alive&~inside
            leaf=ambiguous&((seg[:,1]-seg[:,0]<=cfg.res)|(mid<=seg[:,0])|(mid>=seg[:,1]))
            if np.any(leaf):boundary.append(seg[leaf])
            split=ambiguous&~leaf
            if np.any(split):
                nextlevel.append(np.stack((seg[split,0],mid[split]),axis=-1))
                nextlevel.append(np.stack((mid[split],seg[split,1]),axis=-1))
            stats['rejected_intervals']+=int(np.sum(~alive));stats['confirmed_intervals']+=int(np.sum(valid))
            stats['boundary_intervals']+=int(np.sum(leaf));stats['subdivided_intervals']+=int(np.sum(split))
        pending=np.concatenate(nextlevel,axis=0) if nextlevel else np.empty((0,2))
        if stats['evaluated_intervals']>=cfg.budget:
            if len(pending):not_screened.append(pending)
            break
    if trace is not None:
        stats['true_gate_trace']=trace.finish(stats['rejected_intervals'])
        # Even a no-match request has source-stage spot checks. Bound their
        # number independently of interval count, and do not change pruning.
        checks=[];seen=set()
        for gate in stats['true_gate_trace']['gates']:
            example=gate['closest_certified_rejection']
            if example is None:continue
            t=example['mid_native_day']
            if t in seen:continue
            if len(checks)>=8:break
            seen.add(t);_,diff=source_replay(cfg,t)
            checks.append({'gate_id':gate['id'],'derived_relationship':gate['derived_relationship'],
                           'native_day':t,'max_source_replay_difference_arcsec':diff*3600})
            LOG.info('REJECTED_SAMPLE_REPLAY id=%s native_day=%.12f max_difference_arcsec=%.12g',
                     gate['id'],t,diff*3600)
        stats['true_gate_trace']['rejected_sample_source_replays']=checks
    if not_screened:LOG.warning('SEARCH_BUDGET_EXHAUSTED strategy=%s nodes=%d budget=%d',cfg.strategy,stats['evaluated_intervals'],cfg.budget)
    return merge_intervals(accepted),merge_intervals(boundary),merge_intervals(not_screened),stats

def interval(cfg,a,b,rich=False):
    result={'start_native_day':a,'end_native_day':b,'start_local':cfg.local_label(a),
            'end_local':cfg.local_label(b),'duration_seconds':(b-a)*86400}
    if rich:result.update(start_time_conversions=cfg.output.convert(a),end_time_conversions=cfg.output.convert(b))
    return result

def _rank(cfg,groups):
    # Use the midpoint of the broadest proven interval, otherwise the midpoint
    # of the unresolved component. The midpoint is a representative, not a fit
    # optimum or a probability. Rank supported representatives first.
    points=np.array([(lambda p:p[0]+(p[1]-p[0])/2)(
        max(g['confirmed'],key=lambda v:v[1]-v[0]) if g['confirmed'] else (g['lo'],g['hi'])) for g in groups])
    scores=np.empty(len(groups));sampled=np.empty(len(groups),dtype=bool)
    for i in range(0,len(points),8192):
        sl=slice(i,i+8192);ev=Evaluator(cfg,points[sl]);res=[];ok=[]
        for c in cfg.constraints:
            x=ev.value(c);finite(x,stage='ranking',constraint=c.id,native_day=points[sl]);res.append((c.residual(x)/c.radius)**2);ok.append(passes(c,x))
        scores[sl]=np.sqrt(np.mean(res,axis=0));sampled[sl]=np.all(ok,axis=0)
    return points,scores,sampled,sorted(range(len(groups)),key=lambda i:(not bool(groups[i]['confirmed']),not bool(sampled[i]),scores[i],points[i]))

def solve(cfg,telemetry=None):
    pregeometry=None
    if cfg.geometry:
        if telemetry:telemetry.mark('birth_observed_geometry')
        from .sky_geometry import observed_geometry, candidate_geometry
        pregeometry=observed_geometry(cfg)
    confirmed,boundary,pending,stats=_screen(cfg,telemetry)
    if telemetry:telemetry.mark('birth_candidate_ranking')
    groups=_groups(confirmed,boundary)
    points,scores,sampled,rank=_rank(cfg,groups)
    results=[]
    for i in rank[cfg.page:cfg.page+cfg.limit]:
        g=groups[i];t=float(points[i]);ev,diff=source_replay(cfg,t)
        details=[];all_pass=True
        for c in cfg.constraints:
            x=float(ev.value(c)[0]);finite(x,stage='candidate_replay',constraint=c.id,native_day=[t]);r=float(c.residual(x));ok=bool(passes(c,x));all_pass &=ok
            row={'id':c.id,'kind':c.kind,'arguments':list(c.args),'predicted':x,'target_center':c.center,
                 'half_width':c.radius,'residual':r,'unit':c.unit,'matches':ok}
            if c.kind=='local_time':row.update(predicted_hour=x/15,residual_minutes=r*4)
            if c.kind.startswith('star_') and c.kind!='star_altitude':
                row['star_coordinate_mode']=cfg.stars[c.args[1]].mode
            details.append(row)
        if g['confirmed'] and not all_pass:
            LOG.error('CONFIRMED_REPLAY_REJECTION native_day=%.12f constraints=%s',t,[r['id'] for r in details if not r['matches']])
            raise ArithmeticError('confirmed component failed source replay')
        state='CONFIRMED_INTERVAL' if g['confirmed'] else 'SAMPLED_MATCH' if all_pass else 'BOUNDARY_UNRESOLVED'
        chart={}
        for b in BODIES:
            lon=float(ev.lon(b)[0])
            chart[b]={'nirayana_longitude_deg':lon,'tropical_longitude_deg':float(ev.lon(b,'tropical')[0]),
                      'latitude_deg':float(ev.latitude(b)[0]) if b not in ('Rahu','Ketu') else None,
                      'rasi':SIGN_NAMES[int(lon/30)%12],'nakshatra':NAKS[int(lon/(360/27))%27],
                      'pada':int(lon/(360/108))%4+1}
        moon,sun=ev.lon('Moon')[0],ev.lon('Sun')[0]
        asc_ok=abs(cfg.lat)+cfg.eps<90-1e-4
        results.append({'rank':cfg.page+len(results)+1,'status':state,
            'candidate_window':interval(cfg,g['lo'],g['hi'],rich=True),
            'confirmed_intervals':[interval(cfg,*p) for p in g['confirmed']],
            'unresolved_boundary_intervals':[interval(cfg,*p) for p in g['boundary']],
            'representative_native_day':t,'birth_local':cfg.local_label(t),'birth_reference_zero_offset':label(t),
            'time_conversions':cfg.output.convert(t),
            'normalized_residual_rms':float(np.sqrt(np.mean([(r['residual']/r['half_width'])**2 for r in details]))),
            'all_constraints_match_at_representative':all_pass,'source_replay_max_difference_arcsec':diff*3600,
            'constraints':details,'grahas':chart,
            'ascendant_nirayana_deg':float(ev.lon('Ascendant')[0]) if asc_ok else None,
            'ayanamsa_deg':float(ev.aya()[0]),
            'tithi':int(mod(moon-sun)/12)+1,'karana':int(mod(moon-sun)/6)+1,
            'yoga':int(mod(moon+sun)/(360/27))+1})
        if cfg.geometry:results[-1]['sky_geometry']=candidate_geometry(cfg,ev)
        if cfg.strategy=='SECTOR_CLOCK':
            from .phase_clock import candidate_clock
            results[-1]['sector_clock']=candidate_clock(cfg,ev,t)
    proven=sum(bool(g['confirmed']) for g in groups)
    status=('SEARCH_BUDGET_EXHAUSTED' if pending else 'NO_MATCH_WITHIN_MODEL' if not groups else
            'FEASIBLE_UNIQUE_WINDOW' if len(groups)==1 and proven else
            'MULTIPLE_CANDIDATE_WINDOWS' if len(groups)>1 else 'BOUNDARY_UNRESOLVED')
    LOG.info('birth workflow status=%s nodes=%d confirmed_windows=%d boundary_only=%d unscreened_intervals=%d',status,stats['evaluated_intervals'],proven,len(groups)-proven,len(pending))
    if telemetry:telemetry.mark('birth_response')
    out={'profile':PROFILE,'status':status,'search_complete':not pending,
            'candidate_window_count':len(groups),'confirmed_window_count':proven,
            'boundary_only_window_count':len(groups)-proven,'representative_sample_match_count':int(np.sum(sampled)),
            'search_window':interval(cfg,cfg.start,cfg.end,rich=True),'window_basis':cfg.window_basis,'window_calendar':cfg.window_calendar,
            'window_end_inclusive_in_native_day_space':True,'conversion_metadata':cfg.output.metadata(),
            'result_offset':cfg.page,'results_returned':len(results),'results':results,
            'budget_unscreened_intervals_count':len(pending),
            'budget_unscreened_days':sum(b-a for a,b in pending),
            'budget_unscreened_preview':[interval(cfg,*p) for p in pending[:20]],
            'resolution_seconds':cfg.res*86400,'diagnostics':stats,
            'model':{'witness':cfg.witness,'ayana_sign':cfg.sign,'reference_longitude_deg':REFERENCE_LONGITUDE_DEG,
                     'latitude_deg':cfg.lat,'longitude_deg':cfg.lon,'fixed_obliquity_deg':cfg.eps,
                     'obliquity_is_epoch_constraint':False,'obliquity_derivation':cfg.obliquity,
                     'coordinate_system':cfg.coordinate_system,'default_zodiac':cfg.default_frame,
                     'obliquity_compatibility':[{'id':c.id,'basis':c.args[0],'model_deg':c.args[1],
                         'observed_deg':c.center,'tolerance_deg':c.radius,'residual_deg':c.args[1]-c.center,
                         'compatible_all_epochs':bool(passes(c,c.args[1]))} for c in cfg.constraints if c.kind=='obliquity'],
                     'clock':cfg.clock,'timezone':cfg.primary_zone.name,'offset_minutes':cfg.offset*1440 if cfg.offset is not None else None,
                     'calendar':'PROLEPTIC_GREGORIAN_ASTRONOMICAL_YEAR','epoch_jd_zero_offset':EPOCH_JD,
                     'horizon':'GEOCENTRIC_SPHERICAL_GEOMETRY_NO_REFRACTION_OR_PARALLAX',
                     'stars':[vars(s) for s in cfg.stars.values()]},
            'qualifications':['Native SS mean-civil model only; no modern ephemeris, fitted rates or historical time correction.',
              'Fixed obliquity is geometry, not an inferred epoch. An obliquity observation is a model-compatibility check at all epochs. Star coordinates are held fixed; SS VIII polar proxies are not ecliptic positions.',
              'Sector ownership is half-open at representative points; boundary uncertainty is retained at the requested numerical resolution.',
              'Literal commutation retrograde is not the derivative of physical longitude. The interval search uses analytic speed bounds and a numeric guard.',
              'A unique feasible window is conditional on input, witness, model and search range; it is not a certified historical birth date.',
              'Calendar and clock labels are model conversions; modern IANA rules are not proof of historical civil time, and BCE named offsets are extrapolations. Representative and ranking are not probabilities.',
              'Independent source-path replay checks arithmetic, not real-sky observational accuracy.']}
    if cfg.geometry:out['observed_geometry']=pregeometry
    if cfg.strategy=='SECTOR_CLOCK':out['solver_strategy']=cfg.strategy
    return out

def run_birth_workflow(req,telemetry=None):
    if telemetry:telemetry.mark('birth_validate_input')
    try:
        cfg=Config(req)
    except (ValueError,TypeError) as exc:
        LOG.warning('REQUEST_VALIDATION_FAILED type=%s message=%s',type(exc).__name__,exc)
        raise
    LOG.info('birth workflow profile=%s witness=%s strategy=%s ayana_sign=%d search_days=%.3f constraints=%d resolution_seconds=%g trace=%s',
             PROFILE,cfg.witness,cfg.strategy,cfg.sign,cfg.end-cfg.start,len(cfg.constraints),cfg.res*86400,cfg.trace)
    try:
        return solve(cfg,telemetry)
    except Exception:
        LOG.exception('BIRTH_WORKFLOW_INTERNAL_FAILURE strategy=%s witness=%s ayana_sign=%d',cfg.strategy,cfg.witness,cfg.sign)
        raise
