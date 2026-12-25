"""Numerical completions for the 16 previously-partial Sūrya Siddhānta formula groups.

Source input: externally supplied, declarative ICRE Jyotisha SS (2) profile.
This module NEVER executes source-database Python and NEVER changes calendar policy.
All observations in this module are *traditional model* quantities, not DE/JPL facts.
"""
from __future__ import annotations
from dataclasses import dataclass
from math import asin, acos, atan2, cos, sin, radians, degrees, pi, tan, isfinite
from scipy.optimize import brentq, minimize_scalar
from .surya_siddhanta import wrap360, wrap180
from .ss_applications import SSAstronomy, ComputedEvidence
from .events import longitude_crossings, moon_sun_phase_roots


def _brackets(fn, start: float, stop: float, step: float, *, tol=1.e-8):
    """Sample function and bracket both endpoints and sign-changing roots.

    Sampling completeness is NOT guaranteed: select step according to highest
    angular speed / station interval of the body and audit it independently.
    """
    if not (0 < step and stop > start): raise ValueError('invalid time range')
    n=int((stop-start)/step)+1
    if n > 1_000_000: raise ValueError('excessive requested samples')
    vals=[]; roots=[]
    for i in range(n+1):
        t=min(stop,start+i*step); y=fn(t)
        if not isfinite(y):raise ValueError('nonfinite function')
        if vals:
            a,fa=vals[-1]
            if abs(fa)<tol: roots.append(a)
            if fa*y<0: roots.append(brentq(fn,a,t,xtol=1e-10))
        vals.append((t,y))
    if abs(vals[-1][1])<tol:roots.append(vals[-1][0])
    return sorted(t for j,t in enumerate(sorted(roots)) if j==0 or abs(t-sorted(roots)[j-1])>1.e-5)


