"""Civil labels and reversible time conversions on the frozen SS native axis.

Astronomical year numbering and proleptic calendars, including BCE.
IANA clock data is a versioned presentation/input layer, not an astronomy model.
A model day is exactly 86400 seconds; no leap-second or delta-T correction.
"""
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from fractions import Fraction
from functools import lru_cache
from importlib.resources import files
from io import BytesIO
import math
import re
import struct
from zoneinfo import ZoneInfo
import numpy as np
import tzdata

from native_model import EPOCH
from .birth_calendar import jdn, gregorian, REFERENCE_LONGITUDE_DEG
from .epoch_rules import KALI_DAYS

Q=Fraction
DAY=86400
EPOCH_Q=Q(EPOCH)-Q(1,2)-Q(str(REFERENCE_LONGITUDE_DEG))/360
UNIX_JDN=jdn(1970,1,1)
UNIX_JD=Q(UNIX_JDN)-Q(1,2)
UNIX_NATIVE=UNIX_JD-EPOCH_Q
CALENDARS=('GREGORIAN','JULIAN','SS_AHARGANA')
FIXED={'UTC':0,'UT':0,'GMT':0,'IST':19800,'EST':-18000,'EDT':-14400,
       'CST':-21600,'CDT':-18000,'MST':-25200,'MDT':-21600,
       'PST':-28800,'PDT':-25200}
TZDB_VERSION=tzdata.IANA_VERSION
TZDB_PACKAGE_VERSION=tzdata.__version__
ZONE_NAMES=frozenset(files('tzdata').joinpath('zones').read_text().splitlines())

def rational(x,name):
    if isinstance(x,bool):raise ValueError(name+' must be finite numeric')
    try:
        if isinstance(x,float) and not math.isfinite(x):raise ValueError()
        return Q(str(x)) if not isinstance(x,Q) else x
    except (ValueError,TypeError,ZeroDivisionError,OverflowError):
        raise ValueError(name+' must be finite numeric') from None

def exact_native(t):
    return Q.from_float(t) if isinstance(t,float) else rational(t,'native_day')

def unix_native(t):
    return (exact_native(t)-UNIX_NATIVE)*DAY

def native_unix(s):
    return UNIX_NATIVE+Q(s)/DAY

def julian_jdn(year,month,day):
    a=(14-month)//12;y=year+4800-a;m=month+12*a-3
    return day+(153*m+2)//5+365*y+y//4-32083

def julian(j):
    c=j+32082;d=(4*c+3)//1461;e=c-(1461*d)//4;m=(5*e+2)//153
    return d-4800+m//10,m+3-12*(m//10),e-(153*m+2)//5+1

def calendar_jdn(calendar,y,m,d):
    if calendar not in ('GREGORIAN','JULIAN'):raise ValueError('calendar must be GREGORIAN or JULIAN')
    if any(type(x) is not int for x in (y,m,d)) or not -100000<=y<=100000 or not 1<=m<=12 or not 1<=d<=31:
        raise ValueError('invalid civil date (astronomical year -100000..100000)')
    forward,back=(jdn,gregorian) if calendar=='GREGORIAN' else (julian_jdn,julian)
    n=forward(y,m,d)
    if back(n)!=(y,m,d):raise ValueError('invalid day in selected calendar')
    return n

def parts(seconds,calendar='GREGORIAN'):
    s=Q(seconds);d=s//DAY
    y,m,dd=(gregorian if calendar=='GREGORIAN' else julian)(UNIX_JDN+d)
    h,r=divmod(s-d*DAY,3600);mi,sec=divmod(r,60)
    return y,m,dd,int(h),int(mi),sec

