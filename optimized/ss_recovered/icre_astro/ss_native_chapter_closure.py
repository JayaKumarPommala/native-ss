"""Additional source-scoped SS_NATIVE computational procedures.

Every numerical astronomical input is either from the selected SS registry or an
explicit source-observer argument. No Swiss/JPL or Keplerian functions are used.
Source readings with competing interpretations remain explicitly selectable.
This is a chapter-algorithm supplement, NOT a claim of manuscript authentication.
"""
from __future__ import annotations
from dataclasses import dataclass
from math import asin, atan2, degrees, hypot, isfinite, sqrt
from typing import Callable
from .surya_siddhanta import SuryaSiddhanta, wrap180, wrap360
from .ss_native_end_to_end import SourceProcedureResult


def _finite(*xs):
    if not all(isfinite(float(x)) for x in xs):
        raise ValueError('finite source arguments required')


def _source_ss(ss):
    return ss if ss.use_text_sine else SuryaSiddhanta(ss.profile, use_text_sine=True)


def _ss_inverse_sine(ss, value):
    """Source 225′ interpolation in reverse, with the source R/trijyā."""
    R=ss.R
    if abs(value)>1+1e-12:
        raise ValueError('invalid traditional sine (circumpolar rising branch)')
    x=min(1.,max(0.,abs(value)))*R
    entries=ss.sines
    for k in range(1,len(entries)):
        if x<=entries[k]:
            lower,upper=entries[k-1],entries[k]
            angle=((k-1)+(x-lower)/(upper-lower))*3.75
            return -angle if value<0 else angle
    return -90. if value<0 else 90.


def native_local_rising_table(ss: SuryaSiddhanta, *,
        equinoctial_shadow_angula: float) -> SourceProcedureResult:
    """III.42–45: Laṅkā risings corrected by local carakhaṇḍa.

    Source 12-aṅgula gnomon defines tan(latitude)=palabhā/12. The
    ascensional difference of each 30° boundary is calculated using the SS
    trijyā and the original 225′ source sine. Local sign rises are the
    successive differences of (Laṅkā cumulative rising − cara).
    """
    _finite(equinoctial_shadow_angula)
    ss=_source_ss(ss)
    raw=sorted(ss.tables['rising_lanka'],key=lambda r:r['idx'])
    if [r['value'] for r in raw]!=[1670,1795,1935]:
        raise ValueError('source risings require another recension profile')
    a,b,c=(float(r['value']) for r in raw)
    lanka=(a,b,c,c,b,a,a,b,c,c,b,a)
    # In the source parameter table obliquity is encoded by the maximum sine.
    s_eps=ss.p('trig.maxdecl_sine')/ss.R
    cara=[]
    for i in range(13):
        longitude=i*30
        sin_delta=ss.sn(longitude)*s_eps
        cos_delta=sqrt(max(0.,1-sin_delta*sin_delta))
        sin_cara=sin_delta*(equinoctial_shadow_angula/12.)/cos_delta
        if abs(sin_cara)>1+1e-10:
            raise ValueError('circumpolar rising requires separate SS branch')
        # 60 prana of diurnal rotation correspond to one degree.
        cara.append(60*_ss_inverse_sine(ss,sin_cara))
    rise=[]
    for i in range(12):
        rise.append(lanka[i]-(cara[i+1]-cara[i]))
    if min(rise)<=0 or abs(sum(rise)-21600)>1e-5:
        raise ValueError('SS local rising table invalid for this observer')
    return SourceProcedureResult('SS_III_LOCAL_RISING_TABLE',
        ('SS.2.60','SS.2.61','SS.2.62','SS.3.42','SS.3.43','SS.3.44','SS.3.45'),
        {'equinoctial_shadow_angula':equinoctial_shadow_angula,
         'lanka_rising_prana':list(lanka),
         'boundary_cara_prana':cara,'local_rising_prana':rise,
         'total_sidereal_prana':sum(rise)},
        'SS_225_PRIME_SINE_AND_LOCAL_CARAKHANDA',
        'SOURCE_NUMERICAL_INTERPRETATION; NO_POLAR_RISING_BRANCH')


