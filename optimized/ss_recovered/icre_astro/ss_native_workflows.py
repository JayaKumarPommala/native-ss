"""SS_NATIVE connected computations for Chapters V, VII/VIII and XI.

These execute source arithmetic in traditional time/angle units. Interpretations
are named; unresolved source-frame choices are never assumed authoritative.
No Swiss/JPL/Keplerian functions are called in this module.
"""
from __future__ import annotations

from dataclasses import dataclass
from math import asin, cos, degrees, isfinite, radians, sin, sqrt
from typing import Callable

from .surya_siddhanta import SuryaSiddhanta, wrap180, wrap360
from .ss_native_end_to_end import (SourceProcedureResult, native_drikkarma,
                                    native_asterism_conjunction_step,
                                    native_solar_eclipse_contacts,
                                    native_pata_duration,
                                    native_verse_daily_motion)
from .ss_native_corpus_rules import lambana, nati


def finite(*values):
    if not all(isfinite(float(x)) for x in values):
        raise ValueError('finite source quantities required')


def _ss_tabular(ss: SuryaSiddhanta):
    if ss.use_text_sine:
        return ss
    return SuryaSiddhanta(ss.profile, use_text_sine=True)


def native_observer_parallax(ss:SuryaSiddhanta, *,
                             sun_longitude_deg:float,
                             ascendant_deg:float,
                             meridian_ecliptic_deg:float,
                             observer_latitude_deg:float,
                             latitude_parallax_sign:int) -> SourceProcedureResult:
    """V.3–12, source trijyā, udaya, madhyajyā, dṛkkṣepa, dṛggati.

    Caller supplies traditional ascendant and meridian ecliptic from the
    rising-times calculation (III.43–51). The V.7 divisor is reconstructed
    with the received reading used in the bundled corpus. Signs of nati
    require the observer's source horizon-direction branch, passed explicitly.
    """
    finite(sun_longitude_deg, ascendant_deg, meridian_ecliptic_deg,
           observer_latitude_deg)
    if latitude_parallax_sign not in (-1,1):
        raise ValueError('explicit north/south nati sign required')
    if abs(observer_latitude_deg)>=90:
        raise ValueError('polar ascendant requires another rising-times branch')
    ss=_ss_tabular(ss)
    R=ss.R
    max_decl_sin=ss.p('trig.maxdecl_sine')
    cosphi=cos(radians(observer_latitude_deg))
    # V.3: udaya-jyā from orient-sine of the lagna.
    udayajya=R*ss.sn(ascendant_deg)*(max_decl_sin/R)/cosphi
    if abs(udayajya)>R+1e-8:
        raise ValueError('source orient-sine beyond trijya')
    udayajya=max(-R,min(R,udayajya))
    decl_m=degrees(asin(max(-1,min(1,ss.sn(meridian_ecliptic_deg)*max_decl_sin/R))))
    # V.4–5: source meridian zenith-distance with signed declination.
    zenith_deg=abs(observer_latitude_deg-decl_m)
    madhya_jya=R*ss.sn(zenith_deg)
    # V.5–6: subtract squared cross term and take the square root.
    cross=madhya_jya*udayajya/R
    dks=sqrt(max(0.,madhya_jya*madhya_jya-cross*cross))
    driggati=sqrt(max(0.,R*R-dks*dks))
    lb=lambana(sun_longitude_deg,meridian_ecliptic_deg,driggati,radius=R).values['lambana_ghatika']
    na=latitude_parallax_sign*nati(dks).values['nati_arcmin']
    return SourceProcedureResult('SS_V_3_12_OBSERVER_PARALLAX',
        tuple(f'SS.5.{i}' for i in range(3,13)),
        {'lagna_deg':wrap360(ascendant_deg),
         'madhya_lagna_deg':wrap360(meridian_ecliptic_deg),
         'source_meridian_declination_deg':decl_m,
         'source_meridian_zenith_distance_deg':zenith_deg,
         'udayajya_source_units':udayajya,
         'madhyajya_source_units':madhya_jya,
         'drikksepa_source_units':dks,
         'driggati_source_units':driggati,
         'signed_lambana_ghatika':lb,
         'signed_nati_arcmin':na,
         'latitude_parallax_sign':latitude_parallax_sign},
         'SS_V_3_12_ORIENT_MERIDIAN_JYA_AND_DIVISION_FROM_CORPUS',
         'SOURCE_READING; III_43_51_LAGNA_MUST_BE_SUPPLIED; V_7_DIVISOR_EDITION_CHECK_REQUIRED')