def label_seconds(seconds,calendar,precision):
    scale=10**precision
    s=Q(round(Q(seconds)*scale),scale)
    y,m,d,h,mi,sec=parts(s,calendar)
    si=int(sec);frac=round((sec-si)*scale)
    clock=f'{h:02d}:{mi:02d}:{si:02d}'+(f'.{frac:0{precision}d}' if precision else '')
    ys=f'{y:04d}' if y>=0 else '-'+f'{-y:04d}'
    return {'calendar':calendar,'astronomical_year':y,'year':y if y>0 else 1-y,
            'era':'CE' if y>0 else 'BCE','month':m,'day':d,'time':clock,
            'iso_astronomical':f'{ys}-{m:02d}-{d:02d}T{clock}'}

def time_parts(value):
    if not isinstance(value,str):raise ValueError('time must be HH:MM[:SS[.ffffff]]')
    match=re.fullmatch(r'(\d{2}):(\d{2})(?::(\d{2})(?:\.(\d{1,6}))?)?',value)
    if not match:raise ValueError('time must be HH:MM[:SS[.ffffff]]')
    h,m,s,f=match.groups();h,m,s=int(h),int(m),int(s or 0)
    if h>23 or m>59 or s>59:raise ValueError('invalid time; leap seconds are not represented')
    return Q(h*3600+m*60+s)+(Q(int(f),10**len(f)) if f else 0)

def offset_string(offset):
    s=Q(offset);sgn='+' if s>=0 else '-';s=Q(round(abs(s)*10**9),10**9)
    h,r=divmod(s,3600);m,sec=divmod(r,60)
    out=f'{sgn}{int(h):02d}:{int(m):02d}'
    if sec:
        out+=f':{int(sec):02d}'
        if sec.denominator!=1:out+=f'{float(sec%1):.9f}'[1:].rstrip('0')
    return out

def hms(value):
    m=re.fullmatch(r'([+-]?)(\d{1,3})(?::(\d{2})(?::(\d{2}))?)?',value)
    if not m:raise ValueError('invalid TZif offset')
    sign,h,mi,s=m.groups();mi=int(mi or 0);s=int(s or 0)
    if mi>=60 or s>=60:raise ValueError('invalid TZif minutes/seconds')
    return (-1 if sign=='-' else 1)*(int(h)*3600+mi*60+s)

def tzif(raw):
    """Read TZif transition UTC seconds, offset types and POSIX footer (RFC 9636).
    The pinned package supplies TZif; Python ZoneInfo independently reads it for labels.
    """
    def header(pos):
        if raw[pos:pos+4]!=b'TZif':raise ValueError('invalid TZif magic')
        return raw[pos+4:pos+5],struct.unpack_from('>6I',raw,pos+20)
    def size(counts,word):
        g,s,l,n,t,c=counts
        return n*word+n+t*6+c+l*(word+4)+s+g
    version,counts=header(0);pos=44;word=4
    if version in (b'2',b'3',b'4'):
        pos+=size(counts,4);_,counts=header(pos);pos+=44;word=8
    g,s,l,n,t,c=counts
    times=struct.unpack_from('>'+('q' if word==8 else 'i')*n,raw,pos);idx=raw[pos+n*word:pos+n*(word+1)]
    typepos=pos+n*(word+1)
    offsets=tuple(struct.unpack_from('>i',raw,typepos+i*6)[0] for i in range(t))
    trailer=raw[pos+size(counts,word):]
    footer=trailer.strip(b'\n').decode('ascii') if trailer else ''
    return times,tuple(offsets[i] for i in idx),offsets,footer

_ABBR=r'(?:<[+-]?[A-Za-z0-9]+>|[A-Za-z]{3,})'
_HMS=r'[+-]?\d{1,3}(?::\d{2}(?::\d{2})?)?'
_POSIX=re.compile(rf'^({_ABBR})({_HMS})(?:({_ABBR})({_HMS})?,([^,]+),([^,]+))?$')

@dataclass(frozen=True)
class Tail:
    std:int
    dst:int|None=None
    start:str|None=None
    end:str|None=None
    def changes(self,year):
        if self.dst is None:return []
        return [(rule_utc(year,self.start,self.std,self.std),self.dst),
                (rule_utc(year,self.end,self.std,self.dst),self.std)]

