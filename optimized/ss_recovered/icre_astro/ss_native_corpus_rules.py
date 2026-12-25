"""Literal arithmetic transcriptions of specified formulas in the bundled SS corpus.

These computations are SS_NATIVE; not modern orbit/geometry substitutions.
Provenance is the bundled *research corpus*, which may require edition collation.
Input quantities must already be expressed in the source formula's units.
"""
from __future__ import annotations
from dataclasses import dataclass
from math import atan, degrees, sqrt, sin, radians, isfinite

@dataclass(frozen=True)
class NativeRule:
    formula_id: str
    verses: tuple[str,...]
    values: dict
    source: str = 'SS_RESEARCH_CORPUS'
    status: str = 'SOURCE_FORMULA_TRANSCRIBED_NOT_EDITION_CERTIFIED'


def _valid(*values):
    if not all(isfinite(float(x)) for x in values): raise ValueError('all inputs must be finite')


def eclipse_diameters(sun_true_motion, sun_mean_motion, moon_true_motion, moon_mean_motion):
    """SS IV.1–5. Linear diameters in arcminutes; source solar distance constants.

    Shadow result is retained in source yojana arithmetic, not converted to arcminutes.
    """
    _valid(sun_true_motion,sun_mean_motion,moon_true_motion,moon_mean_motion)
    if min(sun_true_motion,sun_mean_motion,moon_true_motion,moon_mean_motion)<=0: raise ValueError('positive motions required')
    solar_diameter_yojana = 6500 * sun_true_motion/sun_mean_motion
    lunar_diameter_yojana = 480 * moon_true_motion/moon_mean_motion
    return NativeRule('F.diameters',('SS.4.1','SS.4.2','SS.4.3','SS.4.4','SS.4.5'), {
        'sun_diameter_arcmin': solar_diameter_yojana*(324000/4331500)/15,
        'moon_diameter_arcmin': lunar_diameter_yojana/15,
        'sun_diameter_yojana': solar_diameter_yojana,
        'moon_diameter_yojana': lunar_diameter_yojana,
        'shadow_diameter_yojana': 1600*moon_true_motion/moon_mean_motion - (solar_diameter_yojana-1600)*480/6500,
    })


def latitude_from_equinoctial_shadow(palabha, gnomon=12.):
    _valid(palabha,gnomon)
    if gnomon<=0 or palabha<0:raise ValueError('nonnegative shadow and positive gnomon required')
    return NativeRule('F.latitude_from_shadow',('SS.3.13','SS.3.14'),{'latitude_magnitude_deg':degrees(atan(palabha/gnomon)), 'hemisphere':'UNSPECIFIED'})


def nati(drikksepa):
    _valid(drikksepa)
    return NativeRule('F.nati',('SS.5.10','SS.5.11','SS.5.12'),{'nati_arcmin':drikksepa/70.,'drikksepa_source_units':drikksepa})


def lambana(sun_longitude_deg, meridian_longitude_deg, drggati, radius=3438.):
    _valid(sun_longitude_deg,meridian_longitude_deg,drggati,radius)
    if drggati<0 or radius<=0:raise ValueError('nonnegative drggati and positive radius required')
    half_r = radius/2
    return NativeRule('F.lambana',('SS.5.3','SS.5.4','SS.5.5','SS.5.6','SS.5.7','SS.5.8','SS.5.9'),{
        'lambana_ghatika':radius*sin(radians(sun_longitude_deg-meridian_longitude_deg))*drggati/(half_r*half_r),
        'source_half_radius':half_r})


def eclipsed_linear_arcmin(diameter_one_arcmin, diameter_two_arcmin, latitude_arcmin, koti_arcmin):
    _valid(diameter_one_arcmin,diameter_two_arcmin,latitude_arcmin,koti_arcmin)
    if diameter_one_arcmin<=0 or diameter_two_arcmin<=0:raise ValueError('positive diameters required')
    g=(diameter_one_arcmin+diameter_two_arcmin)/2-sqrt(latitude_arcmin**2+koti_arcmin**2)
    return NativeRule('F.grasa_at',('SS.4.18','SS.4.19','SS.4.20','SS.4.21'),{'eclipsed_linear_arcmin':max(0.,g),'raw_grasa_arcmin':g})


