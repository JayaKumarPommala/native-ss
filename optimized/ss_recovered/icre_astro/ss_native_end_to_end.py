"""Connected SOURCE-ONLY Sūrya Siddhānta calculations, experimental readings.

No Keplerian orbital elements, ephemerides, or independently calculated modern
apparent positions are imported here. A computed formula is not a certification
of an entire chapter. The returned provenance distinguishes source readings.
"""
from __future__ import annotations
from dataclasses import dataclass
from math import floor, isfinite, sqrt
from typing import Callable

from .surya_siddhanta import BODIES, INNER, OUTER, wrap360
from .ss_ch2_verse_motion import verse_true_daily_motion
from .ss_native_corpus_rules import eclipse_diameters


@dataclass(frozen=True)
class SourceProcedureResult:
    name: str
    verses: tuple[str, ...]
    values: dict
    reading: str
    qualification: str


def _finite(*xs):
    if not all(isfinite(float(x)) for x in xs):
        raise ValueError('nonfinite SS source input')


def _sine_bracket(ss, anomaly_deg):
    """Return adjacent SS 225′ tabular RSINE entries for the manda dorjya.

    Angles are folded into their quadrantal *bhuja* arc. Table entries are
    unnormalised sine lengths in the source trijyā. The upper endpoint at 90°
    uses the final interval, so no out-of-bounds or repeated terminal entry.
    """
    k=wrap360(anomaly_deg)
    quadrant=k%180.0
    bhuja=quadrant if quadrant<=90 else 180-quadrant
    segment=min(int(floor(bhuja/3.75)),23)
    return ss.sines[segment],ss.sines[segment+1],segment,bhuja


def native_verse_daily_motion(ss, body: str, ahargana: float,
                                   *, radius_reading:str='TRIJYA') -> SourceProcedureResult:
    """Connect the actual SS II.47–51 tabular gati routine to II.43–44 stages.

    The separate longitude kernel's numeric speed is deliberately never read.
    In the received-text branch the mandocca rate comes from original SS
    Kalpa/apogee revolution counts and the final hypotenuse comes from the
    fourth (complete śīghra) operation, not an orbital proxy.
    """
    if body not in BODIES: raise ValueError('unknown SS body')
    if radius_reading not in ('TRIJYA','COSINE_SECOND_EQUATION'):
        raise ValueError('unknown SS II.50-51 commentary reading')
    _finite(ahargana)
    # Use the original SS 225′ tabular sine in *every* correction stage.
    # The repository default supports analytic sine for comparison, but this
    # operator must never depend on that comparison-mode convenience.
    if not ss.use_text_sine:
        from .surya_siddhanta import SuryaSiddhanta
        ss=SuryaSiddhanta(ss.profile,use_text_sine=True)
    t=float(ahargana)
    mean=ss.mean(body,t)
    apsis=ss.apsis(body,t)
    if body=='MOON':
        apsis_speed=360*ss.p('rev.MOON_APOGEE')/ss.D*60
    else:
        apsis_speed=360*ss.p('rev.'+body+'_APSIS')/ss.kalpa_days*60
    if body in INNER:
        mean_speed=360*ss.p('rev.SUN')/ss.D*60
    else:
        mean_speed=360*ss.p('rev.'+body)/ss.D*60
    sighrocca_speed=None; hyp=None; final_sighra_equation=None
    if body in ('SUN','MOON'):
        second=mean
        final_sighra=None
    else:
        sig=ss.sighrocca(body,t)
        half_s,_=ss.sighra(body,mean,sig)
        first=wrap360(mean+half_s/2)
        half_m=ss.manda(body,first,apsis)
        second=wrap360(first+half_m/2)
        mand=ss.manda(body,second,apsis)
        third=wrap360(mean+mand)
        final_sighra_equation,hyp=ss.sighra(body,third,sig)
        sighrocca_speed=(360*ss.p('rev.SUN')/ss.D*60 if body in OUTER
            else 360*ss.p('rev.'+body+'_sighra')/ss.D*60)
        final_sighra=(sig,hyp)
    anomaly=wrap360(apsis-second)
    gata,gamya,segment,bhuja=_sine_bracket(ss,anomaly)
    epicycle=ss.epicycle(body,'manda',anomaly)
    second_radius=(ss.R*abs(ss.sn((final_sighra_equation or 0)+90))
                   if radius_reading=='COSINE_SECOND_EQUATION' and hyp is not None
                   else None)
    result=verse_true_daily_motion(mean_motion_arcmin_day=mean_speed,
         mandocca_motion_arcmin_day=apsis_speed,gata_sine=gata,
         gamya_sine=gamya,manda_epicycle_degrees=epicycle,
         manda_anomaly_degrees=anomaly,sighrocca_motion_arcmin_day=sighrocca_speed,
         final_sighra_hypotenuse=hyp,sine_radius=ss.R,
         effective_second_radius=second_radius)
    return SourceProcedureResult('SS_NATIVE_II_47_51_CONNECTED',result.verse_ids,
        {'body':body,'ahargana':t,'mean_motion_arcmin_day':mean_speed,
         'mandocca_motion_arcmin_day':apsis_speed,'manda_argument_deg':anomaly,
         'manda_bhuja_deg':bhuja,'sine_bracket_index':segment,
         'gata_sine_source_units':gata,'gamya_sine_source_units':gamya,
         'manda_epicycle_degrees':epicycle,'final_sighra_hypotenuse_source_units':hyp,
         'sighrocca_speed_arcmin_day':sighrocca_speed,
         'radius_reading':radius_reading,'second_radius_source_units':second_radius or ss.R,
         'manda_motion_arcmin_day':result.manda_motion_arcmin_day,
         'true_motion_arcmin_day':result.true_motion_arcmin_day,
         'direction':result.direction},
        'SS_II_50_51_'+radius_reading+'_WITH_SOURCE_225_PRIME_TABLE',
        'CONNECTED_SOURCE_READING_NOT_CRITICALLY_CERTIFIED')