def parse_tail(footer):
    if not footer:return None
    m=_POSIX.fullmatch(footer)
    if not m:raise ValueError('unsupported TZif recurrence: '+footer)
    _,st,dst,ds,start,end=m.groups();std=-hms(st)
    return Tail(std,(-hms(ds) if ds else std+3600) if dst else None,start,end)

def rule_utc(year,rule,std,before):
    day,sep,time=rule.partition('/');time=time if sep else '2'
    basis=time[-1] if time[-1] in 'wsugz' else 'w'
    if time[-1] in 'wsugz':time=time[:-1]
    seconds=hms(time)
    if day.startswith('M'):
        month,week,dow=map(int,day[1:].split('.'))
        n=jdn(year,month,1);first=(n+1)%7 # Sunday=0, Monday=1
        d=1+(dow-first)%7+7*(week-1)
        next_month=jdn(year+1,1,1) if month==12 else jdn(year,month+1,1)
        if n+d-1>=next_month:d-=7
        jd=n+d-1
    elif day.startswith('J'):
        n=int(day[1:]);leap=jdn(year,3,1)-jdn(year,2,1)==29
        jd=jdn(year,1,1)+n-1+int(leap and n>=60)
    else:jd=jdn(year,1,1)+int(day)
    off=0 if basis in 'ugz' else std if basis=='s' else before
    return (jd-UNIX_JDN)*DAY+seconds-off

@dataclass(frozen=True)
class Zone:
    name:str
    fixed:Q|None=None
    zi:ZoneInfo|None=None
    times:tuple=()
    after:tuple=()
    offsets:tuple=()
    tail:Tail|None=None
    def possible_offsets(self):
        if self.fixed is not None:return (self.fixed,)
        return tuple(sorted(set(self.offsets+(tuple(v for v in (self.tail.std,self.tail.dst) if v is not None) if self.tail else ()))))
    def info(self,utc):
        s=Q(utc)
        if self.fixed is not None:
            return {'offset_seconds':float(self.fixed),'abbreviation':self.name,'is_dst':None,'fold':0,
                    'clock_status':'LOCAL_MEAN_TIME_CONVENTION' if self.name in ('LOCAL_MEAN_TIME','LMT') else 'FIXED_OFFSET_CONVENTION',
                    'historical_civil_time_verified':False}
        y,m,d,h,mi,sec=parts(s)
        # Use equivalent Gregorian years for date ranges datetime cannot represent.
        # The early projection is before every explicit transition in the pinned DB;
        # late dates use equivalent years in the recurring Gregorian 400-year cycle.
        yy=y if 2<=y<=9998 else ((400 if y<2 else 2400)+y%400)
        # The zone is queried at the floor microsecond, never rounded across a transition.
        dt=datetime(yy,m,d,h,mi,int(sec),int((sec%1)*1000000),tzinfo=timezone.utc).astimezone(self.zi)
        projected=yy!=y
        if self.times and s<self.times[0]:status='EXTRAPOLATED_PRE_TRANSITION'
        elif y<1970:status='TZDB_PRE_1970_LIMITED' if self.times else 'EXTRAPOLATED_PRE_TRANSITION'
        elif self.tail and (not self.times or s>self.times[-1]):status='TZDB_RECURRING_OR_FIXED_RULE'
        else:status='TZDB_TRANSITION_DATA'
        return {'offset_seconds':dt.utcoffset().total_seconds(),'abbreviation':dt.tzname(),
                'is_dst':bool(dt.dst()),'fold':dt.fold,'clock_status':status,
                'calendar_cycle_projection':projected,'historical_civil_time_verified':False}
    def changes(self,lo,hi):
        """Every offset transition in a closed UTC-second interval."""
        if self.fixed is not None:return []
        result=[(t,o) for t,o in zip(self.times,self.after) if lo<=t<=hi]
        if self.tail and self.tail.dst is not None:
            a=parts(lo)[0]-1;b=parts(hi)[0]+1
            for y in range(a,b+1):
                result.extend((t,o) for t,o in self.tail.changes(y)
                              if lo<=t<=hi and (not self.times or t>self.times[-1]))
        return sorted(result)
    def from_wall(self,wall,fold=None):
        if self.fixed is not None:
            if fold is not None and (type(fold) is not int or fold!=0):raise ValueError('fold=1 requires a repeated local time')
            return Q(wall)-self.fixed
        # Enumerate all possible offsets, then round-trip to reject gaps.
        choices=[]
        for off in self.possible_offsets():
            utc=Q(wall)-off
            actual=rational(self.info(utc)['offset_seconds'],'offset')
            if actual==off:choices.append(utc)
        choices=sorted(set(choices))
        if not choices:raise ValueError('nonexistent local civil time (clock gap) in '+self.name)
        if len(choices)>1:
            if type(fold) is not int or fold not in (0,1):raise ValueError('ambiguous local civil time; specify fold 0 (earlier) or 1 (later)')
            if len(choices)!=2:raise ValueError('more than two mappings; use explicit fixed offset')
            return choices[fold]
        if fold is not None and (type(fold) is not int or fold!=0):raise ValueError('fold=1 requires a repeated local time')
        return choices[0]