def time_for_eclipse_grasa(diameter_one_arcmin,diameter_two_arcmin,latitude_arcmin,grasa_arcmin,relative_motion_arcmin_per_day):
    _valid(diameter_one_arcmin,diameter_two_arcmin,latitude_arcmin,grasa_arcmin,relative_motion_arcmin_per_day)
    if min(diameter_one_arcmin,diameter_two_arcmin,relative_motion_arcmin_per_day)<=0 or grasa_arcmin<0:raise ValueError('invalid eclipse measures')
    radial=(diameter_one_arcmin+diameter_two_arcmin)/2-grasa_arcmin
    square=radial**2-latitude_arcmin**2
    if square < -1e-10:raise ValueError('unreachable obscuration')
    return NativeRule('F.time_for_grasa',('SS.4.22','SS.4.23'),{'duration_ghatika':sqrt(max(0.,square))*60/relative_motion_arcmin_per_day})


def eclipse_perceptible(kind,grasa_arcmin,moon_diameter_arcmin=None):
    _valid(grasa_arcmin)
    if grasa_arcmin<0:raise ValueError('negative eclipse magnitude')
    if kind=='LUNAR':
        if moon_diameter_arcmin is None:raise ValueError('moon diameter required')
        _valid(moon_diameter_arcmin)
        if moon_diameter_arcmin<=0:raise ValueError('positive moon diameter required')
        visible=grasa_arcmin>=moon_diameter_arcmin/12
    elif kind=='SOLAR':visible=grasa_arcmin>3
    else:raise ValueError('SOLAR or LUNAR required')
    return NativeRule('F.perceptible',('SS.6.13',),{'perceptible_by_source_threshold':visible, 'not_a_modern_atmospheric_visibility_test':True})


def source_true_motion_stage(mean_speed, apsidal_speed, sighrocca_speed,
                             manda_epicycle_ratio, manda_anomaly_deg,
                             sighra_hypotenuse, rsine_radius=3438.):
    """SS II.47–51 corpus's stated first-order speed expression.

    This is an explicitly scoped stage, not a claim of the chapter's full
    sequence or native table sine-difference arithmetic. `manda_epicycle_ratio`
    is the dimensionless p/360 quantity and supplied K shares units with R.
    """
    from math import cos
    _valid(mean_speed,apsidal_speed,sighrocca_speed,manda_epicycle_ratio,manda_anomaly_deg,sighra_hypotenuse,rsine_radius)
    if not 0<=manda_epicycle_ratio<=1 or sighra_hypotenuse<=0 or rsine_radius<=0:raise ValueError('invalid geometry')
    manda_speed = mean_speed-manda_epicycle_ratio*cos(radians(manda_anomaly_deg))*(mean_speed-apsidal_speed)
    final = manda_speed+(sighrocca_speed-manda_speed)*(sighra_hypotenuse-rsine_radius)/sighra_hypotenuse
    return NativeRule('F.true_motion',('SS.2.47','SS.2.48','SS.2.49','SS.2.50','SS.2.51'),{
        'manda_stage_deg_per_day':manda_speed,
        'sighra_corrected_speed_deg_per_day':final,
        'direction':'RETROGRADE' if final<0 else 'DIRECT' if final>0 else 'STATIONARY',
        'analytic_cosine_proxy':True,
    },status='CORPUS_FIRST_ORDER_EXPRESSION_NOT_EXACT_TABULAR_VERSE_PROCEDURE')


def lunar_eclipse_source_chain(sun_true_motion, sun_mean_motion,
                              moon_true_motion, moon_mean_motion,
                              lunar_latitude_arcmin, relative_motion_arcmin_per_day):
    """SS IV source-arithmetic chain at *supplied* opposition.

    Does not locate opposition, correct latitude for contact, or compute the
    shadow's apparent angular width: that conversion is not authenticated in
    the bundled formula. Explicitly returns an unresolved prerequisite.
    """
    _valid(lunar_latitude_arcmin, relative_motion_arcmin_per_day)
    if relative_motion_arcmin_per_day<=0:raise ValueError('relative speed must be positive')
    disc=eclipse_diameters(sun_true_motion,sun_mean_motion,
                          moon_true_motion,moon_mean_motion)
    return NativeRule('F.lunar_eclipse_source_chain',('SS.4.1','SS.4.2','SS.4.3','SS.4.4','SS.4.5','SS.4.18','SS.4.22'),{
        'moon_diameter_arcmin':disc.values['moon_diameter_arcmin'],
        'shadow_diameter_yojana':disc.values['shadow_diameter_yojana'],
        'lunar_latitude_arcmin':float(lunar_latitude_arcmin),
        'relative_motion_arcmin_per_day':float(relative_motion_arcmin_per_day),
        'required_next_step':'AUTHENTICATED_SHADOW_DIAMETER_YOJANA_TO_APPARENT_ARCMIN',
        'contact_times':None,
        'complete':False,
    },status='SOURCE_ARITHMETIC_CHAIN_BLOCKED_BY_UNIT_TRANSFORMATION')