def native_solar_contacts_with_observer(ss:SuryaSiddhanta, *,
        conjunction_ahargana:float,
        ascendant_at:Callable[[float],float],
        meridian_lagna_at:Callable[[float],float],
        observer_latitude_deg:float,
        latitude_parallax_sign:int,
        longitude_parallax_sign:int|None=None) -> SourceProcedureResult:
    """Connect Chapter V observer source parallax to iterative eclipse contacts.

    Ascendant and meridian-angle providers MUST be source III procedures.
    No default observer, geometric Earth vector or modern horizon is invented.
    """
    if not callable(ascendant_at) or not callable(meridian_lagna_at):
        raise TypeError('source ascendant and meridian functions required')
    ss=_ss_tabular(ss)
    def at(t):
        sun=ss.position('SUN',t,with_velocity=False)
        return native_observer_parallax(ss,
            sun_longitude_deg=sun.true_longitude,
            ascendant_deg=ascendant_at(t),
            meridian_ecliptic_deg=meridian_lagna_at(t),
            observer_latitude_deg=observer_latitude_deg,
            latitude_parallax_sign=latitude_parallax_sign).values
    # Parallax V.8–9 already has east/west sign in sine of Sun−meridian.
    # The contact routine instead expects magnitude + separate direction.
    mid=at(conjunction_ahargana)
    sign=longitude_parallax_sign if longitude_parallax_sign is not None else (1 if mid['signed_lambana_ghatika']>=0 else -1)
    if sign not in (-1,1):raise ValueError('parallax sign')
    if sign != (1 if mid['signed_lambana_ghatika']>=0 else -1):
        raise ValueError('provided longitude sign contradicts source meridian geometry')
    # Require sign not to flip across contact interval; a sign change is a
    # source branch that the base contact solver cannot represent consistently.
    def lb(t):
        z=at(t)['signed_lambana_ghatika']
        if abs(z)>1e-11 and (1 if z>0 else -1)!=sign:
            raise ValueError('longitude parallax hemisphere changes within eclipse')
        return abs(z)
    sun=native_verse_daily_motion(ss,'SUN',conjunction_ahargana).values['true_motion_arcmin_day']
    moon=native_verse_daily_motion(ss,'MOON',conjunction_ahargana).values['true_motion_arcmin_day']
    msun=360*ss.p('rev.SUN')/ss.D*60
    mmoon=360*ss.p('rev.MOON')/ss.D*60
    result=native_solar_eclipse_contacts(
        conjunction_ahargana=conjunction_ahargana,
        sun_true_speed_arcmin_day=sun,sun_mean_speed_arcmin_day=msun,
        moon_true_speed_arcmin_day=moon,moon_mean_speed_arcmin_day=mmoon,
        lunar_latitude_arcmin=lambda t:60*ss.position('MOON',t,with_velocity=False).latitude_deg,
        longitude_parallax_ghatika=lb,
        latitude_parallax_arcmin=lambda t:at(t)['signed_nati_arcmin'],
        longitude_parallax_sign=sign)
    return SourceProcedureResult('SS_III_V_OBSERVER_SOLAR_ECLIPSE',
        ('SS.3.43','SS.3.44','SS.3.45','SS.3.46','SS.3.47','SS.3.48',
         'SS.3.49','SS.3.50','SS.3.51')+result.verses,
        {**result.values,'source_observer_midpoint':mid},
        'SS_LAGNA_INPUT_TO_V_3_12_TO_V_13_17',
        'CONNECTED_TRADITIONAL_WORKFLOW; V.7 AND III LAGNA_INTERPRETATION_REMAIN_EDITION_SENSITIVE')