@lru_cache(maxsize=128)
def named_zone(name):
    if name not in ZONE_NAMES:raise ValueError('unknown IANA timezone: '+name)
    data=files('tzdata').joinpath('zoneinfo',*name.split('/')).read_bytes()
    times,after,offsets,footer=tzif(data)
    return Zone(name,zi=ZoneInfo.from_file(BytesIO(data),key=name),times=times,after=after,offsets=offsets,tail=parse_tail(footer))

def clock_zone(name,longitude=None):
    if not isinstance(name,str):raise ValueError('timezone must be a string')
    if name in FIXED:return Zone(name,Q(FIXED[name]))
    if name in ('LOCAL_MEAN_TIME','LMT'):
        if longitude is None:raise ValueError('LOCAL_MEAN_TIME requires longitude_deg')
        lon=rational(longitude,'longitude_deg')
        if not -180<=lon<=180:raise ValueError('longitude_deg outside range')
        return Zone(name,lon*240)
    match=re.fullmatch(r'UTC([+-])(\d{2}):(\d{2})(?::(\d{2}(?:\.\d{1,9})?))?',name)
    if match:
        sign,h,m,s=match.groups();h,m,s=int(h),int(m),Q(s or 0)
        if h>14 or m>59 or s>59 or (h==14 and (m or s)):raise ValueError('fixed timezone outside +/-14:00')
        return Zone(name,Q((-1 if sign=='-' else 1)*(h*3600+m*60+s)))
    return named_zone(name)

def location_clock(loc):
    if 'timezone' in loc and 'utc_offset_minutes' in loc:raise ValueError('provide timezone OR utc_offset_minutes, not both')
    if 'utc_offset_minutes' in loc:
        off=rational(loc['utc_offset_minutes'],'utc_offset_minutes')*60
        if not -50400<=off<=50400:raise ValueError('UTC offset outside +/-14:00')
        return Zone('UTC'+offset_string(off),off)
    return clock_zone(loc.get('timezone','LOCAL_MEAN_TIME'),loc.get('longitude_deg'))