def native_solar_eclipse_contacts(*, conjunction_ahargana:float,
       sun_true_speed_arcmin_day:float,sun_mean_speed_arcmin_day:float,
       moon_true_speed_arcmin_day:float,moon_mean_speed_arcmin_day:float,
       lunar_latitude_arcmin:Callable[[float],float],
       longitude_parallax_ghatika:Callable[[float],float],
       latitude_parallax_arcmin:Callable[[float],float],
       longitude_parallax_sign:int,
       tolerance_ghatika:float=1e-7,max_iterations:int=80)->SourceProcedureResult:
    """SS IV/V source-arithmetic solar ingress/egress reconstruction.

    The lambana and nati callbacks MUST implement SS V.3–12 from source
    observer lagna and dṛkkṣepa. Signed lambana must be selected explicitly
    (the source's east/west branches); the implementation does not assume an
    observing longitude or transform modern topocentric vectors.

    Equation: local conjunction = true conjunction +/− lambana/60 civil day.
    Source limb half-duration uses apparent SS diameters and corrected nati,
    then VI/V.14–17-style repeated contact corrections. Nonconvergent events
    remain unresolved, never silently replaced by a modern event solution.
    """
    _finite(conjunction_ahargana,sun_true_speed_arcmin_day,
            sun_mean_speed_arcmin_day,moon_true_speed_arcmin_day,
            moon_mean_speed_arcmin_day,tolerance_ghatika)
    if longitude_parallax_sign not in (-1,1):raise ValueError('explicit parallax orientation (+1/-1) required')
    if not all(callable(f) for f in (lunar_latitude_arcmin,longitude_parallax_ghatika,latitude_parallax_arcmin)):
        raise TypeError('three source correction callbacks required')
    if tolerance_ghatika<=0 or max_iterations<1:raise ValueError('invalid iteration')
    v=moon_true_speed_arcmin_day-sun_true_speed_arcmin_day
    if v<=0:raise ValueError('positive source relative speed required')
    discs=eclipse_diameters(sun_true_speed_arcmin_day,sun_mean_speed_arcmin_day,
                           moon_true_speed_arcmin_day,moon_mean_speed_arcmin_day).values
    radius=(discs['sun_diameter_arcmin']+discs['moon_diameter_arcmin'])/2
    inner=abs(discs['sun_diameter_arcmin']-discs['moon_diameter_arcmin'])/2
    def lc(t):
        val=float(longitude_parallax_ghatika(t));_finite(val)
        return longitude_parallax_sign*val/60
    def apparent_lat(t):
        lat=float(lunar_latitude_arcmin(t));nati=float(latitude_parallax_arcmin(t))
        _finite(lat,nati)
        return lat+nati
    middle=float(conjunction_ahargana)
    mid_converged=False
    for mi in range(1,max_iterations+1):
        trial=conjunction_ahargana+lc(middle)
        if abs(trial-middle)*60<tolerance_ghatika:
            middle=trial;mid_converged=True;break
        middle=(trial+middle)/2
    midlat=abs(apparent_lat(middle))
    eclipse='NONE' if midlat>=radius else ('CENTRAL_LIMIT' if midlat<inner else 'PARTIAL')
    # Contact correction repeats the parallax calculation at each contact.
    def contact(sign,thresh):
        if midlat>=thresh:return None,0,False
        half=sqrt(max(0,thresh*thresh-midlat*midlat))/v
        t=middle+sign*half
        for n in range(1,max_iterations+1):
            lat=abs(apparent_lat(t))
            if lat>=thresh:return None,n,False
            trial=conjunction_ahargana+lc(t)+sign*sqrt(max(0,thresh*thresh-lat*lat))/v
            if abs(trial-t)*60<tolerance_ghatika:return trial,n,True
            t=(trial+t)/2
        return None,max_iterations,False
    details={};iters={}
    for label,sgn,limit in (('first_contact',-1,radius),('last_contact',1,radius),
         ('internal_begin',-1,inner),('internal_end',1,inner)):
        if eclipse=='NONE' or (label.startswith('internal') and eclipse!='CENTRAL_LIMIT'):
            details[label]=None;iters[label]=0
        else:
            tt,n,success=contact(sgn,limit);details[label]=tt;iters[label]=n
    all_solved=mid_converged and (eclipse=='NONE' or
        (details['first_contact'] is not None and details['last_contact'] is not None and
        (eclipse!='CENTRAL_LIMIT' or (details['internal_begin'] is not None and details['internal_end'] is not None))))
    return SourceProcedureResult('SS_V_SOLAR_PARALLAX_CONTACTS',
        tuple(f'SS.5.{j}' for j in range(1,18)),
        {'geocentric_conjunction_ahargana':conjunction_ahargana,
         'apparent_conjunction_ahargana':middle,
         'parallax_orientation':longitude_parallax_sign,
         'sun_diameter_arcmin':discs['sun_diameter_arcmin'],
         'moon_diameter_arcmin':discs['moon_diameter_arcmin'],
         'source_apparent_lunar_latitude_arcmin':midlat,
         'eclipse_classification':eclipse,'contacts_ahargana':details,
         'iterations':iters,'all_required_contacts_converged':all_solved},
        'SS_V_LAMBANA_NATI_ITERATIVE_CONTACT_RECONSTRUCTION',
        'SOURCE_CONSTRUCTED_PARTIAL_V_14_17; not yet a critically verified local eclipse')


