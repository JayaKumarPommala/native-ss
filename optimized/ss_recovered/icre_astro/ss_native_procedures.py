"""Source-scoped, executable Sūrya Siddhānta procedures.

These routines use traditional source arithmetic, and make inputs explicit rather
than borrowing ephemeris/Keplerian data. The provided functions complete their
STATED numerical subproblem; they do not authenticate the whole 500-verse text.
"""
from __future__ import annotations
from dataclasses import dataclass
from math import sqrt, hypot, isfinite
from typing import Callable

from .ss_native_corpus_rules import eclipse_diameters


@dataclass(frozen=True)
class NativeProcedure:
    name: str
    verses: tuple[str, ...]
    quantities: dict
    assumptions: tuple[str, ...]
    status: str = 'SOURCE_SCOPED_COMPUTATION'


def _number(*args):
    if not all(isfinite(float(v)) for v in args):
        raise ValueError('all numbers must be finite')


def shadow_and_discs(*, sun_true_motion: float, sun_mean_motion: float,
                     moon_true_motion: float, moon_mean_motion: float) -> NativeProcedure:
    """SS IV.1–5: three apparent diameters, all in liptā (arcminutes).

    The bundled corpus already derives the linear shadow diameter in yojanas.
    The word 'pūrvavat' of IV.5 requires its /15 conversion, just as for Moon.
    """
    raw = eclipse_diameters(sun_true_motion, sun_mean_motion,
                            moon_true_motion, moon_mean_motion).values
    shadow = raw['shadow_diameter_yojana'] / 15.0
    if shadow <= 0:
        raise ValueError('source model predicts nonpositive shadow diameter')
    return NativeProcedure('SS_IV_DIAMETERS', ('SS.4.1','SS.4.2','SS.4.3','SS.4.4','SS.4.5'),
       {**raw, 'shadow_diameter_arcmin':shadow,
        'moon_radius_arcmin':raw['moon_diameter_arcmin']/2.0,
        'shadow_radius_arcmin':shadow/2.0},
       ('Traditional 15 yojanas per arcminute at lunar orbit',
        'True daily motions must be source-computed inputs, not ephemeris speeds'))