def native_stellar_conjunction_scan(ss:SuryaSiddhanta, *,body:str,
        start_ahargana:float,end_ahargana:float,
        star_dhruvaka_deg:float,star_source_latitude_arcmin:float,
        equinoctial_shadow_angula:float,
        source_meridian_distance_nadi:Callable[[float],float],
        source_half_day_nadi:Callable[[float],float],
        source_meridian_hemisphere:Callable[[float],str],
        source_declination_plus_quadrant:Callable[[float],float],
        step_days:float=0.25)->SourceProcedureResult:
    """VII dṛkkarma → VIII corrected-star conjunction, all repeated roots.

    Historical polar-to-ecliptic star frame mapping is a declared hypothesis;
    the numerical result is never labeled a physical stellar-cart crossing.
    """
    from .events import _adaptive_roots
    finite(start_ahargana,end_ahargana,star_dhruvaka_deg,
           star_source_latitude_arcmin,equinoctial_shadow_angula,step_days)
    if start_ahargana>=end_ahargana or step_days<=0:raise ValueError('interval')
    if not all(callable(fn) for fn in (source_meridian_distance_nadi,
             source_half_day_nadi,source_meridian_hemisphere,
             source_declination_plus_quadrant)):
        raise TypeError('traditional dṛkkarma observer functions required')
    if (end_ahargana-start_ahargana)/step_days>1_000_000:
        raise ValueError('too many scan steps; slice interval')
    ss=_ss_tabular(ss)
    def star(t):
        return native_drikkarma(true_longitude_deg=star_dhruvaka_deg,
            latitude_arcmin=star_source_latitude_arcmin,
            equinoctial_shadow_angula=equinoctial_shadow_angula,
            meridian_distance_nadi=source_meridian_distance_nadi(t),
            day_half_nadi=source_half_day_nadi(t),
            declination_of_lon_plus_90_deg=source_declination_plus_quadrant(t),
            hemisphere=source_meridian_hemisphere(t)).values['source_apparent_longitude_deg']
    def difference(t):
        return wrap180(ss.position(body,t,with_velocity=False).true_longitude-star(t))
    r=_adaptive_roots(difference,start_ahargana,end_ahargana,step_days)
    roots=[]
    for t in r:
        if abs(difference(t))>=1e-5:continue  # exclude 180° discontinuity
        g=native_verse_daily_motion(ss,body,t).values['true_motion_arcmin_day']
        first=native_asterism_conjunction_step(
            star_dhruvaka_deg=star_dhruvaka_deg,
            corrected_star_longitude_deg=star(t),
            planet_true_longitude_deg=ss.position(body,t,with_velocity=False).true_longitude,
            planet_native_speed_arcmin_day=g).values if abs(g)>1.e-10 else None
        roots.append({'ahargana':t,'star_apparent_longitude_deg':star(t),
                      'planet_longitude_deg':ss.position(body,t,with_velocity=False).true_longitude,
                      'planet_source_speed_arcmin_day':g,
                      'motion_direction':'RETROGRADE' if g<0 else 'DIRECT' if g>0 else 'STATIONARY',
                      'verse_first_order_conjunction':first})
    return SourceProcedureResult('SS_VII_VIII_CORRECTED_STAR_CONJUNCTION_SCAN',
        ('SS.7.7','SS.7.8','SS.7.9','SS.7.10','SS.7.11','SS.8.14','SS.8.15'),
        {'body':body,'crossings':roots,'count':len(roots),'interval':[start_ahargana,end_ahargana]},
        'NATIVE_DRIKKARMA_AT_EACH_TIME_AND_ALL_DIRECT_RETROGRADE_ROOTS',
        'STAR_DHRUVAKA_TO_ECLIPTIC_AND_OBSERVER_NATA_HYPOTHESIS_MUST_BE_EXPLICIT')


