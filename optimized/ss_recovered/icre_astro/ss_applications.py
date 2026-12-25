"""Source-scoped, from-scratch SS astronomical applications beyond planetary positions.

Completeness tiers: NUMERICAL, APPROXIMATE, or UNRESOLVED. SS graphical
constructions and physically realistic eclipses are NOT implemented here.
"""
from dataclasses import dataclass
import math
from .surya_siddhanta import wrap360, wrap180

@dataclass(frozen=True)
class ComputedEvidence:
    rule_id:str
    verses:tuple[str,...]
    values:dict
    status:str='NUMERICAL'
    comment:str=''

class SSAstronomy:
    def __init__(self, ss): self.ss=ss
    def degrees_to_sign(self,longitude):
        value=wrap360(longitude)
        return ComputedEvidence('F.angle_units',('SS.1.27','SS.1.28'),{'rasi':int(value//30)+1,'bhaga':value%30,'kala':(value%1)*60,'vikala':(((value%1)*60)%1)*60})
    def ahargana(self,years,months,tithis):
        """Mean lunisolar ahargana formula I.48–50, not a Dṛk civil date."""
        p=self.ss.p
        solar_months=12*int(years)+int(months)
        leap=int((solar_months*p('months.adhika'))//p('months.solar'))
        lunar_tithis=30*(solar_months+leap)+int(tithis)
        omitted=int((lunar_tithis*p('days.ksaya'))//p('days.lunar'))
        return ComputedEvidence('F.ahargana',('SS.1.48','SS.1.49','SS.1.50'),{'solar_months':solar_months,'adhika_months':leap,'lunar_tithis':lunar_tithis,'omitted_tithis':omitted,'civil_days':lunar_tithis-omitted})
    def calendar_angular_primitives(self,days):
        """Angles only. ICRE Core applies the calendar classification rules."""
        sun=self.ss.position('SUN',days).true_longitude
        moon=self.ss.position('MOON',days).true_longitude
        return ComputedEvidence('F.panchanga',('SS.2.64','SS.2.65','SS.14.12'),{'sun_lon':sun,'moon_lon':moon,'elongation':wrap360(moon-sun),'longitude_sum':wrap360(moon+sun)})
    def declination(self,lon,lat=0):
        # II.28,58: small-latitude sum is a source approximation.
        sine=self.ss.p('trig.maxdecl_sine')/self.ss.R
        decl=math.degrees(math.asin(max(-1,min(1,sine*self.ss.sn(lon)))))
        return ComputedEvidence('F.declination',('SS.2.28','SS.2.58'),{'baseline_declination_deg':decl,'corrected_declination_deg':decl+lat}, 'APPROXIMATE','Adds ecliptic latitude rather than exact 3D spherical rotation.')
    def source_obliquity(self):
        return math.degrees(math.asin(self.ss.p('trig.maxdecl_sine')/self.ss.R))
    def equatorial_from_ecliptic(self,lon,lat,obliquity=None):
        eps=math.radians(self.source_obliquity() if obliquity is None else obliquity)
        lam,b=math.radians(lon),math.radians(lat)
        y=math.sin(lam)*math.cos(eps)-math.tan(b)*math.sin(eps)
        x=math.cos(lam)
        ra=wrap360(math.degrees(math.atan2(y,x)))
        dec=math.degrees(math.asin(math.sin(b)*math.cos(eps)+math.cos(b)*math.sin(eps)*math.sin(lam)))
        return ComputedEvidence('SS.SPHERICAL_TRANSFORM',('SS.2.28','SS.3.9'),{'ra_deg':ra,'dec_deg':dec,'obliquity_deg':math.degrees(eps)})
    def altitude(self,latitude,declination,hour_angle):
        phi,delta,h=map(math.radians,(latitude,declination,hour_angle))
        sin_alt=math.sin(phi)*math.sin(delta)+math.cos(phi)*math.cos(delta)*math.cos(h)
        return ComputedEvidence('F.altitude',('SS.3.34','SS.3.35','SS.3.36'),{'altitude_deg':math.degrees(math.asin(max(-1,min(1,sin_alt))))})
    def daytime(self,latitude,declination):
        """Geometric rising. No atmospheric refraction or observer elevation."""
        p,d=map(math.radians,(latitude,declination))
        x=-math.tan(p)*math.tan(d)
        if x<=-1: length=24.
        elif x>=1: length=0.
        else: length=24/math.pi*math.acos(x)
        return ComputedEvidence('F.cara',('SS.2.60','SS.2.61','SS.12.45'),{'daylight_hours':length,'night_hours':24-length},'APPROXIMATE','Geometric horizon only; no Indian sunrise-day assignment.')
    def angular_proximity(self,days,body,star_name,frame='POLAR_PROXY'):
        star=self.ss.polar_star(star_name)
        planet=self.ss.position(body,days)
        if frame!='POLAR_PROXY':
            return ComputedEvidence('F.star_conjunction',('SS.8.14','SS.8.15'),{},'UNRESOLVED','Need source-authenticated transformation of polar/ecliptic coordinates.')
        angular=self.ss.angular_separation(planet.true_longitude,planet.latitude_deg or 0,star['polar_longitude_deg'],star['polar_latitude_deg'])
        return ComputedEvidence('SS.STAR_APPROX',('SS.8.1','SS.8.14'),{'angular_separation_deg':angular,'star':star_name,'planet':body},'APPROXIMATE','This is NOT a valid observed angular separation until coordinates use a common authenticated frame.')
    def rohini_numerical_bheda(self,days,planet='SATURN'):
        x=self.ss.position(planet,days)
        result=self.ss.rohini_numerical_gate(x.true_longitude,x.latitude_deg)
        return ComputedEvidence('F.rohini_cart',('SS.8.13',),{'body':planet,'model_time_ahargana':days,'longitude':x.true_longitude,'latitude':x.latitude_deg,**result},'PARTIAL','True longitude/latitude from SS arithmetic; Sanskrit cart polygon and dṛkkarma still unverified.')
    def syzygy_eclipse_screen(self,days,angular_node_limit=12):
        """A non-predictive eclipse POSSIBILITY screen, never an eclipse prediction."""
        sun=self.ss.position('SUN',days)
        moon=self.ss.position('MOON',days)
        moon_node=self.ss.node('MOON',days)
        phase=wrap180(moon.true_longitude-sun.true_longitude)
        closeness=min(abs(wrap180(moon.true_longitude-moon_node)),abs(wrap180(moon.true_longitude-moon_node-180)))
        return ComputedEvidence('F.eclipse_condition',('SS.4.6','SS.4.7','SS.4.8'),{'moon_sun_elongation_deg':phase,'moon_node_distance_deg':closeness,'near_node':closeness<=angular_node_limit},'APPROXIMATE','No eclipse contact geometry, local visibility or magnitude.')
    def mean_period(self,body):
        if body not in ('SUN','MOON','MARS','MERCURY','VENUS','JUPITER','SATURN'):
            raise ValueError('Unsupported body')
        key='rev.SUN' if body in ('MERCURY','VENUS') else 'rev.'+body
        n=self.ss.p(key);D=self.ss.D
        return ComputedEvidence('F.revolutions',('SS.1.29','SS.1.30','SS.1.31','SS.1.32','SS.1.37'),{'revolutions_per_mahayuga':n,'mean_motion_deg_day':360*n/D,'period_days':D/n})
    def day_count_identity(self):
        P=self.ss.p
        sun=P('rev.SUN');moon=P('rev.MOON')
        sidereal=P('days.sidereal');civil=P('days.civil')
        lunar=P('days.lunar')
        return ComputedEvidence('F.day_counts',('SS.1.34','SS.1.35','SS.1.37','SS.1.38','SS.1.39'),{'sidereal_minus_solar_eq_civil':(sidereal-sun)==civil,'lunar_minus_civil_eq_ksaya':(lunar-civil)==P('days.ksaya'),'lunar_months_minus_solar_months_eq_adhika':(moon-sun)-P('months.solar')==P('months.adhika'),'solar_months':P('months.solar')},'NUMERICAL','Validates numerical identities declared by the received SS source.')
    def earth_circumference(self):
        d=self.ss.p('earth.diameter')
        return ComputedEvidence('F.earth_circumference',('SS.1.59',),{'diameter_yojana':d,'circumference_yojana':d*math.sqrt(self.ss.p('earth.pi_factor')),'pi_model':math.sqrt(10)})
    def shadow_from_altitude(self,altitude_deg):
        altitude=math.radians(altitude_deg)
        if altitude_deg<=0:return ComputedEvidence('F.shadow_from_altitude',('SS.3.33',),{},'UNRESOLVED','Sun below horizon: finite physical shadow not defined.')
        return ComputedEvidence('F.shadow_from_altitude',('SS.3.33',),{'gnomon_height_angula':12.,'shadow_angula':12./math.tan(altitude),'hypotenuse_angula':12./math.sin(altitude)})
    def gnomon_shadow(self,latitude,solar_longitude,hour_angle):
        d=self.declination(solar_longitude).values['baseline_declination_deg']
        altitude=self.altitude(latitude,d,hour_angle).values['altitude_deg']
        return self.shadow_from_altitude(altitude)
    def source_planetary_conjunction(self,days,first,second):
        a=self.ss.position(first,days); b=self.ss.position(second,days)
        delta=wrap180(a.true_longitude-b.true_longitude)
        dv=a.true_motion_deg_day-b.true_motion_deg_day
        t= None if abs(dv)<1.e-9 else -delta/dv
        return ComputedEvidence('F.conjunction',('SS.7.2','SS.7.3','SS.7.4'),{'first':first,'second':second,'longitude_difference_deg':delta,'relative_speed_deg_day':dv,'linearized_days_to_conjunction':t},'APPROXIMATE','Linear approximation; call the continuous event-root solver for actual conjunction.')
    def source_planet_separation(self,days,first,second):
        a=self.ss.position(first,days);b=self.ss.position(second,days)
        return ComputedEvidence('F.separation',('SS.7.12',),{'longitude_difference_deg':wrap180(a.true_longitude-b.true_longitude),'latitude_difference_deg':(a.latitude_deg or 0)-(b.latitude_deg or 0),'spherical_angle_model_deg':self.ss.angular_separation(a.true_longitude,a.latitude_deg or 0,b.true_longitude,b.latitude_deg or 0)},'NUMERICAL','Only compares traditional-model coordinates, never claims independently observed sky alignment.')
    def orbit_yojanas(self,body):
        r=self.ss.p(f'orbit.{body}')
        return ComputedEvidence('F.orbit',('SS.12.81','SS.12.85','SS.12.89'),{'body':body,'orbital_length_yojanas':r},'NUMERICAL','Source cosmographic orbit is not necessarily a modern orbital radius.')
    def pitr_day(self):
        lunar_synodic_revs=self.ss.p('rev.MOON')-self.ss.p('rev.SUN')
        days=self.ss.D/lunar_synodic_revs
        return ComputedEvidence('F.pitr_day',('SS.12.74','SS.14.14'),{'synodic_month_mean_days':days,'half_synodic_month_days':days/2})
    def crescent_proxy(self,days):
        a=self.calendar_angular_primitives(days).values
        elong=min(a['elongation'],360-a['elongation'])
        return ComputedEvidence('F.moon_bright',('SS.10.9',),{'elongation_deg':elong,'modern_geometric_illumination_proxy':(1-math.cos(math.radians(elong)))/2},'APPROXIMATE','Modern geometric proxy for interpretation; SS chapter 10 has a different source-defined construction.')
    def vyatipata_angle(self,days):
        sun=self.ss.position('SUN',days).true_longitude
        moon=self.ss.position('MOON',days).true_longitude
        summ=wrap360(sun+moon)
        return ComputedEvidence('F.vyatipata',('SS.11.1','SS.11.2'),{'longitude_sum_deg':summ,'distance_to_180_deg':abs(wrap180(summ-180)),'distance_to_0_deg':abs(wrap180(summ))},'PARTIAL','Full declination/vikṣepa-dependent Vyatīpāta and Vaidhṛta criteria not implemented.')
    def sphuta_motion(self,days,body):
        p=self.ss.position(body,days)
        return ComputedEvidence('F.true_motion',('SS.2.47','SS.2.48','SS.2.49','SS.2.50','SS.2.51'),{'true_longitude_deg':p.true_longitude,'motion_deg_per_day':p.true_motion_deg_day,'motion':p.motion},'NUMERICAL','Numerical derivative of calculated longitude; not a transcription of the verse finite-difference procedure.')
    def sphuta_latitude(self,days,body):
        p=self.ss.position(body,days)
        return ComputedEvidence('F.latitude',('SS.1.68','SS.1.69','SS.1.70','SS.2.56','SS.2.57'),{'latitude_deg':p.latitude_deg,'node_corrected_deg':p.nodal_longitude,'sighra_hypotenuse':p.sighra_hypotenuse},'NUMERICAL','Traditional model latitude; cannot be read as J2000 physical latitude.')