def lunar_eclipse_contacts(*, middle_ahargana: float,
                           sun_true_motion_arcmin_day: float,
                           sun_mean_motion_arcmin_day: float,
                           moon_true_motion_arcmin_day: float,
                           moon_mean_motion_arcmin_day: float,
                           moon_latitude_arcmin: Callable[[float],float],
                           tolerance_ghatika: float=1e-7,
                           max_iterations: int=80) -> NativeProcedure:
    """SS IV.10–17: contacts from source diameters and repeated true latitude.

    Argument 'middle_ahargana' must already be a true opposition computed by
    the native syzygy procedure (IV.7–8), NOT a modern opposition supplied silently.
    Source time is ghaṭikā (60 per civil day). Each contact solves the IV.12–15
    repeated-latitude construction, using the half-sum (or half-difference) of
    source diameters and the source Moon–Sun relative daily motion.

    For totality, the shadow must envelop the full lunar disc. A partial eclipse
    has only outer contacts. No modern disc-overlap or empirical constant is used.
    """
    _number(middle_ahargana,sun_true_motion_arcmin_day,sun_mean_motion_arcmin_day,
            moon_true_motion_arcmin_day,moon_mean_motion_arcmin_day,tolerance_ghatika)
    if tolerance_ghatika<=0 or max_iterations < 1: raise ValueError('iteration settings')
    if not callable(moon_latitude_arcmin):raise TypeError('source lunar latitude callable required')
    relative=moon_true_motion_arcmin_day-sun_true_motion_arcmin_day
    if relative<=0:raise ValueError('source relative longitudinal motion must be positive')
    discs=shadow_and_discs(sun_true_motion=sun_true_motion_arcmin_day,
                  sun_mean_motion=sun_mean_motion_arcmin_day,
                  moon_true_motion=moon_true_motion_arcmin_day,
                  moon_mean_motion=moon_mean_motion_arcmin_day).quantities
    r_m=discs['moon_radius_arcmin'];r_s=discs['shadow_radius_arcmin']
    mid_lat=abs(float(moon_latitude_arcmin(middle_ahargana)))
    _number(mid_lat)
    outer=r_s+r_m
    inner=r_s-r_m
    magnitude=max(0.,(outer-mid_lat)/(2*r_m))
    category='NONE' if mid_lat>=outer else 'TOTAL' if inner>0 and mid_lat<inner else 'PARTIAL'

    def contact(sign:int, threshold:float):
        # Iteration of IV.14–15 at the contact latitude, with no modern solver.
        half_nadi=60.0*sqrt(max(0.,threshold*threshold-mid_lat*mid_lat))/relative
        if half_nadi==0.0:return middle_ahargana,0.,0
        # Conservative damping safeguards oscillation at a grazing contact;
        # if no source iteration converges, declare it, never forge a contact.
        for i in range(1,max_iterations+1):
            time=middle_ahargana+sign*half_nadi/60.0
            latitude=abs(float(moon_latitude_arcmin(time)))
            _number(latitude)
            if latitude>=threshold:
                # Fixed-point cannot establish a reachable contact with these
                # source inputs; treat as an unresolved circumstance.
                return None,None,i
            candidate=60.0*sqrt(max(0.,threshold*threshold-latitude*latitude))/relative
            if abs(candidate-half_nadi)<tolerance_ghatika:
                return middle_ahargana+sign*candidate/60.0,candidate,i
            half_nadi=(half_nadi+candidate)/2.0
        return None,None,max_iterations

    times={'first_contact_ahargana':None,'last_contact_ahargana':None,
           'totality_begin_ahargana':None,'totality_end_ahargana':None}
    iterations={}
    if category!='NONE':
        for key,sgn,rad in (('first_contact_ahargana',-1,outer),
                            ('last_contact_ahargana',1,outer)):
            t,n,it=contact(sgn,rad);times[key]=t;iterations[key]=it
        if category=='TOTAL':
            for key,sgn in (('totality_begin_ahargana',-1),
                            ('totality_end_ahargana',1)):
                t,n,it=contact(sgn,inner);times[key]=t;iterations[key]=it
    unresolved=category!='NONE' and any(times[k] is None for k in
                    ('first_contact_ahargana','last_contact_ahargana'))
    if category=='TOTAL':unresolved |= any(times[k] is None for k in
                    ('totality_begin_ahargana','totality_end_ahargana'))
    return NativeProcedure('SS_IV_LUNAR_ECLIPSE_CONTACTS',
       tuple(f'SS.4.{i}' for i in range(1,18)),
       {'middle_ahargana':middle_ahargana,'eclipse_type':category,
        'greatest_grasa_arcmin':max(0.,outer-mid_lat),
        'grasa_fraction_lunar_diameter':magnitude,'middle_latitude_arcmin':mid_lat,
        'relative_motion_arcmin_day':relative,'disc_measures':discs,
        'times':times,'iterations':iterations,
        'all_required_contacts_converged':not unresolved},
       ('Lunar eclipse only: IV.1–17, excluding solar parallax V and projection VI',
        'Source true opposition and traditional true daily motions are caller prerequisites',
        'Fixed-point IV.14–15; latitude provided by SS source model'),
        'SOURCE_CONTACTS_COMPUTED' if not unresolved else 'ITERATION_UNRESOLVED')


def gnomon_hypotenuse(*, gnomon_angula:float|None=None,
                      shadow_angula:float|None=None,
                      hypotenuse_angula:float|None=None) -> NativeProcedure:
    """SS III.8: any two of gnomon, shadow and diagonal yield the third."""
    vals=[gnomon_angula,shadow_angula,hypotenuse_angula]
    if sum(x is None for x in vals)!=1:raise ValueError('supply exactly two sides')
    _number(*(x for x in vals if x is not None))
    if any(x<0 for x in vals if x is not None):raise ValueError('negative side')
    g,s,h=vals
    if h is None:h=hypot(g,s)
    elif s is None:
        if h<g:raise ValueError('hypotenuse smaller than gnomon')
        s=sqrt(max(0.,h*h-g*g))
    else:
        if h<s:raise ValueError('hypotenuse smaller than shadow')
        g=sqrt(max(0.,h*h-s*s))
    return NativeProcedure('SS_III_8_SHADOW_TRIANGLE',('SS.3.8',),
                {'gnomon_angula':g,'shadow_angula':s,'hypotenuse_angula':h},())


_PLANET_LIMITS={
    'JUPITER':{'DEFAULT':11.}, 'SATURN':{'DEFAULT':15.},
    'MARS':{'DEFAULT':17.},
    # In IX.7–8 Venus and Mercury have orientation and apparent-motion branches.
    'VENUS':{'EASTERN_SETTING':10.,'WESTERN_SETTING':8.,
             'EASTERN_RISING':8.,'WESTERN_RISING':10.},
    'MERCURY':{'SLOW':12.,'RETROGRADE_FAST':14.},
}


