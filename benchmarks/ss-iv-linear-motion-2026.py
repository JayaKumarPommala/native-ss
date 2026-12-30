#!/usr/bin/env python3
"""SS IV.14–15 fixed-motion contact path versus recomputed positions.

NASA contacts are predicted, not observations. No reference values are
used by either source calculation; a separately labeled March reference
initialization is not an independent Kali-epoch test.
"""
import argparse
import importlib.util
import json
import logging
from pathlib import Path

from ss_accuracy import diagnostics as diag, r94_workflows as r
from ss_recovered import ss_source_eclipse_rules as iv

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('ivtrace', ROOT/'benchmarks/ss-iv-contact-trace-2026.py')
prior = importlib.util.module_from_spec(spec)
spec.loader.exec_module(prior)
node = prior.node
motion_spec = importlib.util.spec_from_file_location('classical_motion', ROOT/'benchmarks/ss-nasa-manda-motion-trace-2026.py')
motion = importlib.util.module_from_spec(motion_spec)
motion_spec.loader.exec_module(motion)
WITNESS = 'UNVE_R94_DECLARED'


def run_event(core, name, scenario):
    event = node.EVENTS[name]
    t = node.nasa.julian(event['at'])
    session = r.Session(str(t-1), str(t+1), WITNESS, manda_witness=WITNESS)
    session.core = core
    roots = session.events('FULL_MOON')['events']
    if len(roots) != 1:
        raise RuntimeError('expected one full-moon source root')
    root = roots[0]['jd']
    moon = core.corrected(root, 'Moon')['longitude_deg']
    pata = core.corrected(root, 'Rahu')['longitude_deg']
    vs, vm, vn = (core.speed(root, body) for body in ('Sun', 'Moon', 'Rahu'))
    sizes = node.nasa.disks(vs/float(r.RATES['Sun']), vm/float(r.RATES['Moon']))
    md, ud = sizes['moon_deg']*60, sizes['umbra_deg']*60
    relative = (vm-vs)*60
    latitude = iv.linear_motion_latitude(moon, pata, vm, -vn, witness=WITNESS)
    beta = latitude(0)
    seed = iv.half_durations(md, ud, beta, relative)
    mag = iv.magnitude(md, ud, beta)
    duration = iv.refine_durations(md, ud, relative, latitude)
    times = iv.contact_times(root, duration)
    inverse = iv.obscuration_times(md, ud, 0, relative, latitude)
    branches = {}
    for key in prior.KEYS:
        item = duration[key]
        jd = times.get(key)
        branches[key] = {'status': item['status'], 'iterations': item.get('iterations'),
            'offset_ghatika': item.get('offset_ghatika'),
            'nominal_ut': node.nasa.iso(jd) if jd is not None else None,
            'latitude_arcmin': item.get('latitude_arcmin')}
    for side, key in (('first', 'external_first'), ('last', 'external_last')):
        x = inverse[side]
        offset = x.get('offset_ghatika')
        if offset is not None:
            estimate = iv.obscuration_at_offset(md, ud, latitude(offset), relative, offset)
            x['forward_raw_obscuration_arcmin'] = estimate['source_obscuration_arcmin']
            x['offset_minus_direct_ghatika'] = offset-duration[key]['offset_ghatika']
    # A distinct existing II.47–49 reading supplies the daily motions used in
    # both IV.1–5 disk sizes and IV.14–15 propagation. It does not re-solve or
    # alter the source's phase root or the baseline core.
    tab_sun = motion.classical_motion(core, root, 'Sun')
    tab_moon = motion.classical_motion(core, root, 'Moon')
    ts, tm = tab_sun['traditional_arcmin_per_day']/60, tab_moon['traditional_arcmin_per_day']/60
    tab_sizes = node.nasa.disks(ts/float(r.RATES['Sun']), tm/float(r.RATES['Moon']))
    tab_lat = iv.linear_motion_latitude(moon, pata, tm, -vn, witness=WITNESS)
    tab_duration = iv.refine_durations(tab_sizes['moon_deg']*60, tab_sizes['umbra_deg']*60, (tm-ts)*60, tab_lat)
    tab_times = iv.contact_times(root, tab_duration)
    tab_branches = {key: {'status': tab_duration[key]['status'],
                          'nominal_ut': node.nasa.iso(tab_times[key]) if tab_times.get(key) is not None else None}
                    for key in prior.KEYS}
    recomputed = prior.source_iteration(core, root, WITNESS)
    out = {'scenario': scenario, 'event': name,
        'source_opposition_nominal_ut': node.nasa.iso(root),
        'nasa_predicted_conjunction_ut': event['conjunction']+'Z',
        'nasa_predicted_contacts': prior.NASA_CONTACTS[name],
        'inputs': {'moon_true_deg': moon, 'node_deg': pata, 'sun_daily_deg': vs,
            'moon_daily_deg': vm, 'node_retrograde_daily_deg': -vn,
            'latitude_arcmin': beta, 'moon_diameter_arcmin': md,
            'umbra_diameter_arcmin': ud, 'relative_arcmin_per_day': relative,
            'latitude_witness': WITNESS},
        'magnitude_at_opposition': mag, 'seed': seed, 'linear_contacts': branches,
        'zero_obscuration_inverse': inverse,
        'ii47_49_daily_motion_reading': {'sun': tab_sun, 'moon': tab_moon,
            'moon_diameter_arcmin': tab_sizes['moon_deg']*60,
            'umbra_diameter_arcmin': tab_sizes['umbra_deg']*60,
            'linear_contacts': tab_branches,
            'qualification': 'Source alternative, same phase root; not an independently established correction.'},
        'recomputed_source_contacts': recomputed['branches']}
    diag.event('eclipse.iv.fixed_motion', logging.DEBUG, audit=out)
    return out


def run(path):
    cores = (('native_kali', r.Core(WITNESS, manda_witness=WITNESS)),
             ('march_reference_initialized', prior.contact.initial_core()))
    rows = []
    with diag.json_log(path, detail=True):
        for scenario, core in cores:
            with diag.trace('audit', stage='ss_iv_fixed_motion', scenario=scenario):
                rows.extend(run_event(core, name, scenario) for name in ('march', 'august'))
    return {'status': 'SOURCE_READING_COMPARISON', 'rows': rows,
            'limitations': ['NASA is a prediction, not a measured contact.',
              'The NASA-initialized March case is not an independent Kali prediction.',
              'Source times use a nominal UT-like coordinate, not a verified time conversion.',
              'NO_SEED does not prove there is no contact.',
              'Comparison of two source interpretations is not manuscript authentication.']}


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--log', required=True, help='New JSONL trace file')
    args = p.parse_args()
    print(json.dumps(run(args.log), indent=2))
