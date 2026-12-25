"""Chapter II.47–51: explicit tabular sine-difference true-motion operator.

Works on the INTERMEDIATE quantities named in the Sanskrit and Burgess
translation; it does not pretend to reconstruct those quantities from a
single final planet longitude. Unit of all speeds: arcminutes per civil day.
"""
from dataclasses import dataclass
from math import isfinite

@dataclass(frozen=True)
class MotionVerseResult:
    manda_motion_arcmin_day: float
    sighra_correction_arcmin_day: float
    true_motion_arcmin_day: float
    direction: str
    interpretation: str
    verse_ids: tuple[str,...] = ('SS.2.47','SS.2.48','SS.2.49','SS.2.50','SS.2.51')


def verse_true_daily_motion(*, mean_motion_arcmin_day: float,
                            mandocca_motion_arcmin_day: float,
                            gata_sine: float, gamya_sine: float,
                            manda_epicycle_degrees: float,
                            manda_anomaly_degrees: float,
                            sighrocca_motion_arcmin_day: float | None = None,
                            final_sighra_hypotenuse: float | None = None,
                            sine_radius: float = 3438.0,
                            effective_second_radius: float | None = None) -> MotionVerseResult:
    """SS II.47–51 using the supplied source *gata/gamya* sine entries.

    II.48: sine-difference times motion relative to mandocca / 225.
    II.49: multiply by variable manda-epicycle circumference / 360.
    Cancer-to-Sagittarius half adds; Capricorn-to-Gemini subtracts.
    II.50–51: correction using (hypotenuse - chosen radius) / hypotenuse.
    The optional effective_second_radius permits the separately documented
    commentary reading 'cosine of second equation' without changing the
    mandocca and first manda radius or hiding the original trijya branch.

    Ambiguity: II.50–51 has different commentary readings of 'radius';
    this variant uses trijya, not cosine of second equation.
    """
    nums=[mean_motion_arcmin_day,mandocca_motion_arcmin_day,gata_sine,gamya_sine,
          manda_epicycle_degrees,manda_anomaly_degrees,sine_radius]
    if sighrocca_motion_arcmin_day is not None:nums.append(sighrocca_motion_arcmin_day)
    if final_sighra_hypotenuse is not None:nums.append(final_sighra_hypotenuse)
    if effective_second_radius is not None:nums.append(effective_second_radius)
    if not all(isfinite(float(x)) for x in nums): raise ValueError('nonfinite input')
    if sine_radius<=0 or not 0<=manda_epicycle_degrees<=360:raise ValueError('invalid sine radius or epicycle')
    if (sighrocca_motion_arcmin_day is None)!=(final_sighra_hypotenuse is None):
        raise ValueError('sighra motion and final hypotenuse must both be supplied')
    if final_sighra_hypotenuse is not None and final_sighra_hypotenuse<=0:raise ValueError('invalid hypotenuse')
    if effective_second_radius is not None and not 0<effective_second_radius<=sine_radius:
        raise ValueError('invalid commentary radius')
    if not 0<=gata_sine<=sine_radius or not 0<=gamya_sine<=sine_radius:raise ValueError('sine table inputs out of range')
    # The difference must be signed as prescribed by the tabular step;
    # the absolute value is used for the equation's magnitude.
    relative=mean_motion_arcmin_day-mandocca_motion_arcmin_day
    delta=abs(gamya_sine-gata_sine)
    correction=delta*relative/225.0*manda_epicycle_degrees/360.0
    anomaly=manda_anomaly_degrees%360.0
    add=90.0<=anomaly<270.0
    manda=mean_motion_arcmin_day+(correction if add else -correction)
    sighra_correction=0.0
    final=manda
    if final_sighra_hypotenuse is not None:
        second_radius=sine_radius if effective_second_radius is None else effective_second_radius
        sighra_correction=((sighrocca_motion_arcmin_day-manda)*
                           abs(final_sighra_hypotenuse-second_radius)/final_sighra_hypotenuse)
        final=manda+(sighra_correction if final_sighra_hypotenuse>second_radius else -sighra_correction)
    return MotionVerseResult(manda,sighra_correction,final,
                            'RETROGRADE' if final<0 else 'STATIONARY' if final==0 else 'DIRECT',
                            'BURGESS_TRIJYA_RADIUS_BRANCH' if effective_second_radius is None else 'COMMENTARY_COSINE_SECOND_EQUATION_RADIUS_BRANCH')