def heliacal_visibility(*,body:str, kala_degrees:float,
                        branch:str='DEFAULT',source_time_degree_speed_day:float|None=None)->NativeProcedure:
    """SS IX.6–11: threshold test in *kālāṃśa*, NOT angular elongation.

    IX.5: one time-degree = 60 prāṇas. Caller must already calculate apparent
    rising-point lagna difference using IX.4–5 and dṛkkarma.
    IX.10: remaining time-degrees divided by relative daily time motion gives
    days until the threshold, if motion is directed toward it.
    """
    _number(kala_degrees)
    if body not in _PLANET_LIMITS:raise ValueError('unsupported planet')
    opts=_PLANET_LIMITS[body]
    if branch not in opts:raise ValueError('explicit source branch required')
    limit=opts[branch]
    remaining=limit-kala_degrees
    if source_time_degree_speed_day is not None:
        _number(source_time_degree_speed_day)
        days=(remaining/source_time_degree_speed_day if source_time_degree_speed_day!=0 else None)
    else:days=None
    return NativeProcedure('SS_IX_HELIACAL_LIMIT',
       ('SS.9.4','SS.9.5','SS.9.6','SS.9.7','SS.9.8','SS.9.9','SS.9.10'),
       {'body':body,'branch':branch,'kala_degrees':kala_degrees,
        'source_threshold_kala_degrees':limit,
        'visible_under_source_threshold':kala_degrees>limit,
        'days_to_threshold_linear_source_estimate':days,
        'difference_time_degrees':remaining},
       ('kālāṃśa from rising-point difference; not geocentric ecliptic elongation',
        'Time-of-event estimate is first-order; IX.11 lagna-motion correction not applied'))


def pata_source_predicate(*,sun_longitude_deg:float,moon_longitude_deg:float,
                          sun_declination_deg:float,moon_declination_deg:float,
                          same_ayana:bool,longitude_tolerance_deg:float=0.01,
                          declination_tolerance_deg:float=0.01)->NativeProcedure:
    """SS XI.1–2: explicit predicates and separate 17th-yoga (XI.20).

    This is a state predicate only; it does NOT label roots from the equality
    of declination alone as complete pāta events or compute their duration.
    The traditional determination of *ayana* is a required supplied flag.
    """
    _number(sun_longitude_deg,moon_longitude_deg,sun_declination_deg,
           moon_declination_deg,longitude_tolerance_deg,declination_tolerance_deg)
    if longitude_tolerance_deg<=0 or declination_tolerance_deg<=0:raise ValueError('tolerance')
    total=(sun_longitude_deg+moon_longitude_deg)%360.
    dist_full=min(total,360-total)
    dist_half=abs(total-180.)
    same_declination=abs(abs(sun_declination_deg)-abs(moon_declination_deg))<=declination_tolerance_deg
    v=bool(same_ayana and same_declination and dist_full<=longitude_tolerance_deg)
    y=bool((not same_ayana) and same_declination and dist_half<=longitude_tolerance_deg)
    # 17th yoga starts after sixteen 800-arcminute portions.
    yoga_index=int(total/(800./60.))+1
    return NativeProcedure('SS_XI_PATA_PREDICATES',('SS.11.1','SS.11.2','SS.11.20'),
       {'kind':'VAIDHRITI' if v else 'VYATIPATA' if y else 'NONE',
        'equal_declination_magnitudes':same_declination,'same_ayana':same_ayana,
        'sum_longitude_deg':total,'full_circle_distance_deg':dist_full,
        'half_circle_distance_deg':dist_half,
        'yoga_index':yoga_index,'third_vyatipata_yoga':yoga_index==17},
       ('Ayana classification supplied from the traditional source calculation',
        'XI.9–15 event refinement and duration remain independent operations',
        'No numeric ephemeris or modern event predicate substituted'))


