"""Optional SS II.47–49 luminary motion from explicitly supplied source state."""
from fractions import Fraction as Q
from . import exact as e, planet_rules


def luminary_traditional_motion(body, mean_longitude_deg, apsis_deg, witness):
    """Return tabular motion in arcminutes per day without changing the epoch."""
    if body not in ('SUN','MOON'):
        raise ValueError('Sun or Moon required')
    data=planet_rules.correction(body,'MANDA',mean_longitude_deg,apsis_deg,witness)
    anomaly=data['argument_deg']
    i=e.sine_sample(anomaly,witness)['segment_index']
    table=e.TABLES[witness]
    mean=e.mean_motion(body)['daily_motion_degrees']*60
    apsis=e.mean_motion('MOON_APOGEE')['daily_motion_degrees']*60 if body=='MOON' else Q(0)
    delta=Q(table[i+1]-table[i],225)*(mean-apsis)*data['epicycle_deg']/360
    value=mean+(delta if 90<=anomaly<270 else -delta)
    return {'traditional_arcmin_per_day':value,'mean_arcmin_per_day':mean,
            'apsis_rate_subtracted_arcmin_per_day':apsis,'argument_deg':anomaly,
            'jya_segment_index_zero_based':i,'witness':witness}
