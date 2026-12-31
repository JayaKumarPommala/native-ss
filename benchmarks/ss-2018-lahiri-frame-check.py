#!/usr/bin/env python3
"""Compare 2018 source diagnostics with Swiss Lahiri and tropical references."""
import argparse, importlib.util, json, os
from pathlib import Path
import swisseph as swe
from fractions import Fraction
from ss_accuracy import r94_workflows as r

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('phase2018', ROOT / 'benchmarks/ss-2018-phase-latitude-diagnostic.py')
d = importlib.util.module_from_spec(spec)
spec.loader.exec_module(d)


def swpos(jd, obj, flags):
    values, returned = swe.calc_ut(jd, obj, flags)
    if not returned & swe.FLG_SWIEPH:
        raise RuntimeError('Swiss analytical fallback rejected')
    if flags & swe.FLG_SIDEREAL and not returned & swe.FLG_SIDEREAL:
        raise RuntimeError('Swiss sidereal flag missing')
    return values


def run(log_prefix):
    swe.set_ephe_path(os.environ.get('SS_SWISS_EPHE_PATH', '/tmp/ss-swiss-eph'))
    swe.set_sid_mode(swe.SIDM_LAHIRI)
    tropical_flag = swe.FLG_SWIEPH | swe.FLG_NONUT
    sidereal_flag = tropical_flag | swe.FLG_SIDEREAL
    comparisons = []
    for hour in (20 + 22/60, 21 + 3/60):
        jd = swe.julday(2018, 7, 27, hour)
        core = r.Session(Fraction(str(jd)) - 2, Fraction(str(jd)) + 2, d.W, manda_witness=d.W).core
        t = Fraction(str(jd)); st = core.reduced(t)
        ss = {'sun': core.corrected(t, 'Sun')['longitude_deg'], 'moon': core.corrected(t, 'Moon')['longitude_deg'], 'mean_node': st['Rahu']}
        tropical, lahiri = {}, {}
        for label, obj in [('sun', swe.SUN), ('moon', swe.MOON), ('mean_node', swe.MEAN_NODE)]:
            tropical[label] = swpos(jd, obj, tropical_flag)
            lahiri[label] = swpos(jd, obj, sidereal_flag)
        frames = {}
        for name, data in [('tropical', tropical), ('lahiri', lahiri)]:
            frames[name] = {'swiss_longitude_deg': {k: v[0] for k,v in data.items()},
                'ss_minus_swiss_longitude_deg_assumed_frame': {k: d.wrap(ss[k]-v[0]) for k,v in data.items()},
                'moon_sun_phase_deg': d.wrap(data['moon'][0]-data['sun'][0]-180),
                'moon_minus_node_deg': d.wrap(data['moon'][0]-data['mean_node'][0]),
                'moon_latitude_deg': data['moon'][1]}
        comparisons.append({'time_utc': d.iso(jd), 'lahiri_ayanamsa_deg': swe.get_ayanamsa_ut(jd),
                            'source_longitude_deg':ss, 'frames':frames})
    d.F=tropical_flag
    tropical=d.run(log_prefix+'-tropical.jsonl')
    d.F=sidereal_flag
    lahiri=d.run(log_prefix+'-lahiri.jsonl')
    return {'swiss_sidereal_mode':'SE_SIDM_LAHIRI', 'flags':'SWIEPH | NONUT | SIDEREAL',
      'ephemeris_path':os.environ.get('SS_SWISS_EPHE_PATH', '/tmp/ss-swiss-eph'),
      'frames': comparisons, 'tropical':tropical, 'lahiri':lahiri,
      'limitations':['Lahiri provides a specified Swiss sidereal longitude zero; equivalence to the historical SS ecliptic and longitude origin is not established.',
      'Source nominal JD interpreted as UT-like for comparison; this assumption is not authenticated.',
      'Mixed-model substitutions are diagnostic only and are not an SS correction or observation.',
      'No source constants or production baseline modified.']}

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--log-prefix',required=True);p.add_argument('--output',required=True);a=p.parse_args()
    result=run(a.log_prefix);Path(a.output).write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