def traditional_star_dhruvaka(*, nakshatra_index_zero_based:int,
                              svabhoga_units:int) -> NativeProcedure:
    """SS VIII.1: own bhoga ×10 minutes + 800 minutes per elapsed sector.

    The exceptional Uttarāṣāḍhā, Abhijit, Śravaṇa and Dhaniṣṭhā are directly
    specified elsewhere in VIII.6–7 and must not use this generic formula.
    """
    if not isinstance(nakshatra_index_zero_based,int) or not 0<=nakshatra_index_zero_based<27:
        raise ValueError('standard 27-sector index required')
    if nakshatra_index_zero_based in (20,21,22):
        raise ValueError('source uses an exceptional stellar longitude for this asterism')
    if not isinstance(svabhoga_units,int) or not 0<=svabhoga_units<=79:
        raise ValueError('bhoga word-numeral must denote a part inside its sector')
    arcmin=800*nakshatra_index_zero_based+10*svabhoga_units
    return NativeProcedure('SS_VIII_1_DHRUVAKA',('SS.8.1',),
       {'nakshatra_index':nakshatra_index_zero_based+1,
        'svabhoga_units':svabhoga_units,'polar_longitude_arcmin':arcmin,
        'polar_longitude_deg':arcmin/60},
       ('Traditional dhruvaka; no assumption that it is ICRS RA or modern ecliptic longitude',))


def source_orbit_dimension(*,orbit_circumference_yojana:float,
                           earth_diameter_yojana:float,
                           earth_circumference_yojana:float)->NativeProcedure:
    """SS XII.84: planetary orbit diameter and height above Earth's surface.

    Source wording calls (D_orbit − D_earth)/2 the elevation. This must not be
    reinterpreted as a modern Keplerian planet–Earth distance.
    """
    _number(orbit_circumference_yojana,earth_diameter_yojana,
            earth_circumference_yojana)
    if min(orbit_circumference_yojana,earth_diameter_yojana,earth_circumference_yojana)<=0:
        raise ValueError('positive source lengths required')
    orbit_diameter=(orbit_circumference_yojana*earth_diameter_yojana/
                     earth_circumference_yojana)
    height=(orbit_diameter-earth_diameter_yojana)/2
    return NativeProcedure('SS_XII_84_ORBIT_HEIGHT',('SS.12.84',),
         {'planetary_orbit_diameter_yojana':orbit_diameter,
          'traditional_elevation_yojana':height,'above_earth_surface':height>0},
         ('Traditional orbital circle; not an astronomical-unit or geocentric-distance fit',))


def source_time_conversion(*,prana:float|None=None,vinadi:float|None=None,
                           nadi:float|None=None,day:float|None=None)->NativeProcedure:
    """SS I.11–12: 6 prāṇa/vināḍī, 60 vināḍī/nāḍī, 60 nāḍī/day.

    Time conversion, not regional civil calendar ownership.
    """
    quantities={'prana':prana,'vinadi':vinadi,'nadi':nadi,'day':day}
    supplied=[(key,value) for key,value in quantities.items() if value is not None]
    if len(supplied)!=1:raise ValueError('supply exactly one source time quantity')
    unit,x=supplied[0];_number(x)
    if x<0:raise ValueError('time must be nonnegative')
    p=float(x)*{'prana':1.,'vinadi':6.,'nadi':360.,'day':21600.}[unit]
    return NativeProcedure('SS_I_11_TIME_UNITS',('SS.1.11','SS.1.12'),
                {'prana':p,'vinadi':p/6,'nadi':p/360,'day':p/21600},
                ('Traditional conversion only; local clock and civil sunrise outside scope',))

# Source IX.12–18 groups: preserve source distinctions; use stable IAST-style
# ASCII keys at the API boundary rather than matching translations heuristically.
_STAR_KALA_13=frozenset(('SVATI','AGASTYA','MRGAVYADHA','CITRA','JYESTHA',
                   'PUNARVASU','ABHIJIT','BRAHMAHRDAYA'))
_STAR_KALA_14=frozenset(('HASTA','SRAVANA','PURVA_PHALGUNI','UTTARA_PHALGUNI',
                   'DHANISTHA','ROHINI','MAGHA','VISAKHA','ASVINI'))
_STAR_KALA_15=frozenset(('KRTTIKA','ANURADHA','MULA','ASLESA','ARDRA',
                   'PURVA_ASADHA','UTTARA_ASADHA'))
_STAR_KALA_21=frozenset(('BHARANI','PUSYA','MRGASIRSA'))
_STAR_NEVER_SET=frozenset(('ABHIJIT','BRAHMAHRDAYA','SVATI','SRAVANA',
                            'DHANISTHA','UTTARA_BHADRAPADA'))