def native_pata_midpoint_scan(ss:SuryaSiddhanta, *,
        start_ahargana:float,end_ahargana:float,
        step_days:float=0.25,max_offset_days:float=3.,
        declination_tolerance_arcmin:float=0.05,
        ayana_reading:str='SOURCE_SIDEREAL') -> SourceProcedureResult:
    """SS XI.6–13 source-parameter declination-equality iteration.

    Begin with a sum-longitude branch, then refine toward true equal signed
    declination *magnitudes* using source II.28/58; solar and lunar longitudes
    and Moon's pāta are recomputed in every pass. No physical ephemeris.
    This is a documented numerical realization of XI.9–13, not a claim of
    unique historical commentary interpretation.
    """
    from .events import _adaptive_roots
    from .ss_applications import SSAstronomy
    from .ss_native_chapter_closure import native_pata_ayana_candidates
    finite(start_ahargana,end_ahargana,step_days,max_offset_days,declination_tolerance_arcmin)
    if end_ahargana<=start_ahargana or step_days<=0 or max_offset_days<=0 or declination_tolerance_arcmin<=0:
        raise ValueError('invalid range')
    if ayana_reading not in ('SOURCE_SIDEREAL','SS_LIBRATION_ADDED','SS_LIBRATION_SUBTRACTED'):
        raise ValueError('unrecognized Chapter XI ayana reading')
    ss=_ss_tabular(ss)
    astro=SSAstronomy(ss)
    def source_decl(t):
        a=ss.position('SUN',t,with_velocity=False)
        b=ss.position('MOON',t,with_velocity=False)
        return (astro.declination(a.true_longitude).values['corrected_declination_deg'],
                astro.declination(b.true_longitude,b.latitude_deg).values['corrected_declination_deg'])
    def signed_sum(t,target):
        su=ss.position('SUN',t,with_velocity=False).true_longitude
        mo=ss.position('MOON',t,with_velocity=False).true_longitude
        return wrap180(su+mo-target)
    def diff(t):
        ds,dm=source_decl(t)
        return abs(dm)-abs(ds)
    events=[]
    for target,kind in ((0,'VAIDHRITI'),(180,'VYATIPATA')):
        candidates=[t for t in _adaptive_roots(lambda x:signed_sum(x,target),
            start_ahargana,end_ahargana,step_days) if abs(signed_sum(t,target))<1e-4]
        for seed in candidates:
            lo=max(start_ahargana,seed-max_offset_days)
            hi=min(end_ahargana,seed+max_offset_days)
            possible=[t for t in _adaptive_roots(diff,lo,hi,min(step_days,.1)) if abs(diff(t))*60<=declination_tolerance_arcmin]
            if not possible:
                events.append({'kind':kind,'seed_ahargana':seed,'status':'NO_DECLINATION_EQUALITY_IN_WINDOW',
                               'midpoint_ahargana':None})
                continue
            t=min(possible,key=lambda t:abs(t-seed))
            sun=ss.position('SUN',t,with_velocity=False)
            moon=ss.position('MOON',t,with_velocity=False)
            ds,dm=source_decl(t)
            # The native ayana test retains all source frame interpretations.
            # The caller explicitly chooses the primary reading; no silent
            # modern precession / sidereal convention is introduced.
            alternatives=native_pata_ayana_candidates(ss,
                sun_longitude_deg=sun.true_longitude,
                moon_longitude_deg=moon.true_longitude,
                ahargana=t).values['variants']
            chosen=alternatives[ayana_reading]['classification']
            ayana_match=(chosen=='VAIDHRITI_AYANA_BRANCH')
            proper=(chosen==kind+'_AYANA_BRANCH')
            sun_speed=native_verse_daily_motion(ss,'SUN',t).values['true_motion_arcmin_day']
            moon_speed=native_verse_daily_motion(ss,'MOON',t).values['true_motion_arcmin_day']
            mean_s=360*ss.p('rev.SUN')/ss.D*60
            mean_m=360*ss.p('rev.MOON')/ss.D*60
            dur=native_pata_duration(true_middle_ahargana=t,
                    sun_true_motion_arcmin_day=sun_speed,sun_mean_motion_arcmin_day=mean_s,
                    moon_true_motion_arcmin_day=moon_speed,moon_mean_motion_arcmin_day=mean_m).values
            events.append({'kind':kind,'seed_ahargana':seed,'midpoint_ahargana':t,
                'status':'SOURCE_DECLINATION_EQUALITY_AYANA_MATCH' if proper else 'AYANA_CONDITION_FAILED',
                'signed_sun_declination_deg':ds,'signed_moon_declination_deg':dm,
                'declination_magnitude_residual_arcmin':60*abs(abs(ds)-abs(dm)),
                'sum_longitude_seed_deg':target,
                'sum_longitude_at_midpoint_deg':wrap360(sun.true_longitude+moon.true_longitude),
                'same_ayana_approximation':ayana_match,
                'chosen_ayana_reading':ayana_reading,
                'all_ayana_readings':alternatives,
                'source_duration':dur})
    return SourceProcedureResult('SS_XI_6_15_PATA_MIDDLE_SCAN',
         tuple(f'SS.11.{i}' for i in range(6,16)),
         {'candidates':events,'count':len(events),
          'declination_refinement_tolerance_arcmin':declination_tolerance_arcmin,
          'maximum_seed_to_midpoint_days':max_offset_days,
          'chosen_ayana_reading':ayana_reading},
         'SS_XI_SUM_LONGITUDE_SEED_DECLINATION_ITERATION_AND_SOURCE_BHUKTI_DURATION',
         'SOURCE_INTERPRETATION_NOT_UNIQUE; EXPLICIT_AYANA_BRANCH_SELECTION; ROOT_SCAN_NOT_EXHAUSTIVE')