def native_local_ascendant(ss: SuryaSiddhanta, *,
        equinoctial_shadow_angula: float,
        elapsed_prana_from_mesha_rise: float)->SourceProcedureResult:
    """III.46–48: consume local rising times sign by sign."""
    _finite(elapsed_prana_from_mesha_rise)
    table=native_local_rising_table(ss,equinoctial_shadow_angula=equinoctial_shadow_angula)
    durations=table.values['local_rising_prana']
    t=elapsed_prana_from_mesha_rise%21600
    left=t
    for i,period in enumerate(durations):
        if left<period or i==11:
            lagna=wrap360(30*(i+left/period))
            return SourceProcedureResult('SS_III_LOCAL_LAGNA',('SS.3.46','SS.3.47','SS.3.48'),
                {'lagna_deg':lagna,'rasi_index_1_based':i+1,
                 'prana_consumed_in_sign':left,'local_rising_prana':durations,
                 'elapsed_prana':t},
                'SS_SIGNWISE_OBLIQUE_RISING_TIME_INTERPOLATION',
                'LOCAL_LAGNA_REQUIRES_AUTHENTIC_ELAPSED_PRANA_ANCHOR')
        left-=period
    raise AssertionError('sign traversal')


def _cumulative_asu(rise,longitude):
    """Chapter III signwise arc-to-prāṇa interpolation, not right ascension atan2."""
    x=wrap360(longitude)
    sign=min(11,int(x//30))
    return sum(rise[:sign]) + (x-30*sign)*rise[sign]/30


def native_meridian_lagna(ss:SuryaSiddhanta, *,
                           sun_longitude_deg:float, source_nata_prana:float)->SourceProcedureResult:
    """III.49: Laṅkā rising-time equivalents invert the meridian offset.

    `source_nata_prana` is signed from the source hour-angle calculation;
    longitude, direction, and source clock are NOT inferred automatically.
    """
    _finite(sun_longitude_deg,source_nata_prana)
    ss=_source_ss(ss)
    raw=sorted(ss.tables['rising_lanka'],key=lambda r:r['idx'])
    a,b,c=[float(x['value']) for x in raw]
    durations=[a,b,c,c,b,a,a,b,c,c,b,a]
    desired=(_cumulative_asu(durations,sun_longitude_deg)+source_nata_prana)%21600
    spent=0.
    for sign,width in enumerate(durations):
        if desired<spent+width:
            longitude=wrap360(30*sign+(desired-spent)*30/width)
            return SourceProcedureResult('SS_III_MADHYALAGNA',('SS.3.49',),
                {'meridian_ecliptic_longitude_deg':longitude,
                 'source_nata_prana':source_nata_prana,
                 'reference_solar_longitude_deg':wrap360(sun_longitude_deg)},
                'SS_LANKA_ASCENSIONAL_EQUIVALENTS',
                'SIGNED_NATA_INPUT_MUST_BE_SOURCE_DERIVED')
        spent+=width
    raise AssertionError('meridian traversal')


def native_eclipse_projection(ss:SuryaSiddhanta, *,
        eclipse_kind:str, eclipsed_diameter_angula:float,
        eclipsing_diameter_angula:float,
        source_valana_deg:float,
        source_latitude_angula:float,
        source_koti_angula:float)->SourceProcedureResult:
    """VI.1–12 eclipse-circle geometric construction in *aṅgula*.

    C=(koṭi,vikṣepa) rotated through the source valana. Derived point of
    nearest eclipsed limb, circles of radii (D1+D2)/2 and D1/2, and the
    fixed 49-aṅgula deflection circle are returned as drawing coordinates.
    Valana, latitude and koṭi must all be computed by earlier source rules.
    """
    _finite(eclipsed_diameter_angula,eclipsing_diameter_angula,
            source_valana_deg,source_latitude_angula,source_koti_angula)
    if eclipse_kind not in ('SOLAR','LUNAR'):raise ValueError('eclipse kind')
    if min(eclipsed_diameter_angula,eclipsing_diameter_angula)<=0:raise ValueError('positive traditional discs required')
    ss=_source_ss(ss)
    c=ss.sn(source_valana_deg+90)
    s=ss.sn(source_valana_deg)
    x=source_koti_angula*c-source_latitude_angula*s
    y=source_koti_angula*s+source_latitude_angula*c
    sep=hypot(x,y)
    half_sum=(eclipsed_diameter_angula+eclipsing_diameter_angula)/2
    r_eclipsed=eclipsed_diameter_angula/2
    # VI.4 has opposite E/W orientation for solar and lunar projections.
    first_side='WEST' if eclipse_kind=='SOLAR' else 'EAST'
    limb=(r_eclipsed*x/sep,r_eclipsed*y/sep) if sep>0 else None
    return SourceProcedureResult('SS_VI_CHEDYAKA',tuple(f'SS.6.{i}' for i in range(1,13)),
        {'valana_circle_radius_angula':49.,
         'samasardha_circle_radius_angula':half_sum,
         'eclipsed_disc_radius_angula':r_eclipsed,
         'eclipser_centre_xy_angula':(x,y),
         'centre_separation_angula':sep,
         'nearest_eclipsed_limb_xy_angula':limb,
         'first_contact_direction':first_side,
         'last_contact_direction':'EAST' if first_side=='WEST' else 'WEST',
         'overlap_possible':sep<half_sum},
        'SS_VI_CIRCLES_VALANA_AND_VIKSEPA_DRAWING',
        'SOURCE_GRAPHICAL_CONSTRUCTION; REQUIRES_SOURCE_KOTI_AND_VIKSEPA')


def native_heliacal_time_degrees(ss:SuryaSiddhanta, *,
        source_sun_longitude_deg:float,
        corrected_planet_longitude_deg:float,
        source_horizon:str)->SourceProcedureResult:
    """IX.4–5: kalāṃśa from ascensional equivalent divided by 60."""
    _finite(source_sun_longitude_deg,corrected_planet_longitude_deg)
    if source_horizon not in ('EAST','WEST'):raise ValueError('source horizon')
    ss=_source_ss(ss)
    r=sorted(ss.tables['rising_lanka'],key=lambda q:q['idx'])
    a,b,c=(float(k['value']) for k in r)
    rise=(a,b,c,c,b,a,a,b,c,c,b,a)
    pl=corrected_planet_longitude_deg + (180 if source_horizon=='WEST' else 0)
    so=source_sun_longitude_deg + (180 if source_horizon=='WEST' else 0)
    # The caller determines the relevant planet-ahead or planet-behind branch.
    angle_prana=(_cumulative_asu(rise,so)-_cumulative_asu(rise,pl))%21600
    if angle_prana>10800:angle_prana-=21600
    return SourceProcedureResult('SS_IX_KALAMSA',('SS.9.4','SS.9.5'),
        {'source_horizon':source_horizon,'signed_asu_difference':angle_prana,
         'signed_kalamsa':angle_prana/60,
         'absolute_kalamsa':abs(angle_prana)/60},
        'SS_RISING_ASU_DIFFERENCE_DIVIDED_BY_60',
        'SUNRISE_SUNSET_AND_DIRECTION_MUST_BE_ESTABLISHED_SEPARATELY')


def native_moon_rise_set_iteration(ss:SuryaSiddhanta, *,
        sunset_ahargana:float,
        target_kind:str='WAXING_MOONSET',
        max_iterations:int=35,tolerance_prana:float=0.001)->SourceProcedureResult:
    """X.1–5, iterated asu difference after advancing SS Sun/Moon positions.

    The input is source-determined sunset. This is a relative clock-offset
    rule, not a fully topocentric lunar-horizon occultation model.
    """
    _finite(sunset_ahargana,tolerance_prana)
    if target_kind not in ('WAXING_MOONSET','WANING_MOONRISE') or max_iterations<=0 or tolerance_prana<=0:
        raise ValueError('invalid lunar rise/set branch')
    ss=_source_ss(ss)
    r=sorted(ss.tables['rising_lanka'],key=lambda q:q['idx']);a,b,c=(float(k['value']) for k in r)
    rise=(a,b,c,c,b,a,a,b,c,c,b,a)
    sun_at_sunset=ss.position('SUN',sunset_ahargana,with_velocity=False).true_longitude
    moon_at_sunset=ss.position('MOON',sunset_ahargana,with_velocity=False).true_longitude
    elongation=wrap360(moon_at_sunset-sun_at_sunset)
    if target_kind=='WAXING_MOONSET' and not 0<elongation<180:
        raise ValueError('waxing branch requires source Sun–Moon elongation in bright half')
    if target_kind=='WANING_MOONRISE' and not 180<elongation<360:
        raise ValueError('waning branch requires source Sun–Moon elongation in dark half')
    t=sunset_ahargana
    residual=None
    for iteration in range(1,max_iterations+1):
        su=ss.position('SUN',t,with_velocity=False).true_longitude
        mo=ss.position('MOON',t,with_velocity=False).true_longitude
        sref=su+180
        mref=mo+180 if target_kind=='WAXING_MOONSET' else mo
        phase_prana=(_cumulative_asu(rise,mref)-_cumulative_asu(rise,sref))%21600
        if phase_prana>10800:phase_prana-=21600
        next_t=sunset_ahargana+phase_prana/21600
        residual=abs(next_t-t)*21600
        if residual<tolerance_prana:
            return SourceProcedureResult('SS_X_LUNAR_RISE_SET',tuple(f'SS.10.{i}' for i in range(1,6)),
                {'event_ahargana':next_t,'offset_prana':phase_prana,
                 'iterations':iteration,'residual_prana':residual,'branch':target_kind},
                'SS_X_ASU_TIME_DIFFERENCE_WITH_ITERATED_POSITIONS',
                'SOURCE_SUNSET_INPUT_REQUIRED; SIGN_AND_ELONGATION_BRANCH_MUST_BE_CHOSEN')
        t=(t+next_t)/2
    raise ValueError('lunar asu iteration did not converge')


def native_pata_ayana_candidates(ss:SuryaSiddhanta, *,
        sun_longitude_deg:float,moon_longitude_deg:float,
        ahargana:float)->SourceProcedureResult:
    """XI.1–2: expose alternative ayana choices *without* falsifying identity.

    Ayanāṃśa of SS III.9–10 is libration, not modern precession.
    Both literal sidereal and ± traditional libration possibilities are
    returned; no result is automatically promoted to an authenticated pāta.
    """
    _finite(sun_longitude_deg,moon_longitude_deg,ahargana)
    ss=_source_ss(ss)
    base=ss.ayanamsa(ahargana)
    variants={}
    for name,offset in (('SOURCE_SIDEREAL',0.),
                        ('SS_LIBRATION_ADDED',base),('SS_LIBRATION_SUBTRACTED',-base)):
        sl=wrap360(sun_longitude_deg+offset); ml=wrap360(moon_longitude_deg+offset)
        # Source increasing/descending declination half-circles, with explicit
        # turning-point (solstice) ambiguity at cos=0.
        cs=ss.sn(sl+90);cm=ss.sn(ml+90)
        if abs(cs)<1e-10 or abs(cm)<1e-10:
            kind='SOLSTICE_BOUNDARY_UNRESOLVED'
        else:
            same=(cs>0)==(cm>0)
            kind='VAIDHRITI_AYANA_BRANCH' if same else 'VYATIPATA_AYANA_BRANCH'
        variants[name]={'offset_deg':offset,'classification':kind,
            'solar_ayanagati':'NORTH' if cs>0 else 'SOUTH' if cs<0 else 'BOUNDARY',
            'lunar_ayanagati':'NORTH' if cm>0 else 'SOUTH' if cm<0 else 'BOUNDARY'}
    return SourceProcedureResult('SS_XI_AYANA_READINGS',('SS.3.9','SS.3.10','SS.11.1','SS.11.2'),
        {'variants':variants,'source_libration_deg':base},
        'THREE_DECLARED_SOURCE_FRAME_BRANCHES',
        'ALTERNATIVE_READINGS_NOT_COLLAPSED_TO_AN_UNVERIFIED_SINGLE_AYANA')


def native_armillary_day_circles(ss:SuryaSiddhanta, *,
        ecliptic_longitudes_deg:list[float],
        equator_diameter_angula:float=180.)->SourceProcedureResult:
    """XIII.3–15: source armillary day-circle sizes in aṅgula."""
    if not ecliptic_longitudes_deg:raise ValueError('at least one source direction required')
    _finite(equator_diameter_angula,*ecliptic_longitudes_deg)
    if equator_diameter_angula<=0:raise ValueError('positive equatorial circle')
    ss=_source_ss(ss)
    sine_eps=ss.p('trig.maxdecl_sine')/ss.R
    rows=[]
    for lon in ecliptic_longitudes_deg:
        sin_delta=sine_eps*ss.sn(lon)
        radius=equator_diameter_angula/2*sqrt(max(0.,1-sin_delta*sin_delta))
        rows.append({'longitude_deg':wrap360(lon),'day_circle_radius_angula':radius,
                     'day_circle_diameter_angula':2*radius,
                     'source_declination_deg':_ss_inverse_sine(ss,sin_delta)})
    return SourceProcedureResult('SS_XIII_ARMILLARY_DAY_CIRCLES',tuple(f'SS.13.{i}' for i in range(3,16)),
        {'equatorial_circle_diameter_angula':equator_diameter_angula,'circles':rows},
        'SS_DECLINATION_DAY_CIRCLE_AND_180_ANGULA_EQUATOR',
        'NUMERICAL_INSTRUMENT_SPECIFICATION; PHYSICAL_MANUFACTURE_NOT_EXECUTABLE')


def native_time_unit_chain(*,prana:float)->SourceProcedureResult:
    """I.11–12 and XIV.1–3: source time conversions, no clock-time assertions."""
    _finite(prana)
    return SourceProcedureResult('SS_I_XIV_TIME_UNITS',('SS.1.11','SS.1.12','SS.14.1','SS.14.2','SS.14.3'),
        {'prana':prana,'vinadi':prana/6,'nadi':prana/360,
         'sidereal_days':prana/21600},'SS_SIX_PRANA_PER_VINADI_SIXTY_VINADI_PER_NADI',
         'SOURCE_SIDEREAL_TIME_UNITS; NOT_MODERN_UNIFORM_SI_SECONDS')


def native_heliacal_days(*,source_kalamsa_deg:float,
        required_kalamsa_deg:float,
        planet_true_motion_deg_day:float,sun_true_motion_deg_day:float,
        planet_sign_rising_prana:float,sun_sign_rising_prana:float,
        retrograde:bool=False)->SourceProcedureResult:
    """IX.10–11: first source time-degree difference and days by time-motion.

    The source's `bhukti` supplied here is in degrees/day. Its conversion
    is motion × sign-asus / 1800 (not arcminutes × sign-asus / 1800).
    """
    _finite(source_kalamsa_deg,required_kalamsa_deg,
            planet_true_motion_deg_day,sun_true_motion_deg_day,
            planet_sign_rising_prana,sun_sign_rising_prana)
    if min(planet_sign_rising_prana,sun_sign_rising_prana)<=0:
        raise ValueError('SS sign rising-time must be positive')
    km_planet=abs(planet_true_motion_deg_day)*planet_sign_rising_prana/1800
    km_sun=abs(sun_true_motion_deg_day)*sun_sign_rising_prana/1800
    relative=(km_planet+km_sun if retrograde else abs(km_planet-km_sun))
    if relative<1e-12:
        raise ValueError('source time-degree motion is degenerate')
    interval=abs(required_kalamsa_deg-source_kalamsa_deg)/relative
    return SourceProcedureResult('SS_IX_VISIBILITY_DAYS',('SS.9.10','SS.9.11'),
        {'planet_time_degree_motion_per_day':km_planet,
         'sun_time_degree_motion_per_day':km_sun,
         'relative_time_degree_motion_per_day':relative,
         'source_visibility_difference_deg':required_kalamsa_deg-source_kalamsa_deg,
         'absolute_days_to_threshold':interval,'retrograde_source_branch':retrograde},
        'SS_IX_MOTION_TO_KALAMSA_AND_DAY_ESTIMATE',
        'FIRST_TRADITIONAL_TIME_ESTIMATE; SOURCE_RECALCULATION_REQUIRED_AT_PREDICTED_DAY')


def native_lunar_horn_triangle(*, equinoctial_shadow_angula:float,
        lunar_solar_declination_difference_sine:float,
        lunar_noon_hypotenuse_angula:float,
        source_lunar_deviation_sign:int)->SourceProcedureResult:
    """X.6–8: traditional horn drawing's base and 12-aṅgula upright.

    `lunar_solar_declination_difference_sine` is SS trijyā-normalized
    and must come from source RSINE, not a modern apparent-star vector.
    """
    _finite(equinoctial_shadow_angula,
            lunar_solar_declination_difference_sine,lunar_noon_hypotenuse_angula)
    if source_lunar_deviation_sign not in (-1,1):raise ValueError('source horn sign required')
    if abs(lunar_solar_declination_difference_sine)>1 or lunar_noon_hypotenuse_angula<=0:
        raise ValueError('invalid source triangle')
    # The source equinoctial gnomon is 12 angula: cosine(latitude) = 12/hyp.
    eqhyp=hypot(12,equinoctial_shadow_angula)
    coslat=12/eqhyp
    base=equinoctial_shadow_angula-source_lunar_deviation_sign*(
        lunar_solar_declination_difference_sine*lunar_noon_hypotenuse_angula/coslat)
    hyp=hypot(12,base)
    return SourceProcedureResult('SS_X_CRESCENT_HORN',('SS.10.6','SS.10.7','SS.10.8'),
        {'base_angula':base,'upright_angula':12.,
         'horn_hypotenuse_angula':hyp,'horn_direction':'RAISED' if base>0 else 'LOWERED' if base<0 else 'LEVEL',
         'source_deviation_sign':source_lunar_deviation_sign},
        'SS_X_TRADITIONAL_12_ANGULA_HORN_TRIANGLE',
        'SOURCE_BRANCH_EXPLICIT; THE_DRAWING_REMAINS_A_VISUAL_CONSTRUCTION')


def native_shadow_circle_directions(*,morning_tip_xy_angula:tuple[float,float],
        afternoon_tip_xy_angula:tuple[float,float])->SourceProcedureResult:
    """III.1–4: direction-line from equal-length morning and evening tips."""
    a,b=morning_tip_xy_angula,afternoon_tip_xy_angula
    if len(a)!=2 or len(b)!=2:raise ValueError('two-point traditional shadow tips required')
    _finite(*a,*b)
    # Source's equal-shadow circle condition (same tip distance from gnomon)
    if abs(hypot(*a)-hypot(*b))>1e-7:
        raise ValueError('traditional Indian-circle tips must have equal shadow length')
    dx,dy=b[0]-a[0],b[1]-a[1]
    norm=hypot(dx,dy)
    if norm==0:raise ValueError('distinct forenoon and afternoon points required')
    midpoint=((a[0]+b[0])/2,(a[1]+b[1])/2)
    ew=(dx/norm,dy/norm)
    ns=(-ew[1],ew[0])
    return SourceProcedureResult('SS_III_INDIAN_CIRCLE',('SS.3.1','SS.3.2','SS.3.3','SS.3.4'),
        {'equal_radius_angula':hypot(*a),'midpoint_xy_angula':midpoint,
         'east_west_line_unit_xy':ew,'north_south_line_unit_xy':ns},
        'SS_EQUAL_SHADOW_POINTS_PERPENDICULAR_BISECTOR',
        'DIRECTION_POLARITY_REQUIRES_SOURCE_MORNING_AFTERNOON_ORIENTATION')


def native_declared_stellar_catalog(ss:SuryaSiddhanta)->SourceProcedureResult:
    """VIII.1–12: expose traditional polar longitude and vikṣepa, without
    silently treating polar longitude as modern ecliptic longitude or RA.
    """
    ss=_source_ss(ss)
    items=[]
    for name,star in sorted(ss.stars.items()):
        items.append({'name':name,'dhruvaka_deg':float(star['value']),
           'vikshepa_deg':float(star['value2']),
           'source_verse':star['verse_id'],
           'coordinate_definition':'SS_POLAR_DHRUVAKA_VIKSHEPA',
           'modern_star_identity':'NOT_AUTHENTICATED_BY_SOURCE_PAIR'})
    if not items:raise ValueError('no SS star data in selected profile')
    return SourceProcedureResult('SS_VIII_STELLAR_CATALOG',
        tuple(f'SS.8.{n}' for n in range(1,13)),
        {'source_stars':items,'count':len(items),
         'historical_reference_frame':'TRADITIONAL_POLAR_COORDINATES'},
        'SS_VIII_POLAR_LONGITUDES_AND_DISJECTIONS',
        'MODERN_FIXED_STAR_CROSS_IDENTIFICATION_NOT_IMPLIED_BY_DHRUVAKA')


def native_solar_contacts_from_local_rising(ss:SuryaSiddhanta, *,
       conjunction_ahargana:float,
       equinoctial_shadow_angula:float,
       source_elapsed_prana_at:Callable[[float],float],
       source_nata_prana_at:Callable[[float],float],
       latitude_parallax_sign:int,
       longitude_parallax_sign:int|None=None)->SourceProcedureResult:
    """Connect III local rise / meridian equivalent to V source solar eclipse.

    The *two source clocks* remain explicit: sidereal prāṇa from Meṣa rising,
    and nata prāṇa measured from the meridian. This avoids silently assuming
    a modern sidereal-time conversion from the civil-day ahargana.
    """
    if not callable(source_elapsed_prana_at) or not callable(source_nata_prana_at):
        raise TypeError('source time conversions are mandatory')
    _finite(conjunction_ahargana,equinoctial_shadow_angula)
    from .ss_native_workflows import native_solar_contacts_with_observer
    from math import atan, degrees
    observer_latitude_deg=degrees(atan(equinoctial_shadow_angula/12.))
    ss=_source_ss(ss)
    def asc(t):
        return native_local_ascendant(ss,
            equinoctial_shadow_angula=equinoctial_shadow_angula,
            elapsed_prana_from_mesha_rise=source_elapsed_prana_at(t)).values['lagna_deg']
    def mer(t):
        sun=ss.position('SUN',t,with_velocity=False).true_longitude
        return native_meridian_lagna(ss,sun_longitude_deg=sun,
            source_nata_prana=source_nata_prana_at(t)).values['meridian_ecliptic_longitude_deg']
    base=native_solar_contacts_with_observer(ss,
        conjunction_ahargana=conjunction_ahargana,
        ascendant_at=asc,meridian_lagna_at=mer,
        observer_latitude_deg=observer_latitude_deg,
        latitude_parallax_sign=latitude_parallax_sign,
        longitude_parallax_sign=longitude_parallax_sign)
    return SourceProcedureResult('SS_III_V_SOURCE_LOCAL_SOLAR_CONTACTS',
        ('SS.3.42','SS.3.43','SS.3.44','SS.3.45','SS.3.46',
         'SS.3.47','SS.3.48','SS.3.49')+base.verses,
        {**base.values,'equinoctial_shadow_angula':equinoctial_shadow_angula,
         'source_local_rising_connected':True},
        'SS_LOCAL_ASCENDANT_AND_MERIDIAN_THROUGH_V_PARALLAX',
        'SOURCE_CLOCK_ANCHORS_REQUIRED; III/V READING_VARIANTS_REMAIN_DECLARED')