def native_asterism_conjunction_step(*,star_dhruvaka_deg:float,
          corrected_star_longitude_deg:float,planet_true_longitude_deg:float,
          planet_native_speed_arcmin_day:float) -> SourceProcedureResult:
    """SS VIII.14–15: source longitude remainder divided by graha bhukti.

    The corrected star longitude MUST be returned by an independently
    implemented traditional dṛkkarma stage (not an ICRS or modern sky value).
    Positive days mean future and negative days past; retrograde naturally
    reverses the time direction. This is the verse's first-order time step,
    not a guarantee of a conjunction after nonlinear planetary motion.
    """
    _finite(star_dhruvaka_deg,corrected_star_longitude_deg,
            planet_true_longitude_deg,planet_native_speed_arcmin_day)
    if planet_native_speed_arcmin_day==0:raise ValueError('stationary: source first-order division undefined')
    rem=(corrected_star_longitude_deg-planet_true_longitude_deg+180)%360-180
    # The source formula divides the remaining angle (liptā) by daily liptā.
    days=rem*60/planet_native_speed_arcmin_day
    return SourceProcedureResult('SS_VIII_14_15_CONJUNCTION_STEP',
       ('SS.8.14','SS.8.15'),
       {'star_dhruvaka_deg':star_dhruvaka_deg,
        'corrected_star_longitude_deg':corrected_star_longitude_deg,
        'planet_longitude_deg':planet_true_longitude_deg,
        'longitude_difference_arcmin':rem*60,
        'planet_native_motion_arcmin_day':planet_native_speed_arcmin_day,
        'time_to_conjunction_days_first_order':days,
        'relative_time_branch':'FUTURE' if days>0 else 'PAST' if days<0 else 'NOW',
        'retrograde':planet_native_speed_arcmin_day<0},
       'SS_VIII_FIRST_ORDER_REMAINDER_BY_BHUKTI',
       'DṚKKARMA_CORRECTED_STAR_LONGITUDE_CALLER_PREREQUISITE')


