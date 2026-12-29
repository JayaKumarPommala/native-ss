#!/usr/bin/env python3
"""Compare recovered SS lunar geometry with Swiss at four fixed instants.

Optional dependencies: pyswisseph and Swiss planetary/lunar ephemeris files.
No constants are fitted. This is not a global eclipse or visibility search.
"""
import argparse
import json
from datetime import datetime
from fractions import Fraction

import swisseph as swe
from ss_accuracy import r94_workflows
from ss_recovered import ss_source_eclipse_rules as iv


def wrap(angle):
    return (angle + 180) % 360 - 180


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--ephe-path', required=True)
    args = parser.parse_args()
    swe.set_ephe_path(args.ephe_path)
    flags = swe.FLG_SWIEPH | swe.FLG_TRUEPOS | swe.FLG_NONUT
    core = r94_workflows.Core('UNVE_R94_DECLARED')
    rows = []
    for instant in ('2026-02-17T12:00:17', '2026-03-19T01:27:35',
                    '2026-08-12T17:53:28', '2026-09-11T03:04:08'):
        dt = datetime.fromisoformat(instant)
        jd = swe.julday(dt.year, dt.month, dt.day, dt.hour + dt.minute / 60 + dt.second / 3600)
        tt = Fraction(str(jd))
        sun = core.corrected(tt, 'Sun')['longitude_deg']
        moon = core.corrected(tt, 'Moon')['longitude_deg']
        node = core.corrected(tt, 'Rahu')['longitude_deg']
        sy, sf = swe.calc_ut(jd, swe.SUN, flags)
        my, mf = swe.calc_ut(jd, swe.MOON, flags)
        ny, nf = swe.calc_ut(jd, swe.MEAN_NODE, flags)
        if not all(f & swe.FLG_SWIEPH for f in (sf, mf, nf)):
            raise RuntimeError('Swiss ephemeris files unavailable; refusing backend fallback')
        rows.append(dict(utc=instant, ss_jya_latitude_arcmin=iv.lunar_latitude_for_core(core, moon, node),
                         ss_continuous_latitude_arcmin=iv.lunar_latitude_arcmin(moon, node),
                         swiss_latitude_arcmin=my[1] * 60,
                         ss_minus_swiss_mean_node_relative_to_sun_deg=wrap((node-sun)-(ny[0]-sy[0]))))
    print(json.dumps(dict(witness=core.latitude_witness,
                          reference='Swiss Ephemeris, true geocentric position, mean node, no nutation',
                          warning='Common longitude rotation cancels; SS and Swiss mean nodes are different models.',
                          rows=rows), indent=2))


if __name__ == '__main__':
    main()
