"""Solar bhukti and seasonal intervals, 1400-01-01 through 2026-12-28 UT.

Run from the repository root with PYTHONPATH=optimized. Swiss is comparison
data only. No Swiss position or inferred parameter enters the SS prediction.
"""
import argparse
import json
from pathlib import Path

import numpy as np
from scipy.optimize import brentq
import swisseph as swe

from native_model import MP, RATE, wrap
from ss_accuracy import epoch_rules
from ss_accuracy.birth_workflow import WitnessNative

FLAGS = swe.FLG_SWIEPH | swe.FLG_TRUEPOS | swe.FLG_NONUT
EPOCH = float(epoch_rules.AXES['R94_NOMINAL_JD'])
ANGLES = (0, 90, 180, 270)


def swiss(day):
    pos, used = swe.calc_ut(day + EPOCH, swe.SUN, FLAGS)
    if used & 7 != swe.FLG_SWIEPH:
        raise RuntimeError(f'Swiss ephemeris files missing at JD {day + EPOCH}')
    return pos[0]


def seasons(days, positions, longitude):
    """Independently bracket each crossing and reject the opposite wrap."""
    columns = []
    for angle in ANGLES:
        delta = wrap(positions - angle)
        indices = np.flatnonzero((delta[:-1] < 0) & (delta[1:] >= 0))
        years = [swe.revjul(days[i] + EPOCH, swe.GREG_CAL)[0] for i in indices]
        if years != list(range(1400, 2027)):
            raise ArithmeticError(f'Missing or duplicate crossing of {angle} degrees')
        columns.append([brentq(lambda x: wrap(longitude(x) - angle), days[i], days[i+1])
                        for i in indices])
    return np.array(columns).T


def compare(model, days, reference, events):
    def longitude(day):
        return (model.lum(day, 'Sun') + model.ayana(day)) % 360

    positions = longitude(days)
    ss = seasons(days, positions, longitude)
    # I.53 and III.9–10. This window stays on a single limb of the libration.
    ayana = model.ayana(days)
    slope = (ayana[-1] - ayana[0]) / (days[-1] - days[0])
    if not np.allclose(np.diff(ayana), slope, atol=1e-12, rtol=0):
        raise ArithmeticError('The window crosses an ayana turning point')
    rate = RATE['Sun'] + slope
    returns = np.diff(events, axis=0)
    half = events[:, 2] - events[:, 0]
    delay_hours = (ss[:, 2] - ss[:, 0] - half) * 24

    # II.34,38–39. At Swiss equinox instants the two SS manda signs oppose.
    # Bound the summed magnitudes with the smallest allowed circumference.
    # This is an inequality check only. Never alter the forward calculation.
    equinoxes = events[:, [0, 2]]
    anomaly = model.ap(equinoxes, 'Sun') - model.mean(equinoxes, 'Sun')
    sine = model.sine(anomaly)
    if not (np.all(sine[:, 0] > 0) and np.all(sine[:, 1] < 0)):
        raise ArithmeticError('Unexpected equinox anomaly quadrant')
    required = rate * half - 180
    minimum = model.inv(abs(sine) * min(MP['Sun']) / 360).sum(axis=1)
    actual = abs(model.mcor(anomaly, 'Sun')).sum(axis=1)
    if np.any(minimum > actual + 1e-12):
        raise ArithmeticError('Invalid manda bound')

    # II.48–49. Check the table differences independently of native_bhukti.
    k = (model.ap(days, 'Sun') - model.mean(days, 'Sun')) % 360
    folded = np.minimum(k % 180, 180 - k % 180)
    segment = np.minimum((folded / 3.75).astype(int), 23)
    even, odd = MP['Sun']
    circle = even + (odd - even) * abs(model.sine(k))
    delta = np.diff(model.table)[segment] / 225 * circle / 360
    expected = RATE['Sun'] * (1 + np.where((k >= 90) & (k < 270), delta, -delta))
    motion = model.native_bhukti(days, 'Sun')
    mismatch = abs(motion - expected) * 3600
    return dict(
        solar_motion_mismatches_over_1e_8_arcsec_per_day=int(np.sum(mismatch > 1e-8)),
        daily_longitude_mae_deg=np.mean(abs(wrap(positions - reference))),
        mean_year_excess_s=(360 / rate - returns.mean()) * 86400,
        seasonal_return_excess_s=np.mean(np.diff(ss - events, axis=0)) * 86400,
        equinox_interval_excess_hours=dict(first=delay_hours[0], last=delay_hours[-1],
                                         minimum=delay_hours.min(), maximum=delay_hours.max()),
        years_below_manda_lower_bound=int(np.sum(required < minimum)),
        smallest_bound_gap_deg=np.min(minimum - required),
        last_march_to_september_deg=dict(required=required[-1], minimum=minimum[-1],
                                         actual=actual[-1]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--ephe', required=True, type=Path)
    args = parser.parse_args()
    swe.set_ephe_path(str(args.ephe.resolve()))
    start = swe.julday(1400, 1, 1, 0, swe.GREG_CAL)
    end = swe.julday(2026, 12, 28, 0, swe.GREG_CAL)
    days = np.arange(start, end + 1) - EPOCH
    reference = np.array([swiss(day) for day in days])
    events = seasons(days, reference, swiss)
    results = {w: compare(WitnessNative(w, -1), days, reference, events)
               for w in ('RANGANATHA_RECURRENCE', 'GRETIL_NUMBER_WORDS')}
    print(json.dumps(dict(swiss_version=swe.version, flags=FLAGS, days=len(days),
                          seasonal_crossings=events.size, ayana_sign=-1, results=results),
                     indent=2, allow_nan=False))


if __name__ == '__main__':
    main()