def native_lanka_lagna_from_prana(ss:SuryaSiddhanta,*,elapsed_prana_from_mesha_rise:float)->SourceProcedureResult:
    """SS III.43–46 equatorial rising table, 21600 prāṇa sidereal day.

    The caller establishes the epoch at which Aries rises at Laṅkā. It cannot
    replace an observer-specific oblique rising-time calculation or meridian
    point, which remain separately specified traditional inputs.
    """
    finite(elapsed_prana_from_mesha_rise)
    records=sorted(ss.tables['rising_lanka'],key=lambda x:x['idx'])
    if len(records)!=3 or [x['value'] for x in records]!=[1670,1795,1935]:
        raise ValueError('source rising table different: separate recension required')
    a,b,c=(float(x['value']) for x in records)
    lengths=[a,b,c,c,b,a,a,b,c,c,b,a]
    period=sum(lengths)
    if abs(period-21600)>1e-7:raise ValueError('source rising periods do not add to 21600 prana')
    instant=elapsed_prana_from_mesha_rise%period
    spent=0.
    for sign,length in enumerate(lengths):
        if instant<spent+length:
            longitude=30*(sign+(instant-spent)/length)
            break
        spent+=length
    else:
        longitude=0.;sign=0
    return SourceProcedureResult('SS_III_43_46_LANKA_RISING',
        ('SS.3.43','SS.3.44','SS.3.45','SS.3.46'),
        {'elapsed_prana':instant,'lagna_deg':longitude,'rasi_index_1_based':sign+1,
         'prana_in_sign':instant-spent,'full_day_prana':period,
         'rising_lengths_prana':lengths},
        'SS_THREE_RISING_PERIODS_LANKA_AND_SIGN_INTERPOLATION',
        'EQUATORIAL_LANKA_RISING; NOT_LOCAL_OBSERVER_OBLIQUE_ASCENSION')