class OffsetSeries:
    """Vectorized offset lookup plus conservative transition crossing bounds."""
    def __init__(self,zone,start,end):
        lo,hi=unix_native(float(start))-DAY,unix_native(float(end))+DAY
        changes=zone.changes(lo,hi)
        self.times=np.array([float(native_unix(t)) for t,_ in changes],dtype=float)
        self.offsets=np.array([zone.info(lo)['offset_seconds']]+[o for _,o in changes],dtype=float)/DAY
        self.zone=zone
    def at(self,t):
        return self.offsets[np.searchsorted(self.times,t,side='right')]
    def transition_indices(self,lo,hi):
        # Float conversion of a transition may round either way. Retain a
        # small guard band so no interval spanning an offset jump is certified.
        guard=2e-9
        return (np.searchsorted(self.times,lo-guard,side='left'),np.searchsorted(self.times,hi+guard,side='right'))
    def clock_distances(self,lo,hi,mid,center,distance):
        left,right=self.transition_indices(lo,hi)
        low=distance.copy();high=distance.copy()
        # Evaluate the continuous clock at the midpoint under every offset
        # that may be active in the interval, then apply the time-rate bound.
        for i in np.flatnonzero(right>left):
            shifted=360*(np.remainder(mid[i],1)+self.offsets[left[i]:right[i]+1]-REFERENCE_LONGITUDE_DEG/360)
            r=np.abs(np.remainder(shifted-center+180,360)-180)
            low[i]=min(low[i],float(np.min(r)));high[i]=max(high[i],float(np.max(r)))
        return low,high

def parse_instant(value,default_zone,longitude=None):
    if not isinstance(value,dict):raise ValueError('instant must be an object')
    if set(value)=={'native_day'} or (set(value)=={'calendar','native_day'} and value['calendar']=='SS_AHARGANA'):
        t=rational(value['native_day'],'native_day')
    elif set(value)=={'calendar','elapsed_kali_civil_days'} and value['calendar']=='SS_AHARGANA':
        t=rational(value['elapsed_kali_civil_days'],'elapsed_kali_civil_days')
    elif set(value)=={'julian_date'}:
        t=rational(value['julian_date'],'julian_date')-EPOCH_Q
    else:
        allowed={'calendar','year','month','day','time','datetime','timezone','fold'}
        if set(value)-allowed:raise ValueError('unexpected civil instant fields')
        cal=value.get('calendar','GREGORIAN')
        tz=value.get('timezone');fold=value.get('fold')
        if 'datetime' in value:
            if set(value)&{'year','month','day','time'}:raise ValueError('use datetime OR separate date fields')
            raw=value['datetime']
            if not isinstance(raw,str):raise ValueError('datetime must be text')
            m=re.fullmatch(r'([+-]?\d{4,6})-(\d{2})-(\d{2})[T ](\d{2}:\d{2}(?::\d{2}(?:\.\d{1,6})?)?)(Z|[+-]\d{2}:\d{2}(?::\d{2}(?:\.\d{1,9})?)?)?',raw)
            if not m:raise ValueError('invalid astronomical ISO-like datetime')
            y,mo,d,clock,suffix=m.groups();y,mo,d=int(y),int(mo),int(d)
            if suffix:
                if tz is not None:raise ValueError('datetime offset and named timezone are mutually exclusive')
                tz='UTC' if suffix=='Z' else 'UTC'+suffix
        else:
            if not {'year','month','day'}<=set(value):raise ValueError('provide civil date or native_day or julian_date')
            y,mo,d=value['year'],value['month'],value['day'];clock=value.get('time','00:00:00')
        wall=(calendar_jdn(cal,y,mo,d)-UNIX_JDN)*DAY+time_parts(clock)
        zone=clock_zone(tz,longitude) if tz is not None else default_zone
        t=native_unix(zone.from_wall(wall,fold))
    if abs(t)>40000000:raise ValueError('native date outside supported conversion span')
    return t

