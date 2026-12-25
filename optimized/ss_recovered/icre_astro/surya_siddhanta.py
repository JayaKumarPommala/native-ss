"""Original, from-scratch Sūrya Siddhānta numerical engine.

Does NOT execute any Python from the user-supplied corpus. Constants and numerical
rules are read as data from ICRE Jyotisha's declared profile. This is a classical
MODEL, not an observationally accurate planetary ephemeris.

Implemented first: I.29-44,53-54,57-58,68-70; II.15-45, 47-57; III.9-10;
VIII.1-13. Other chapters are represented by source inventory rather than
silently claimed to be implemented.
"""
from __future__ import annotations
from dataclasses import dataclass, asdict
import math

BODIES=('SUN','MOON','MERCURY','VENUS','MARS','JUPITER','SATURN')
OUTER=('MARS','JUPITER','SATURN')
INNER=('MERCURY','VENUS')

def wrap360(x:float)->float:
    return x % 360.0

def wrap180(x:float)->float:
    return (x+180.0)%360.0-180.0

@dataclass(frozen=True)
class PlanetState:
    body:str
    days_from_kali:float
    mean_longitude:float
    true_longitude:float
    mean_motion_deg_day:float
    true_motion_deg_day:float
    motion:str
    mandocca:float
    manda_equation:float
    sighrocca:float|None
    sighra_equation:float|None
    sighra_hypotenuse:float|None
    nodal_longitude:float|None
    latitude_deg:float|None
    phase_name:str = 'sphuta'
    profile_id:str = 'SS_RECEIVED_CORPUS_2'
    def json(self): return asdict(self)