def native_solar_eclipse_interval_scan(*,ss,start_ahargana:float,
       end_ahargana:float,longitude_parallax_ghatika:Callable[[float],float],
       latitude_parallax_arcmin:Callable[[float],float],
       longitude_parallax_sign:int,step_days:float=0.25)->SourceProcedureResult:
    """Combine native II gati and IV syzygy with V parallax/contact routine.

    Observer-dependent parallax MUST be supplied as source V.3–12 functions.
    The method uses no modern orbital positions or externally computed velocity.
    It remains a source-reconstruction candidate until the native Chapter V
    nonagesimal/dṛkkṣepa preprocessing and correction branches are authenticated.
    """
    from .events import moon_sun_phase_roots
    _finite(start_ahargana,end_ahargana,step_days)
    if end_ahargana<=start_ahargana or step_days<=0:raise ValueError('invalid interval')
    if not callable(longitude_parallax_ghatika) or not callable(latitude_parallax_arcmin):
        raise TypeError('source observer parallax callables required')
    # Use the identical table-based source configuration for the syzygy,
    # latitude, and daily motion stages; the general repo defaults to an
    # analytic-sine convenience configuration and must not leak it here.
    if not ss.use_text_sine:
        from .surya_siddhanta import SuryaSiddhanta
        ss=SuryaSiddhanta(ss.profile,use_text_sine=True)
    roots=moon_sun_phase_roots(ss,0,start_ahargana,end_ahargana,step_days)
    msun=360*ss.p('rev.SUN')/ss.D*60
    mmoon=360*ss.p('rev.MOON')/ss.D*60
    events=[]
    for t in roots:
        sun=native_verse_daily_motion(ss,'SUN',t).values['true_motion_arcmin_day']
        moon=native_verse_daily_motion(ss,'MOON',t).values['true_motion_arcmin_day']
        event=native_solar_eclipse_contacts(conjunction_ahargana=t,
            sun_true_speed_arcmin_day=sun,sun_mean_speed_arcmin_day=msun,
            moon_true_speed_arcmin_day=moon,moon_mean_speed_arcmin_day=mmoon,
            lunar_latitude_arcmin=lambda x:60*ss.position('MOON',x,with_velocity=False).latitude_deg,
            longitude_parallax_ghatika=longitude_parallax_ghatika,
            latitude_parallax_arcmin=latitude_parallax_arcmin,
            longitude_parallax_sign=longitude_parallax_sign)
        events.append(event.values)
    return SourceProcedureResult('SS_II_IV_V_SOLAR_INTERVAL_SCAN',
       ('SS.2.47','SS.2.48','SS.2.49','SS.2.50','SS.2.51',
         'SS.4.6','SS.4.7','SS.4.8','SS.5.3','SS.5.9','SS.5.10','SS.5.13','SS.5.17'),
       {'events':events,'new_moon_roots':len(roots),
        'potential_observer_eclipses':sum(e['eclipse_classification']!='NONE' for e in events),
        'all_event_contacts_converged':all(e['all_required_contacts_converged'] for e in events)},
       'CONNECTED_NATIVE_SOURCE_READINGS_WITH_EXPLICIT_OBSERVER_PARALLAX',
       'RESEARCH_SOURCE_RECONSTRUCTION_NOT_FULL_SOLAR_ECLIPSE_CERTIFICATION')


def native_pata_duration(*, true_middle_ahargana:float,
       sun_true_motion_arcmin_day:float,sun_mean_motion_arcmin_day:float,
       moon_true_motion_arcmin_day:float,moon_mean_motion_arcmin_day:float)->SourceProcedureResult:
    """SS XI.14–15: duration and start/end for a *supplied true pāta middle*.

    XI.9–13 must first establish that middle as a genuine source event; the
    caller cannot substitute an arbitrary equality candidate and call it a
    certified Vyatīpāta/Vaidhṛti. The rule is half-sum of apparent source
    diameters × 60 / difference of true daily motions, measured in nāḍīs.
    """
    _finite(true_middle_ahargana,sun_true_motion_arcmin_day,
       sun_mean_motion_arcmin_day,moon_true_motion_arcmin_day,
       moon_mean_motion_arcmin_day)
    rel=moon_true_motion_arcmin_day-sun_true_motion_arcmin_day
    if rel<=0:raise ValueError('source Moon–Sun relative daily motion must be positive')
    diam=eclipse_diameters(sun_true_motion_arcmin_day,sun_mean_motion_arcmin_day,
                            moon_true_motion_arcmin_day,moon_mean_motion_arcmin_day).values
    half=(diam['sun_diameter_arcmin']+diam['moon_diameter_arcmin'])/2*60/rel
    middle=float(true_middle_ahargana)
    return SourceProcedureResult('SS_XI_14_15_PATA_DURATION',('SS.11.14','SS.11.15'),
        {'true_middle_ahargana':middle,'source_half_duration_nadi':half,
         'source_total_duration_nadi':half*2,
         'start_ahargana':middle-half/60,
         'end_ahargana':middle+half/60,
         'sun_diameter_arcmin':diam['sun_diameter_arcmin'],
         'moon_diameter_arcmin':diam['moon_diameter_arcmin'],
         'relative_motion_arcmin_day':rel},
        'SS_XI_14_15_DIAMETERS_AND_BHUKTI_ARITHMETIC',
        'MIDDLE_FROM_SS_XI_9_13_IS_REQUIRED; THIS_FUNCTION_DOES_NOT_DETERMINE_PATA_OCCURRENCE')


