#!/usr/bin/env python3
"""Trace source phase and umbral geometry against NASA's published predictions.

Reference initialization is a diagnostic, not an independent Kali prediction.
Uses the source's existing models; does not alter SS constants or the baseline.
"""
import argparse
import importlib.util
import json
import logging
from pathlib import Path

from ss_accuracy import diagnostics as diag, r94_workflows as r

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('previous_contact', ROOT/'benchmarks/ss-nasa-contact-trace-2026.py')
contact = importlib.util.module_from_spec(spec)
spec.loader.exec_module(contact)
node = contact.node

# Published at NASA's greatest eclipse; axis and radii are angular arcminutes.
NASA = {
    'march': {'umbra_radius_arcmin': .6983*60, 'moon_radius_arcmin': 15+37/60,
              'axis_arcmin': .3596*60, 'classification': 'TOTAL',
              'pdf': 'https://eclipse.gsfc.nasa.gov/LEplot/LEplot2001/LE2026Mar03T.pdf'},
    'august': {'umbra_radius_arcmin': .6840*60, 'moon_radius_arcmin': 15+18.2/60,
               'axis_arcmin': .4647*60, 'classification': 'PARTIAL',
               'pdf': 'https://eclipse.gsfc.nasa.gov/LEplot/LEplot2001/LE2026Aug28P.pdf'},
}


def row(core, scenario, name):
    event = node.EVENTS[name]
    t = node.nasa.julian(event['at'])
    result = node.evaluate(core, event['at'])
    source = result['source_at_nasa_greatest']
    phase = contact.phase_state(core, event)
    umbra = source['source_umbra_diameter_arcmin']/2
    moon = source['source_moon_diameter_arcmin']/2
    sep = source['source_center_separation_arcmin']
    reference = NASA[name]
    out = {'scenario': scenario, 'event': name,
           'nasa_greatest_ut': event['at']+'Z',
           'nasa_opposition_ut': event['conjunction']+'Z',
           'source_opposition_nominal_ut': result['source_opposition_nominal_ut'],
           'source_minus_nasa_opposition_minutes': contact.minute_difference(
               result['source_opposition_nominal_ut'], event['conjunction']),
           'phase_at_nasa_greatest': phase,
           'source_at_nasa_greatest': source,
           'source_geometry_arcmin': {'umbra_radius': umbra, 'moon_radius': moon,
              'inner_threshold': umbra-moon, 'outer_threshold': umbra+moon,
              'center_separation': sep, 'inner_clearance': sep-(umbra-moon),
              'outer_clearance': sep-(umbra+moon)},
           'nasa_geometry_arcmin': {**reference,
              'inner_threshold': reference['umbra_radius_arcmin']-reference['moon_radius_arcmin'],
              'outer_threshold': reference['umbra_radius_arcmin']+reference['moon_radius_arcmin'],
              'inner_clearance': reference['axis_arcmin']-(reference['umbra_radius_arcmin']-reference['moon_radius_arcmin'])},
           'source_contacts': result['contacts']}
    # Keep the event name reserved by the JSONL formatter separate from the
    # eclipse identifier, and retain the full trace as one structured field.
    diag.event('eclipse.phase_shadow.audit', logging.DEBUG, audit=out)
    return out


def run(path):
    cores = (('native_kali', r.Core('UNVE_R94_DECLARED', manda_witness='UNVE_R94_DECLARED')),
             ('march_reference_initialized', contact.initial_core()))
    rows = []
    with diag.json_log(path, detail=True):
        for name, core in cores:
            with diag.trace('audit', scenario=name, stage='phase_shadow'):
                rows.extend(row(core, name, event) for event in ('march', 'august'))
    return {'status': 'DISCREPANCIES_UNRESOLVED', 'rows': rows,
            'qualifications': [
              'NASA values are published predictions; source times are nominal UT-like labels.',
              'March initialization uses NASA predicted geometry and is not an independent Kali validation.',
              'NASA greatest eclipse and ecliptic conjunction are different instants.',
              'Source angular geometry is planar; NASA axis/radii and source plane are not identical constructions.',
              'The sampled 8-hour search may miss tangencies; absence of sampled roots is not global exclusion.',
              'Constants and baseline unchanged; no observer location or Swiss ephemeris used.']}


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--log', required=True, help='New structured JSONL path')
    args = parser.parse_args()
    print(json.dumps(run(args.log), indent=2))
