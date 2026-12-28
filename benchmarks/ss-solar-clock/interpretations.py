"""Compare SS solar readings without fitting dates, constants or initial angles."""
import argparse
import json
from pathlib import Path

import numpy as np
import swisseph as swe

from native_model import ANG, MP, RATE, wrap
from ss_accuracy import epoch_rules as ep
from ss_accuracy.birth_workflow import WitnessNative
from seasonal import EPOCH, FLAGS, seasons, swiss


def epoch_check(days):
    """I.53–58. Evaluate the same absolute day by three exact reductions."""
    origins = (0, ep.KRTA_DAYS, ep.KALI_DAYS)
    checks = 0
    for jd in days:
        day = ep.KALI_DAYS + int(2 * jd) / ep.rational(2) - ep.AXES['R94_NOMINAL_JD']
        for key in ('SUN', 'SUN_APSIS'):
            phase = ep.phase_from_creation(key, day)
            for origin in origins[1:]:
                reduced = (ep.phase_from_creation(key, origin)
                           + ep.phase_from_creation(key, day - origin)) % 360
                if phase != reduced:
                    raise ArithmeticError((jd, key, origin))
                checks += 1
    return checks


def phase_bound(model, events):
    """Exclude a shared initial phase error without selecting any new phase.

    At the Swiss instants the tropical longitude advances by 180 degrees
    on both opposite-season intervals. A constant longitude origin cancels.
    Cover the full anomaly circle in 1-degree cells. A slope bound covers
    every interior angle, including cells crossing tabular breakpoints.
    """
    mean = model.mean(events, 'Sun')
    anomaly = model.ap(events, 'Sun') - mean
    base = mean + model.ayana(events)
    base_error = wrap(base[:, 2:] - base[:, :2] - 180)
    even, odd = MP['Sun']
    # II.38–39. The whole solar inverse jyā lies in its first table segment.
    # The derivative of s*(even+(odd-even)*abs(s)) is bounded by even.
    if not (0 < odd <= even and even * 3438 / 360 < model.table[1]):
        raise ValueError('Solar bound requires the declared SS epicycle range')
    slope = (np.max(np.diff(model.table) / np.diff(ANG)) *
             even / 360 * (ANG[1] / model.table[1]))
    # Two endpoints each move by at most slope times half a cell.
    centers = np.arange(360) + 0.5
    correction = model.mcor(anomaly[:, :, None] + centers, 'Sun')
    gaps = abs(base_error[:, :, None] + correction[:, 2:] - correction[:, :2])
    lower = gaps.max(axis=1).min(axis=1) - slope
    if not np.isfinite(lower).all():
        raise ArithmeticError('Nonfinite phase bound')
    return dict(years_excluding_every_start_angle=int(np.sum(lower > 0)),
                guaranteed_gap_deg_floor_0_001=float(np.floor(lower.min()*1000)/1000))


def evaluate(model, t, reference, events):
    def longitude(day):
        return (model.lum(day, 'Sun') + model.ayana(day)) % 360

    values = longitude(t)
    roots = seasons(t, values, longitude)
    if np.max(abs(wrap(longitude(roots) - np.arange(4)*90))) > 1e-7:
        raise ArithmeticError('Seasonal longitude residual')
    delta = roots - events
    slope = (model.ayana(t[-1]) - model.ayana(t[0])) / (t[-1]-t[0])
    if np.max(abs(np.diff(model.ayana(t))-slope)) > 1e-12:
        raise ArithmeticError('Nonlinear ayana over window')
    return dict(witness=model.witness, first_quarter_sign=model.sign,
                longitude_mae_deg=round(float(np.mean(abs(wrap(values-reference)))), 6),
                mean_year_excess_s=round(float((360/(RATE['Sun']+slope)
                    - np.diff(events, axis=0).mean())*86400), 3),
                seasonal_return_excess_s=round(float(np.diff(delta, axis=0).mean()*86400), 3),
                last_equinox_interval_excess_h=round(float((delta[-1, 2]-delta[-1, 0])*24), 6),
                **phase_bound(model, events))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--ephe', type=Path, required=True)
    args = parser.parse_args()
    swe.set_ephe_path(str(args.ephe.resolve()))
    start = swe.julday(1400, 1, 1, 0, swe.GREG_CAL)
    end = swe.julday(2026, 12, 28, 0, swe.GREG_CAL)
    days = np.arange(start, end+1)
    t = days - EPOCH
    reference = np.array([swiss(d) for d in t])
    events = seasons(t, reference, swiss)
    check_days = [swe.julday(y, 1, 1, 0, swe.GREG_CAL) for y in range(1400, 2027)] + [end]
    rows = [evaluate(WitnessNative(w, sign), t, reference, events)
            for w in ('RANGANATHA_RECURRENCE', 'GRETIL_NUMBER_WORDS') for sign in (-1, 1)]
    print(json.dumps(dict(first='1400-01-01', last='2026-12-28', days=len(days),
                          crossings=events.size, swiss=swe.version, flags=FLAGS,
                          exact_phase_checks=epoch_check(check_days), readings=rows),
                     ensure_ascii=False, allow_nan=False, indent=2))


if __name__ == '__main__':
    main()
