#!/usr/bin/env python3
"""Compare existing SS IV.12–15 iteration and sampled time-varying contacts.

Both are source calculations; NASA contact times are model predictions.
There is no observer, external ephemeris, fitted constant or baseline change.
"""
import argparse
import importlib.util
import json
import logging
from fractions import Fraction
from pathlib import Path
from ss_accuracy import diagnostics as diag, r94_workflows as r
from ss_recovered import ss_source_eclipse_rules as iv

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('contact_trace',ROOT/'benchmarks/ss-nasa-contact-trace-2026.py')
contact=importlib.util.module_from_spec(spec);spec.loader.exec_module(contact)
node=contact.node
NASA_CONTACTS={
    'march':{'external_first':'2026-03-03T09:50:00Z','internal_first':'2026-03-03T11:04:26Z',
             'internal_last':'2026-03-03T12:02:45Z','external_last':'2026-03-03T13:17:10Z'},
    'august':{'external_first':'2026-08-28T02:33:48Z','internal_first':None,
              'internal_last':None,'external_last':'2026-08-28T05:51:55Z'}}
KEYS=('external_first','internal_first','internal_last','external_last')


def source_iteration(core,root,latitude_witness):
    sun_rate=core.speed(root,'Sun');moon_rate=core.speed(root,'Moon')
    sizes=node.nasa.disks(sun_rate/float(r.RATES['Sun']),moon_rate/float(r.RATES['Moon']))
    def latitude(ghati):
        t=root+Fraction(str(ghati))/60
        moon=core.corrected(t,'Moon')['longitude_deg'];pata=core.corrected(t,'Rahu')['longitude_deg']
        return iv.lunar_latitude_arcmin(moon,pata,witness=latitude_witness)
    duration=iv.refine_durations(sizes['moon_deg']*60,sizes['umbra_deg']*60,
                                  (moon_rate-sun_rate)*60,latitude)
    times=iv.contact_times(root,duration)
    branches={}
    for key in KEYS:
        x=duration[key];jd=times.get(key)
        branches[key]={'status':x['status'],'nominal_ut':node.nasa.iso(jd) if jd is not None else None,
                       'iterations':x.get('iterations'),'residual_ghatika':x.get('residual_ghatika')}
    diag.event('eclipse.iv_iteration',logging.DEBUG,latitude_witness=latitude_witness or 'CONTINUOUS_BASELINE',
               status=duration['status'],syzygy_nominal_ut=node.nasa.iso(root),
               latitude_at_syzygy_arcmin=latitude(0),sun_rate_deg_day=sun_rate,moon_rate_deg_day=moon_rate,
               moon_diameter_arcmin=sizes['moon_deg']*60,umbra_diameter_arcmin=sizes['umbra_deg']*60,
               branches=branches)
    return {'status':duration['status'],'contacts_status':times['status'],
            'inner_kind':duration['internal_kind'],'branches':branches,
            'qualification':'SS IV.12–15 fixed syzygy disks/rate and propagated source latitude; NO_SEED does not prove global exclusion.'}


def compare_event(core,name):
    event=node.EVENTS[name];t=node.nasa.julian(event['at'])
    session=r.Session(str(t-1),str(t+1),'UNVE_R94_DECLARED',manda_witness='UNVE_R94_DECLARED');session.core=core
    roots=session.events('FULL_MOON')['events']
    if len(roots)!=1:raise RuntimeError('expected one source full-moon root')
    root=roots[0]['jd'];jya=source_iteration(core,root,'UNVE_R94_DECLARED');continuous=source_iteration(core,root,None)
    dynamic=node.nasa.lunar_contacts(core,root)
    contact_list=dynamic['outer_umbral'];inner=dynamic['inner_totality']
    dynamic_by_key={'external_first':contact_list[0] if len(contact_list)==2 else None,
                    'external_last':contact_list[1] if len(contact_list)==2 else None,
                    'internal_first':inner[0] if len(inner)==2 else None,
                    'internal_last':inner[1] if len(inner)==2 else None}
    return {'event':name,'source_opposition_nominal_ut':node.nasa.iso(root),
            'jya_iv':jya,'continuous_latitude_iv':continuous,
            'dynamic_sampled_contacts':dynamic_by_key,'nasa_predicted_contacts':NASA_CONTACTS[name],
            'limitations':['NASA is a computed reference, not measured contacts.',
             'Fixed-point no-seed cannot establish no global contact; dynamic search can miss off-grid tangencies.',
             'Jya and continuous latitude compare different numerical treatments of the same source values.']}


def run(path):
    cores=(('native_kali',r.Core('UNVE_R94_DECLARED',manda_witness='UNVE_R94_DECLARED')),
           ('march_reference_initialized',contact.initial_core()))
    out=[]
    with diag.json_log(path,detail=True):
        for name,core in cores:
            with diag.trace('audit',scenario=name,stage='chapter_iv_contact_iteration') as info:
                rows=[compare_event(core,event) for event in ('march','august')]
                info.update(stage='complete',events=len(rows))
                out.append({'scenario':name,'events':rows})
    return {'status':'CONTACT_METHOD_COMPARISON','reference_type':'NASA_PREDICTED_NOT_MEASURED',
            'scenarios':out,
            'qualification':'No SS constants, baseline or observer location changed. March-reference-initialized scenario is not an independent Kali epoch validation.'}

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--log',required=True,help='New structured JSONL log path')
    args=parser.parse_args();print(json.dumps(run(args.log),indent=2))