def native_drikkarma(*,true_longitude_deg:float,latitude_arcmin:float,
       equinoctial_shadow_angula:float,meridian_distance_nadi:float,
       day_half_nadi:float,declination_of_lon_plus_90_deg:float,
       hemisphere:str)->SourceProcedureResult:
    """SS VII.7–11: akṣa and ayana dṛkkarma in source units.

    Akṣa: |latitude in liptā| × equinoctial shadow / 12 × nata / day-half,
    additive west/subtractive east for northern latitude and reversed for
    southern latitude. Ayana: latitude liptā × |declination(longitude+90°)|
    yields source vikala (arcseconds), subtract for matching declination and
    latitude signs, add for differing signs.

    The declination must be supplied from SS II's native declination rule,
    not an ephemeris. The reference frame and observer's nata and half-day
    must be coherent. This function is a SOURCE arithmetic operation, not
    a substitute for authenticating all of Chapters III, VII, and VIII.
    """
    _finite(true_longitude_deg,latitude_arcmin,equinoctial_shadow_angula,
            meridian_distance_nadi,day_half_nadi,declination_of_lon_plus_90_deg)
    if hemisphere not in ('EAST_OF_MERIDIAN','WEST_OF_MERIDIAN'):
        raise ValueError('source meridian hemisphere must be explicit')
    if equinoctial_shadow_angula<0 or meridian_distance_nadi<0 or day_half_nadi<=0:
        raise ValueError('nonnegative traditional dimensions and positive half-day required')
    if meridian_distance_nadi>day_half_nadi:
        raise ValueError('nata nadi cannot exceed source day half without separate night-arc branch')
    aksha_mag_arcmin=(abs(latitude_arcmin)*equinoctial_shadow_angula/12*
                      meridian_distance_nadi/day_half_nadi)
    west=hemisphere=='WEST_OF_MERIDIAN'
    # Northern vikṣepa: subtract in eastern half / add in western;
    # southern vikṣepa reverses the two branches (VII.9).
    aksha_sign=(1 if west else -1)*(1 if latitude_arcmin>=0 else -1)
    aksha_arcmin=aksha_sign*aksha_mag_arcmin
    ayana_mag_arcsec=abs(latitude_arcmin)*abs(declination_of_lon_plus_90_deg)
    # VII.10: different direction add, same direction subtract.
    same=(latitude_arcmin>=0)==(declination_of_lon_plus_90_deg>=0)
    ayana_arcsec=(-1 if same else 1)*ayana_mag_arcsec
    if latitude_arcmin==0 or declination_of_lon_plus_90_deg==0:ayana_arcsec=0
    appar=wrap360(true_longitude_deg+aksha_arcmin/60+ayana_arcsec/3600)
    return SourceProcedureResult('SS_VII_7_11_NATIVE_DRIKKARMA',
        tuple(f'SS.7.{i}' for i in range(7,12)),
        {'true_longitude_deg':wrap360(true_longitude_deg),
         'aksha_correction_arcmin':aksha_arcmin,
         'ayana_correction_arcsec':ayana_arcsec,
         'source_apparent_longitude_deg':appar,
         'observer_meridian_hemisphere':hemisphere,
         'equinoctial_shadow_angula':equinoctial_shadow_angula,
         'meridian_distance_nadi':meridian_distance_nadi,
         'day_half_nadi':day_half_nadi},
        'SS_VII_AKSHA_AND_AYANA_VERSE_CORRECTIONS',
        'SOURCE_DECLINATION_NATA_HALF_DAY_REQUIRED; STAR_FRAME_INTERPRETATION_SEPARATE')
