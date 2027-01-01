#!/usr/bin/env python3
"""Compare archived SS and S&T predictions to distinct visual observations.

No model inputs, SS constants or baseline are changed. Archived SS nominal JDs
are compared to reported UT only under the documented nominal-clock hypothesis.
Crater predictions are Sky & Telescope, never SS lunar-limb predictions.
"""
import json
import statistics
import sys
from datetime import date, time
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PREDICTED_ENTRIES = {
    'Grimaldi':'09:10', 'Billy':'09:14', 'Kepler':'09:20', 'Aristarchus':'09:21',
    'Campanus':'09:24', 'Copernicus':'09:29', 'Pytheas':'09:31', 'Birt':'09:32',
    'Tycho':'09:33', 'Harpalus':'09:37', 'Timocharis':'09:37', 'Pico':'09:45',
    'Manilius':'09:46', 'Plato':'09:47', 'Dionysius':'09:48', 'Menelaeus':'09:50',
    'Plinius':'09:54', 'Eudoxus':'09:55', 'Censorinus':'09:56', 'Aristoteles':'09:57',
    'Goclenius':'10:00', 'Taruntius':'10:03', 'Proclus':'10:05', 'Langrenus':'10:07'}
PREDICTED_EXITS = {'Harpalus':'11:47', 'Aristarchus':'11:49', 'Grimaldi':'11:50',
                   'Kepler':'11:55', 'Plato':'11:55', 'Billy':'11:57', 'Pico':'11:57'}


def seconds(text):
    t = time.fromisoformat(text)
    return t.hour * 3600 + t.minute * 60 + t.second + Fraction(t.microsecond, 1000000)


def jd_on(d, clock):
    return Fraction(d.toordinal() * 2 + 3442849, 2) + Fraction(seconds(clock), 86400)


def crater_rows(items, predictions):
    if {x['feature'] for x in items} != set(predictions):
        raise ValueError('observed and printed predicted crater sets differ')
    return [{'feature': x['feature'], 'observed_ut':x['time_ut'],
             'st_predicted_ut':predictions[x['feature']],
             'prediction_minus_observation_seconds':float(seconds(predictions[x['feature']]) - seconds(x['time_ut']))}
            for x in items]


def summarize(path):
    with open(path / 'SS_INDEPENDENT_ECLIPSE_READINGS.json', encoding='utf8') as f:
        data = json.load(f)['visual_contacts_2025']
    with open(path / 'MEASURED_CRATER_2022_TESKE.json', encoding='utf8') as f:
        craters = json.load(f)
    observed = {x['contact']: x for x in data['contacts']}
    d = date.fromisoformat(data['date'])
    model = data['source_events']['contacts']
    contact = []
    for name, key in (('U1','external_first'),('U2','internal_first'),
                      ('U3','internal_last'),('U4','external_last')):
        obs = observed[name]
        source = None if model[key] is None else Fraction(model[key])
        residual = None if source is None else float((source - jd_on(d, obs['reported_observed_ut'])) * 1440)
        contact.append({'contact':name, 'observed_ut':obs['reported_observed_ut'],
                        'source_nominal_jd': None if source is None else str(source),
                        'source_minus_observed_minutes':residual,
                        'stored_swiss_minus_observed_seconds':obs['swiss_minus_reported_seconds']})
    e1, e4 = contact[0]['source_minus_observed_minutes'], contact[3]['source_minus_observed_minutes']
    entries = crater_rows(craters['measured_entries'], PREDICTED_ENTRIES)
    exits = crater_rows(craters['measured_exits'], PREDICTED_EXITS)
    def stats(rows):
        v = [r['prediction_minus_observation_seconds'] for r in rows]
        return {'n':len(v), 'mean_seconds':statistics.fmean(v), 'median_seconds':statistics.median(v),
                'min_seconds':min(v), 'max_seconds':max(v)}
    return {'event_2025':{'contacts':contact,
        'source_minus_observed_umbral_duration_minutes':e4-e1,
        'source_minus_observed_contact_midpoint_minutes':(e1+e4)/2,
        'half_duration_difference_minutes':(e4-e1)/2,
        'qualification':'Observed UT uncertainty unspecified. Source nominal JD treated as UT-like. '
        'U2/U3 are NO_SEED, not zero residual or global exclusion. Midpoint is not opposition.'},
        'event_2022_craters':{'entries':entries,'exits':exits,'entry_summary':stats(entries),'exit_summary':stats(exits),
        'qualification':'These predictions are Sky & Telescope, not SS. Predicted times print to minutes; '
        'observer timing and visual shadow-edge uncertainty are unstated. Craters are not lunar-limb contacts.'}}


if __name__ == '__main__':
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / 'research' / 'ss-accuracy'
    print(json.dumps(summarize(path), indent=2, allow_nan=False))