class SSPartialCompletions(SSAstronomy):
    """Extended source-model calculations, inheriting v1 numerical kernel."""
    def source_ahargana(self, years:int, months:int, tithis:int):
        if not all(isinstance(v,int) for v in (years,months,tithis)):
            raise TypeError('integer elapsed values required')
        if years<0 or not 0<=months<12 or not 0<=tithis<30:
            raise ValueError('elapsed years >=0; months 0..11; tithis 0..29')
        x=self.ahargana(years,months,tithis)
        return ComputedEvidence('F.ahargana',('SS.1.48','SS.1.49','SS.1.50'),x.values,'NUMERICAL','Source mean intercalation identity for a specified traditional epoch, NOT conversion of an Indian regional civil date.')
    def sine_interpolation(self, degrees_value:float):
        x=self.ss.tab_sine(degrees_value)
        return ComputedEvidence('F.sine_interp',('SS.2.17','SS.2.30','SS.2.31','SS.2.32'),{'argument_deg':degrees_value,'interpolated_R_sine':x*self.ss.R,'interpolated_sine':x,'tabular_radius':self.ss.R},'NUMERICAL','Quadrant reduction and 225 arcminute segment interpolation.')
    def source_declination(self,longitude:float, latitude:float=0.):
        eps=self.source_obliquity()
        base=degrees(asin(max(-1.,min(1.,sin(radians(longitude))*sin(radians(eps))))))
        # SS II.58's signed addition/subtraction is an approximation, not a
        # spherical coordinate rotation of an arbitrary 3-D direction.
        classical=base+latitude
        exact=self.equatorial_from_ecliptic(longitude,latitude,eps).values['dec_deg']
        return ComputedEvidence('F.declination',('SS.2.28','SS.2.58'),{'source_ecliptic_declination_deg':base,'source_signed_latitude_declination_deg':classical,'exact_spherical_declination_deg':exact,'difference_deg':classical-exact,'obliquity_deg':eps},'NUMERICAL','Source II.58 signed declination and separate modern spherical comparison are intentionally NOT merged.')
    def source_motion(self,days:float,body:str,delta_days:float=1.0):
        if not 0<delta_days<=1: raise ValueError('delta must be (0,1]')
        a=self.ss.position(body,days-delta_days/2,with_velocity=False)
        b=self.ss.position(body,days+delta_days/2,with_velocity=False)
        result=wrap180(b.true_longitude-a.true_longitude)/delta_days
        old=self.ss.position(body,days).true_motion_deg_day
        return ComputedEvidence('F.true_motion',('SS.2.47','SS.2.48','SS.2.49','SS.2.50','SS.2.51'),{'body':body,'days':days,'interval_days':delta_days,'finite_difference_motion_deg_day':result,'centered_instantaneous_motion_deg_day':old,'motion_difference_deg_day':result-old},'NUMERICAL','Numerical daily motion from the traditional sphuṭa model; literal source epicycle-difference derivation remains unverified.')
    def retrograde_commutation(self,days:float,body:str):
        if body not in ('MARS','MERCURY','JUPITER','VENUS','SATURN'):
            raise ValueError('retrograde commutation only for five classical planets')
        p=self.ss.position(body,days)
        # Fourth-operation anomaly, reconstructed from final longitude minus
        # the final sighra correction, not substituted for the observed velocity.
        prev=wrap360(p.true_longitude-p.sighra_equation)
        k=wrap360(p.sighrocca-prev)
        threshold=self.ss.p('retro.'+body)
        predicted=(threshold<=k<=360-threshold)
        numeric=p.true_motion_deg_day<0
        return ComputedEvidence('F.retrogression',('SS.2.52','SS.2.53','SS.2.54','SS.2.55'),{'body':body,'anomaly_deg':k,'threshold_deg':threshold,'threshold_interval_deg':[threshold,360-threshold],'commutation_predicted_retrograde':predicted,'numerically_retrograde':numeric,'same_classification':predicted==numeric},'NUMERICAL','Commutation thresholds and numerical motion are separate SS rule products; the convention for fourth-operation anomaly remains source-sensitive.')
    def source_latitude(self,days:float,body:str):
        s=self.ss.position(body,days)
        return ComputedEvidence('F.latitude',('SS.1.68','SS.1.69','SS.1.70','SS.2.56','SS.2.57'),{'body':body,'latitude_deg':s.latitude_deg,'corrected_node_deg':s.nodal_longitude,'final_sighra_hypotenuse':s.sighra_hypotenuse},'NUMERICAL','Full source-model node and final-hypotenuse calculation for the existing seven-body implementation. No claim of physical modern accuracy.')
    def ascensional_difference(self,observer_lat_deg:float,source_declination_deg:float):
        phi,dec=map(radians,(observer_lat_deg,source_declination_deg))
        q=-tan(phi)*tan(dec)
        if q<=-1.:H=180.
        elif q>=1.:H=0.
        else:H=degrees(acos(q))
        half_day_pranas=60.*H
        cara=half_day_pranas-5400.
        return ComputedEvidence('F.cara',('SS.2.60','SS.2.61','SS.2.62','SS.2.63'),{'hour_angle_deg':H,'cara_pranas':cara,'half_day_pranas':half_day_pranas,'daylight_pranas':2*half_day_pranas,'daylight_hours':H/7.5,'polar_condition':q<=-1 or q>=1},'NUMERICAL','Geometric source-day calculation in prāṇas, not refraction-adjusted observer sunrise or Core date ownership.')
    def panchanga_inputs(self,days:float):
        a=self.calendar_angular_primitives(days).values
        from icre_core.calendar import calendar_fields
        classified=calendar_fields(a['sun_lon'],a['moon_lon'])
        return ComputedEvidence('F.panchanga',('SS.2.64','SS.2.65','SS.2.66','SS.2.67','SS.2.68','SS.2.69'),{'astronomical_inputs':a,'core_instantaneous_classification':classified},'NUMERICAL','Core—not Astro or Jyotisha—owns the classification and sunrise/date policy.')
    def trepidation_branches(self,days:float):
        a=self.ss.ayanamsa(days)
        return ComputedEvidence('F.ayanamsa',('SS.3.9','SS.3.10'),{'source_libration_magnitude_deg':abs(a),'signed_branch_A_deg':a,'signed_branch_B_deg':-a},'UNVERIFIED_FRAME','III.9–10 sign and historical sidereal/ecliptic origin have not been authenticated; neither branch chosen silently.')
    def conjunction_roots(self,first:str,second:str,start:float,end:float,step:float=0.25):
        # A true equality is a longitude equality, even when relative speed
        # reverses. The wrapped seam is not a physical conjunction.
        fn=lambda t:wrap180(self.ss.position(first,t,with_velocity=False).true_longitude-self.ss.position(second,t,with_velocity=False).true_longitude)
        roots=_brackets(fn,start,end,step)
        roots=[t for t in roots if abs(fn(t))<1.e-5]
        return ComputedEvidence('F.conjunction',('SS.7.3','SS.7.4','SS.7.5','SS.7.6'),{'first':first,'second':second,'times_ahargana':roots,'count':len(roots),'step_days':step},'NUMERICAL','Refined continuous traditional longitude equalities; not necessarily close physical conjunctions in a modern coordinate frame.')
    def illuminated_width(self,days:float,lunar_disc_diameter_angula:float):
        if lunar_disc_diameter_angula<=0: raise ValueError('positive lunar disc diameter required')
        e=wrap360(self.ss.position('MOON',days).true_longitude-self.ss.position('SUN',days).true_longitude)
        waxing=e if e<=180 else 360-e
        # Tenth chapter SS source formula applies arcminutes of elongation,
        # /900 then times lunar disc diameter /12, not a Lambertian fraction.
        phase_factor=(waxing*60)/900
        bright=phase_factor*lunar_disc_diameter_angula/12
        return ComputedEvidence('F.moon_bright',('SS.10.9',),{'elongation_deg':e,'folded_elongation_deg':waxing,'bright_width_angula':bright,'disc_diameter_angula':lunar_disc_diameter_angula,'source_fraction_of_disc':bright/lunar_disc_diameter_angula},'NUMERICAL','SS tenth-chapter apparent bright-width construction, NOT modern physically illuminated surface fraction.')
    def pata_candidates(self,start:float,end:float,step:float=0.25):
        """Find model declination equalities, then label by longitude-sum branch.

        This realizes declination equality but not all SS XI.9–15 corrections,
        motion-derived half-duration or historical sign conventions.
        """
        def vals(t):
            sun=self.ss.position('SUN',t,with_velocity=False)
            moon=self.ss.position('MOON',t,with_velocity=False)
            ds=self.source_declination(sun.true_longitude,0).values['source_ecliptic_declination_deg']
            dm=self.source_declination(moon.true_longitude,moon.latitude_deg or 0).values['source_signed_latitude_declination_deg']
            return ds,dm,wrap360(sun.true_longitude+moon.true_longitude)
        f=lambda t:vals(t)[0]-vals(t)[1]
        times=_brackets(f,start,end,step)
        out=[]
        for t in times:
            ds,dm,s=vals(t)
            d180=abs(wrap180(s-180)); d0=abs(wrap180(s))
            tag='VYATIPATA' if d180<d0 else 'VAIDHRITA'
            branch_distance=min(d180,d0)
            out.append({'ahargana':t,'sun_declination_deg':ds,'moon_declination_deg':dm,'sum_longitude_deg':s,'nearest_branch':tag,'distance_to_required_sum_deg':branch_distance,'is_certified_pata':False,'classification_note':'equal-declination candidate only; no source-guaranteed branch proximity or ayana condition'})
        return ComputedEvidence('F.vyatipata',('SS.11.1','SS.11.2','SS.11.6','SS.11.7','SS.11.8','SS.11.9','SS.11.10','SS.11.11','SS.11.12','SS.11.13','SS.11.14'),{'candidate_equal_declination_roots':out,'step_days':step},'PARTIAL','Declination equalities computed. Complete true pāta needs XI.9–15 iterative longitude adjustment, correct āyana sign, and half-duration.')
    def orbit_from_revolutions(self,body:str):
        if body=='STARS':raise ValueError('fixed-star revolutions require their distinct SS construction')
        if body in ('MERCURY','VENUS'): n=self.ss.p('rev.'+body+'_sighra')
        else:n=self.ss.p('rev.'+body)
        predicted=self.ss.p('orbit.SKY')/(1000*n)
        key='orbit.'+body+('_sighra' if body in ('MERCURY','VENUS') else '')
        recorded=self.ss.p(key)
        return ComputedEvidence('F.orbit',('SS.12.81','SS.12.82','SS.12.85','SS.12.86','SS.12.87','SS.12.88','SS.12.89','SS.12.90'),{'body':body,'source_formula_yojanas':predicted,'reference_table_yojanas':recorded,'difference_yojanas':predicted-recorded},'NUMERICAL','SS traditional orbit-length relation; do not interpret as modern orbital radius.')
    def eclipse_screens(self,start:float,end:float,node_limit_deg=12.,step=0.5):
        if not 0<node_limit_deg<=90:raise ValueError('node_limit_deg must be (0,90]')
        out=[]
        for name,tar in (('SOLAR_NEW_MOON',0),('LUNAR_FULL_MOON',180)):
            for t in moon_sun_phase_roots(self.ss,tar,start,end,step):
                sun=self.ss.position('SUN',t,with_velocity=False)
                moon=self.ss.position('MOON',t,with_velocity=False)
                node=self.ss.node('MOON',t)
                relevant=sun.true_longitude if tar==0 else moon.true_longitude
                diff=min(abs(wrap180(relevant-node)),abs(wrap180(relevant-node-180)))
                out.append({'kind':name,'time_ahargana':t,'node_distance_deg':diff,'possible_node_screen':diff<=node_limit_deg})
        return ComputedEvidence('F.eclipse_condition',('SS.4.6','SS.4.7','SS.4.8','SS.4.9'),{'syzygies':sorted(out,key=lambda v:v['time_ahargana']),'node_limit_deg':node_limit_deg},'NUMERICAL','Implements the source screening conditions at refined syzygies, NOT contact prediction, eclipse visibility or validated physical shadow geometry.')
    def star_catalogue_28(self):
        polar=self.ss.profile['tables']['junction_star']
        ecl={v['label']:v for v in self.ss.profile['tables']['junction_star_ecliptic']}
        rows=[]
        for p in polar:
            q=ecl[p['label']]
            rows.append({'name':p['label'],'polar_longitude_deg':p['value'],'polar_latitude_deg':p['value2'],'source_ecliptic_proxy_deg':q['value'],'source_ecliptic_latitude_proxy_deg':q['value2'],'verse':p['verse_id']})
        return ComputedEvidence('F.star_catalogue',('SS.8.2','SS.8.3','SS.8.4','SS.8.5','SS.8.6','SS.8.7','SS.8.8','SS.8.9','SS.8.10','SS.8.11','SS.8.12','SS.8.16','SS.8.17','SS.8.18','SS.8.19','SS.8.20','SS.8.21'),{'count_28':len(rows),'count_27':sum(r['name']!='Abhijit' for r in rows),'stars':rows},'PARTIAL','All source 28 entries enumerated, but historical source interpretation, extra non-junction stars and exact dṛkkarma not yet authenticated.')
    def rohini_bheda_intervals(self,body:str,start:float,end:float,step:float=0.25):
        """Solve the full seventeenth-degree INTERVAL, not only a 47° root.
        Strict SS-source numerical gate; physical cart vertex crossings unproven.
        """
        roots=[]
        for target in (46.,47.):
            for x in longitude_crossings(self.ss,body,target,start,end,step):
                roots.append((x['days'],target))
        cuts=[(start,None)]+sorted(roots)+[(end,None)]
        intervals=[]
        for (a,lo),(b,hi) in zip(cuts,cuts[1:]):
            mid=(a+b)/2
            state=self.ss.position(body,mid)
            if not (46 <= state.true_longitude <47):continue
            latmid=state.latitude_deg
            if latmid is None: continue
            def latf(t):return self.ss.position(body,t,with_velocity=False).latitude_deg + 2
            inner_cuts=[a]+_brackets(latf,a,b,min(step,0.25))+[b] if b>a+1e-5 else [a,b]
            for s,e in zip(inner_cuts,inner_cuts[1:]):
                if e-s>1.e-7 and latf((s+e)/2)<0:
                    intervals.append({'start_ahargana':s,'end_ahargana':e,'duration_days':e-s,'body':body,'source_gate':'46<=lambda<47 and beta<-2'})
        return ComputedEvidence('F.rohini_cart',('SS.8.13',),{'numerical_intervals':intervals,'count':len(intervals)},'PARTIAL','Traditional numerical 17th Taurus degree and latitude evaluated as continuous intervals; NOT an authenticated geometric cart penetration.')

    def source_model_angular_closest_approaches(self, body:str, star_name:str,
                                                start:float,end:float,step:float=0.25):
        """Compare source-model planet with SOURCE POLAR PROXY, never assert
        same physical frame or historical yogatara identification.
        """
        from .physical_geometry import Direction, star_crossing_search
        star=self.ss.polar_star(star_name)
        if star is None:raise KeyError(star_name)
        def planet(t):
            p=self.ss.position(body,t,with_velocity=False)
            return Direction(p.true_longitude,p.latitude_deg or 0.)
        star_fn=lambda t:Direction(star['polar_longitude_deg'],star['polar_latitude_deg'])
        rows=star_crossing_search(planet,star_fn,start,end,step)
        return ComputedEvidence('F.star_conjunction',('SS.8.13','SS.8.14','SS.8.15'),
            {'body':body,'star':star_name,'proxy_minima':rows},'UNCERTIFIED_FRAME',
            'These are coordinate-proxy minima only; no dṛkkarma, verified reference frame, or certified physical penetration.')