class SuryaSiddhanta:
    def __init__(self, profile, *, use_text_sine=False):
        self.profile=profile
        self.param=profile['parameters']
        self.tables=profile['tables']
        self.use_text_sine=use_text_sine
        self.D=self.p('days.civil')
        self.MY=self.p('time.caturyuga_years')
        self.R=self.p('trig.R')
        self.creation_years=self.p('time.years_to_end_krta')+0.5*self.MY  # to Kali: additional Dvapara and Kali? audit below
        # Correct I.23-24 and 1.47: Kali is 2,160,000 years after Kṛta end.
        self.creation_years=self.p('time.years_to_end_krta')+2160000.0
        self.kalpa_days=self.D*1000.0
        self.sines=[0.0]+[r['value'] for r in self.tables['sine']]
        self.stars={r['label']:r for r in self.tables['junction_star']}
    def p(self,name):
        if name not in self.param: raise KeyError(f'SS parameter absent: {name}')
        return float(self.param[name]['value'])
    @staticmethod
    def sin_deg(angle): return math.sin(math.radians(angle))
    @staticmethod
    def cos_deg(angle): return math.cos(math.radians(angle))
    def tab_sine(self,angle):
        """II.15-22, 30-32: quadrant reflection and linear 225' interpolation."""
        a=wrap360(angle)
        sign=1 if a<180 else -1
        a=a%180
        if a>90: a=180-a
        x=a/3.75
        i=min(int(x),23)
        return sign*(self.sines[i]+(x-i)*(self.sines[i+1]-self.sines[i]))/self.R
    def sn(self,angle): return self.tab_sine(angle) if self.use_text_sine else self.sin_deg(angle)
    def mean_ahargana_at_solar_year(self,years_elapsed):
        """Continuous mean solar elapsed days. Distinct from textual lunisolar month conversion.

        Source's ``ss_positions.ahargana`` uses this style of mean solar epoch anchor;
        it is not interchangeable with date-count from a partly specified lunar month.
        """
        return years_elapsed*self.D/self.MY
    def mean(self,body,days):
        key='rev.SUN' if body in INNER else 'rev.'+body
        return wrap360(360 * ((days*self.p(key)/self.D)%1))
    def apsis(self,body,days):
        if body=='MOON':
            return wrap360(90 + 360*((days*self.p('rev.MOON_APOGEE')/self.D)%1))
        n=self.p('rev.'+body+'_APSIS')
        # Apsides are reckoned from creation's completion, and their revolutions are per kalpa.
        years_elapsed=self.creation_years + days * self.MY/self.D
        return wrap360(360*((years_elapsed*n/(1000*self.MY))%1))
    def node(self,body,days):
        if body=='MOON': return wrap360(180 - 360*((days*self.p('rev.MOON_NODE')/self.D)%1))
        key='rev.'+body+'_NODE'
        years_elapsed=self.creation_years+days*self.MY/self.D
        return wrap360(-360*((years_elapsed*self.p(key)/(1000*self.MY))%1))
    def epicycle(self,body,kind,argument):
        e=self.p(f'{kind}.{body}.even')
        o=self.p(f'{kind}.{body}.odd')
        return e+(o-e)*abs(self.sn(argument))
    def manda(self,body,position,apsis):
        k=wrap360(apsis-position)
        p=self.epicycle(body,'manda',k)
        return math.degrees(math.asin(max(-1,min(1,self.sn(k)*p/360))))
    def sighra(self,body,position,sighrocca):
        k=wrap360(sighrocca-position)
        p=self.epicycle(body,'sighra',k)/360
        y=p*self.sn(k)
        x=1+p*self.cos_deg(k) if not self.use_text_sine else 1+p*self.sn(k+90)
        hypot=self.R*math.hypot(x,y)
        # Arc whose sine is bhujaphala / hypotenuse, preserving the quadrant of k.
        eq=math.degrees(math.asin(max(-1,min(1,self.R*y/hypot))))
        return eq,hypot
    def sighrocca(self,body,days):
        if body in OUTER: return self.mean('SUN',days)
        return wrap360(360*((days*self.p('rev.'+body+'_sighra')/self.D)%1))
    def position(self,body,days,*,with_velocity=True):
        if body not in BODIES: raise ValueError(f'Unknown body: {body}')
        mean=self.mean(body,days)
        apsis=self.apsis(body,days)
        sig=None; sig_eq=None; K=None
        if body in ('SUN','MOON'):
            mand=self.manda(body,mean,apsis)
            lon=wrap360(mean+mand)
        else:
            sig=self.sighrocca(body,days)
            half_s,_=self.sighra(body,mean,sig)
            first=wrap360(mean+half_s/2)
            half_m=self.manda(body,first,apsis)
            second=wrap360(first+half_m/2)
            mand=self.manda(body,second,apsis)
            third=wrap360(mean+mand)
            sig_eq,K=self.sighra(body,third,sig)
            lon=wrap360(third+sig_eq)
        nd=None
        lat=0.0 if body=='SUN' else None
        if body!='SUN':
            nd=self.node(body,days)
            # II.56: correct the nodes before applying II.57.
            # Superior planets: apply the final sighra equation to their nodes.
            # Inferior planets: reverse the final manda correction at their nodes.
            if body in OUTER: nd=wrap360(nd+(sig_eq or 0.0))
            elif body in INNER: nd=wrap360(nd-mand)
            # II.56-57: executable SOURCE-MODEL latitude, not physical J2000 latitude.
            max_lat=self.p(f'lat.{body}')/60.0
            arg=(sig if body in INNER else lon)-nd
            lat=max_lat*self.sn(arg)*(self.R/(K or self.R))
        vmean=360*self.p('rev.SUN' if body in INNER else 'rev.'+body)/self.D
        velocity=self.speed(body,days) if with_velocity else float('nan')
        return PlanetState(body,float(days),mean,lon,vmean,velocity,'DIRECT' if velocity>1.e-7 else 'RETROGRADE' if velocity< -1.e-7 else 'STATIONARY',apsis,mand,sig,sig_eq,K,nd,lat)
    def speed(self,body,days,step=0.02):
        before=self.position(body,days-step,with_velocity=False).true_longitude
        after=self.position(body,days+step,with_velocity=False).true_longitude
        return wrap180(after-before)/(2*step)
    def positions(self,days): return {b:self.position(b,days).json() for b in BODIES}
    def ayanamsa(self,days):
        """III.9-10 traditional libration; NOT modern precession or a modern ayanamsha."""
        phase=wrap360(180+360*((days*self.p('trep.revs')/self.D)%1))
        b=phase%180
        return (1 if phase<180 else -1)*self.p('trep.factor')*(b if b<=90 else 180-b)
    def polar_star(self,name):
        x=self.stars[name]
        return {'name':name,'polar_longitude_deg':float(x['value']), 'polar_latitude_deg':float(x['value2']), 'source_verse':x['verse_id']}
    def polar_to_equatorial(self,star):
        """A spherical interpretation of Dhruvaka and Vikṣepa; source interpretation required.
        Treats polar_longitude as RA-like right ascension in the epoch's equatorial frame.
        Not equivalent to a modern sidereal longitude without an independently defined origin.
        """
        lon=star['polar_longitude_deg']; lat=star['polar_latitude_deg']
        return {'right_ascension_proxy_deg':lon,'declination_proxy_deg':lat,'model':'HYPOTHETICAL_POLAR_MAPPING'}
    def rohini_numerical_gate(self,lon,lat):
        """VIII.13 text's 17th degree of Taurus: open edition-sensitive interval 46..47.
        Distinct from an isolated 47° event ROOT and from a stellar-cart polygon.
        """
        x=wrap360(lon)
        return {'inside_17th_degree':46 <= x < 47, 'southern_latitude_pass':lat is not None and lat < -2, 'numeric_pass':46 <= x < 47 and lat is not None and lat < -2, 'physical_cart_intersection':'UNKNOWN','source_verse':'SS.8.13'}
    def angular_separation(self,lon1,lat1,lon2,lat2):
        """Spherical distance ONLY when both coordinate pairs share the same frame."""
        a,b,c,d=map(math.radians,(lon1,lat1,lon2,lat2))
        z=math.sin(b)*math.sin(d)+math.cos(b)*math.cos(d)*math.cos(a-c)
        return math.degrees(math.acos(max(-1,min(1,z))))