class Output:
    def __init__(self,config,primary,longitude=None):
        if config is None:config={}
        if not isinstance(config,dict) or set(config)-{'calendars','timezones','precision'}:raise ValueError('invalid output configuration')
        self.calendars=config.get('calendars',list(CALENDARS))
        names=config.get('timezones',list(dict.fromkeys(['UTC',primary.name]+(['LOCAL_MEAN_TIME'] if longitude is not None else []))))
        self.precision=config.get('precision',0)
        if type(self.precision) is not int or not 0<=self.precision<=6:raise ValueError('output precision must be 0..6')
        for arr,valid,n in ((self.calendars,CALENDARS,'calendars'),(names,None,'timezones')):
            if not isinstance(arr,list) or not 1<=len(arr)<=32 or any(not isinstance(x,str) for x in arr) or len(set(arr))!=len(arr) or (valid and any(x not in valid for x in arr)):
                raise ValueError('invalid or duplicate output '+n)
        self.zones=[primary if n==primary.name else clock_zone(n,longitude) for n in names]
    def metadata(self):
        return {'calendars':self.calendars,'timezones':[z.name for z in self.zones],
                'precision':self.precision,'tzdb_version':TZDB_VERSION,'tzdata_package_version':TZDB_PACKAGE_VERSION,
                'utc_basis':'MODEL_ZERO_OFFSET_86400_SECOND_DAYS_NOT_HISTORICAL_UTC',
                'calendar_policy':'PROLEPTIC_GREGORIAN_AND_JULIAN_ASTRONOMICAL_YEAR',
                'time_zone_policy':'PINNED_IANA_RULES; PRE_TRANSITION_AND_PRE_1970_LIMITATIONS; FIXED_ABBREVIATIONS',
                'leap_seconds_applied':False,'delta_t_applied':False}
    def convert(self,t):
        t=exact_native(t);s=unix_native(t);factor=10**self.precision
        # Round the model instant before selecting the zone offset, to avoid
        # presenting a rounded time in a gap or with the wrong transition fold.
        display=Q(round(s*factor),factor)
        result={'native_day':float(t),'native_day_exact':str(t),'model_julian_date':float(t+EPOCH_Q),
                'model_julian_date_exact':str(t+EPOCH_Q),'timezones':{}}
        if 'SS_AHARGANA' in self.calendars:
            whole=t//1;frac=t-whole
            result['ss_ahargana']={'elapsed_kali_civil_days':str(t),'integer_day':whole,'fractional_day':str(frac),
                'seconds_since_reference_midnight':float(frac*DAY),'elapsed_creation_civil_days':str(KALI_DAYS+t),
                'reference_longitude_deg':REFERENCE_LONGITUDE_DEG,'basis':'NATIVE_MEAN_CIVIL_DAY'}
        for zone in self.zones:
            info=zone.info(display);off=rational(info['offset_seconds'],'offset')
            if zone.fixed is not None:off=zone.fixed
            local=display+off;cal={}
            for name in self.calendars:
                if name=='SS_AHARGANA':continue
                data=label_seconds(local,name,self.precision)
                data['iso_with_offset']=data['iso_astronomical']+offset_string(off)
                cal[name]=data
            result['timezones'][zone.name]={**info,'utc_offset':offset_string(off),'offset_minutes':float(off/60),'offset_seconds_exact':str(off),'calendars':cal}
        return result

def primary_label(t,zone):
    s=unix_native(t);s=Q(round(s));info=zone.info(s)
    off=zone.fixed if zone.fixed is not None else rational(info['offset_seconds'],'offset')
    data=label_seconds(s+off,'GREGORIAN',0)
    return {**data,'timezone':zone.name,'utc_offset':offset_string(off),'fold':info['fold'],'clock_status':info['clock_status']}

def run_time_conversion(req):
    if not isinstance(req,dict) or set(req)-{'mode','input','location','output'} or req.get('mode')!='time_conversion' or 'input' not in req:
        raise ValueError('invalid time_conversion request')
    loc=req.get('location',{})
    if not isinstance(loc,dict) or set(loc)-{'latitude_deg','longitude_deg','timezone','utc_offset_minutes'}:raise ValueError('invalid location')
    lon=loc.get('longitude_deg')
    primary=location_clock(loc) if ('timezone' in loc or 'utc_offset_minutes' in loc or lon is not None) else clock_zone('UTC')
    t=parse_instant(req['input'],primary,lon)
    out=Output(req.get('output'),primary,lon)
    return {'status':'CONVERTED','conversion_metadata':out.metadata(),'time_conversions':out.convert(t)}
