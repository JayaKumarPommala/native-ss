#!/usr/bin/env python3
"""Reproducible Swiss-reference initialization, not an observation record.

Uses Swiss only to supply reference states and to compare outcomes. The
source model keeps its original constants. No astronomical library is used
by the source workflow itself.
"""
import argparse
import json
from datetime import datetime
from fractions import Fraction

import swisseph as swe
from ss_accuracy import observational_intersections as obs, r94_workflows as rw
from ss_recovered import ss_source_eclipse_rules as iv
from ss_recovered.ss_geometry_disks import disks


def sampled_bound(core, t):
    maximum_nati = float((rw.RATES['Moon']-rw.RATES['Sun'])*60/15)
    clearances = []
    for minute in range(-180, 181):
        at = t + Fraction(minute, 1440)
        m = core.corrected(at, 'Moon')['longitude_deg']
        n = core.corrected(at, 'Rahu')['longitude_deg']
        beta = iv.lunar_latitude_for_core(core, m, n)
        sv, mv = core.speed(at, 'Sun'), core.speed(at, 'Moon')
        d = disks(sv/float(rw.RATES['Sun']), mv/float(rw.RATES['Moon']))
        clearances.append(abs(beta)-(d['sun_deg']+d['moon_deg'])*30-maximum_nati)
    return min(clearances)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--ephe-path', required=True)
    args = parser.parse_args()
    swe.set_ephe_path(args.ephe_path)
    flags = swe.FLG_SWIEPH | swe.FLG_TRUEPOS | swe.FLG_NONUT | swe.FLG_SPEED
    outputs = []
    for name, instant, start, end in (
        ('JANUARY_LONG_HOLDOUT', '2026-01-05T00:00:00', '2461045.5', '2461406.5'),
        ('MARCH_LUNAR_REFERENCE', '2026-03-03T11:33:37', '2461116', '2461121'),
        ('AUGUST_LUNAR_REFERENCE', '2026-08-28T04:13:00', '2461292', '2461297'),
    ):
        dt = datetime.fromisoformat(instant)
        jd = swe.julday(dt.year, dt.month, dt.day, dt.hour + dt.minute / 60 + dt.second / 3600)
        moon, mf = swe.calc_ut(jd, swe.MOON, flags)
        sun, sf = swe.calc_ut(jd, swe.SUN, flags)
        if not all(f & swe.FLG_SWIEPH for f in (mf, sf)):
            raise RuntimeError('Swiss ephemeris files unavailable; refusing backend fallback')
        anchor = dict(jd_nominal_ut=str(jd), moon_minus_sun_deg=obs._wrap(moon[0]-sun[0]),
                      moon_latitude_arcmin=moon[1]*60,
                      latitude_direction='ASCENDING' if moon[4] > 0 else 'DESCENDING',
                      source='Swiss Ephemeris computed state, not an observational record',
                      input_kind='EPHEMERIS_REFERENCE')
        result = obs.observed_eclipse_intersections(start, end, rw.AXIS, anchor=anchor)
        init = result['initialization']
        if result['status'] != 'COMPUTED':
            outputs.append(dict(name=name, result=result)); continue
        core = obs._AnchoredCore('UNVE_R94_DECLARED', init['moon_mean_phase_offset_deg'],
                                 init['lunar_node_phase_offset_deg'])
        rows = []
        for event in result['events']:
            t = event['jd_nominal_ut']
            if abs(event['lunar_latitude_arcmin']) >= 110:
                continue
            row = dict(kind=event['kind'], jd_nominal_ut=float(t),
                       latitude_arcmin=event['lunar_latitude_arcmin'],
                       status=event.get('envelope_status', event.get('intersection_status')),
                       conjunction_clearance_arcmin=event.get('possible_earth_envelope_clearance_arcmin',
                                                              event.get('umbral_outer_clearance_arcmin')))
            if event['kind'] == 'SOLAR':
                row['min_sampled_3h_latitude_bound_clearance_arcmin'] = sampled_bound(core,t)
            rows.append(row)
        same_eclipse = None
        if name != 'JANUARY_LONG_HOLDOUT':
            overlap = obs.observed_eclipse_intersections(str(jd-2), str(jd+2), rw.AXIS,
                                                          anchor=anchor, kind='LUNAR')
            lunar = overlap['events'][0]
            same_eclipse = dict(jd_nominal_ut=float(lunar['jd_nominal_ut']),
                                latitude_arcmin=lunar['lunar_latitude_arcmin'],
                                status=lunar['intersection_status'],
                                warning='Same eclipse provided the reference state; not independent validation.')
        outputs.append(dict(name=name, anchor=anchor,
                            derived_moon_mean_phase_offset_deg=init['moon_mean_phase_offset_deg'],
                            derived_node_phase_offset_deg=init['lunar_node_phase_offset_deg'],
                            same_lunar_eclipse=same_eclipse, rows=rows))
    for name, middle, first, hemisphere, branch, lo, hi in (
        ('MARCH_SOURCE_DISK_CONTACT_INVERSE', '2026-03-03T11:33:37', '2026-03-03T09:50:00',
         'SOUTH', 'DESCENDING', '2461116', '2461121'),
        ('AUGUST_SOURCE_DISK_CONTACT_INVERSE', '2026-08-28T04:12:49', '2026-08-28T02:33:48',
         'NORTH', 'ASCENDING', '2461292', '2461297'),
    ):
        d = datetime.fromisoformat(middle)
        f = datetime.fromisoformat(first)
        mid = swe.julday(d.year,d.month,d.day,d.hour+d.minute/60+d.second/3600)
        contact = swe.julday(f.year,f.month,f.day,f.hour+f.minute/60+f.second/3600)
        moon, mf = swe.calc_ut(mid, swe.MOON, flags)
        sun, sf = swe.calc_ut(mid, swe.SUN, flags)
        if not all(x & swe.FLG_SWIEPH for x in (mf,sf)):
            raise RuntimeError('Swiss ephemeris files unavailable; refusing backend fallback')
        original = rw.Core('UNVE_R94_DECLARED')
        st = Fraction(str(mid))
        vs, vm = original.speed(st,'Sun'), original.speed(st,'Moon')
        dsk = disks(vs/float(rw.RATES['Sun']), vm/float(rw.RATES['Moon']))
        derived = obs.lunar_eclipse_anchor(str(contact),str(mid),obs._wrap(moon[0]-sun[0]),
                                            dsk['moon_deg']*60,dsk['umbra_deg']*60,(vm-vs)*60,
                                            latitude_hemisphere=hemisphere,latitude_direction=branch,
                                            source='NASA predicted contact/middle; Swiss computed elongation and branch; SS disk and rate',
                                            input_kind='EPHEMERIS_REFERENCE')
        if derived['status'] != 'DERIVED':
            outputs.append(dict(name=name,status=derived['status'])); continue
        result = obs.observed_eclipse_intersections(lo,hi,rw.AXIS,kind='SOLAR',anchor=derived['anchor'])
        init = result['initialization']
        core = obs._AnchoredCore('UNVE_R94_DECLARED',init['moon_mean_phase_offset_deg'],init['lunar_node_phase_offset_deg'])
        event = result['events'][0]
        outputs.append(dict(name=name, derived_latitude_arcmin=derived['anchor']['moon_latitude_arcmin'],
                            moon_phase_offset_deg=init['moon_mean_phase_offset_deg'],
                            node_phase_offset_deg=init['lunar_node_phase_offset_deg'],
                            candidate_jd_nominal_ut=float(event['jd_nominal_ut']),
                            candidate_latitude_arcmin=event['lunar_latitude_arcmin'],
                            conjunction_status=event['envelope_status'],
                            conjunction_clearance_arcmin=event['possible_earth_envelope_clearance_arcmin'],
                            min_sampled_3h_latitude_bound_clearance_arcmin=sampled_bound(core,event['jd_nominal_ut']),
                            warning='NASA times are computed predictions, not measured contacts.'))
    print(json.dumps(outputs, indent=2))


if __name__ == '__main__':
    main()