_ALL_NAKSHATRAS=frozenset(('ASVINI','BHARANI','KRTTIKA','ROHINI','MRGASIRSA',
       'ARDRA','PUNARVASU','PUSYA','ASLESA','MAGHA','PURVA_PHALGUNI',
       'UTTARA_PHALGUNI','HASTA','CITRA','SVATI','VISAKHA','ANURADHA',
       'JYESTHA','MULA','PURVA_ASADHA','UTTARA_ASADHA','SRAVANA',
       'DHANISTHA','SATABHISA','PURVA_BHADRAPADA','UTTARA_BHADRAPADA',
       'REVATI'))


def native_asterism_heliacal_limit(*,star_key:str,
                                  kala_degrees:float)->NativeProcedure:
    """SS IX.12–18: source visibility-angle categories of the asterisms.

    Angle is a *time degree* after source IX.16 (source ascensional measure),
    not a modern horizon-magnitude/extinction or elongation test.  IX.18 names
    exceptionally circumpolar stars never heliacally lost; preserve that as an
    overriding descriptive rule in the source convention.
    """
    _number(kala_degrees)
    if star_key not in _ALL_NAKSHATRAS | _STAR_KALA_13:
        raise ValueError('unknown stellar source key')
    if star_key in _STAR_KALA_13:lim=13.
    elif star_key in _STAR_KALA_14:lim=14.
    elif star_key in _STAR_KALA_15:lim=15.
    elif star_key in _STAR_KALA_21:lim=21.
    else:lim=17.
    never=star_key in _STAR_NEVER_SET
    return NativeProcedure('SS_IX_ASTERISM_VISIBILITY',
        tuple(f'SS.9.{n}' for n in range(12,19)),
        {'source_star_key':star_key,'threshold_kala_degrees':lim,
         'never_heliacally_lost_in_source_rule':never,
         'visible_in_source_rule':never or kala_degrees>lim,
         'time_degrees':kala_degrees},
        ('Source IX.18 never-lost rule distinguished from modern physical circumpolar visibility',
         'Time degrees require source IX.16 conversion and horizon dṛkkarma'))


def native_lunar_eclipse_scan(*,ss, start_ahargana:float,end_ahargana:float,
                              native_true_daily_motion: Callable[[str,float],float],
                              step_days:float=0.25)->NativeProcedure:
    """Combine SS IV.7–8 opposition roots with SS IV.1–17 contact procedure.

    The caller MUST provide a source-native daily-motion function for Sun/Moon;
    the model's convenient finite-difference speed is NOT silently substituted.
    The other ingredients are the native SS mean motions and native lunar śara.
    """
    from .events import moon_sun_phase_roots
    _number(start_ahargana,end_ahargana,step_days)
    if end_ahargana<=start_ahargana or step_days<=0:raise ValueError('interval')
    if not callable(native_true_daily_motion):raise TypeError('native daily-motion function required')
    # Underlying source model: the native epoch and native planetary positions.
    roots=moon_sun_phase_roots(ss,180,start_ahargana,end_ahargana,step_days)
    mean_sun=60*360*ss.p('rev.SUN')/ss.D
    mean_moon=60*360*ss.p('rev.MOON')/ss.D
    events=[]
    for t in roots:
        native_sun=float(native_true_daily_motion('SUN',t))
        native_moon=float(native_true_daily_motion('MOON',t))
        _number(native_sun,native_moon)
        r=lunar_eclipse_contacts(middle_ahargana=t,
              sun_true_motion_arcmin_day=native_sun,
              sun_mean_motion_arcmin_day=mean_sun,
              moon_true_motion_arcmin_day=native_moon,
              moon_mean_motion_arcmin_day=mean_moon,
              moon_latitude_arcmin=lambda day:60*ss.position('MOON',day,with_velocity=False).latitude_deg)
        events.append(r.quantities)
    return NativeProcedure('SS_IV_INTERVAL_LUNAR_ECLIPSE_SCAN',
         ('SS.4.1','SS.4.2','SS.4.3','SS.4.4','SS.4.5','SS.4.7','SS.4.8',
          'SS.4.10','SS.4.11','SS.4.12','SS.4.13','SS.4.14','SS.4.15',
          'SS.4.16','SS.4.17'),
         {'event_candidates':events,'syzygy_count':len(events),
          'actual_eclipse_count':sum(r['eclipse_type']!='NONE' for r in events)},
         ('Requires a real Chapter II source-native daily motion callback',
          'Source-defined local visibility and eclipse projections are separate',
          'Root search scans phase sign changes, not proven tangency-complete'))
