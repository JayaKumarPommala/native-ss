#!/usr/bin/env python3
"""Run the selectable source readings through the real lunar workflow.

NASA contact values are post-hoc predictions. No reference state, location,
source constant, or baseline is modified by either native Kali calculation.
"""
import argparse
import importlib.util
import json
import logging
from pathlib import Path
from ss_accuracy import r94_workflows as r

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('iv_audit',ROOT/'benchmarks/ss-iv-linear-motion-2026.py')
audit=importlib.util.module_from_spec(spec)
spec.loader.exec_module(audit)
LOG=logging.getLogger('ss.audit.source_workflow')


def event_row(name,selected):
    event=audit.node.EVENTS[name];t=audit.node.nasa.julian(event['at'])
    options={'kind':'lunar','latitude_witness':audit.WITNESS,'manda_witness':audit.WITNESS}
    if selected:
        options.update(lunar_motion_mode='SS_II_47_49',lunar_latitude_mode='SS_IV_FIXED_MOTION')
    result=r.eclipse_pipeline(str(t-2),str(t+2),r.AXIS,**options)
    stream=result['source_result']['source_streams']['lunar']
    if len(stream['events'])!=1:raise RuntimeError('expected one source event')
    x=stream['events'][0]
    contacts={key:audit.node.nasa.iso(x['contacts'][key]) if x['contacts'].get(key) is not None else None
              for key in audit.prior.KEYS}
    row={'event':name,'mode':'SS_II_47_49_AND_IV_FIXED_MOTION' if selected else 'DEFAULT_DERIVATIVE_RECOMPUTED',
         'source_opposition_nominal_ut':audit.node.nasa.iso(x['syzygy']),
         'nasa_ecliptic_conjunction_ut':event['conjunction']+'Z',
         'source_minus_nasa_opposition_minutes':audit.prior.contact.minute_difference(audit.node.nasa.iso(x['syzygy']),event['conjunction']),
         'source_classification_at_opposition':x['classification'],
         'latitude_arcmin':x['middle_latitude_arcmin'],
         'moon_diameter_arcmin':x['moon_diameter_arcmin'],
         'shadow_diameter_arcmin':x['shadow']['diameter_arcmin'],
         'relative_arcmin_per_day':x['relative_arcmin_per_day'],
         'source_contacts_nominal_ut':contacts,
         'nasa_predicted_contacts_ut':audit.prior.NASA_CONTACTS[name]}
    LOG.info('event=%s mode=%s opposition=%s latitude_arcmin=%.9f moon_diameter=%.9f umbra_diameter=%.9f class=%s contacts=%s',
             name,row['mode'],row['source_opposition_nominal_ut'],row['latitude_arcmin'],row['moon_diameter_arcmin'],
             row['shadow_diameter_arcmin'],row['source_classification_at_opposition'],contacts)
    return row


def run():
    return {'status':'OPEN_DISCREPANCIES','scenarios':[event_row(name,selected)
             for name in ('march','august') for selected in (False,True)],
            'qualifications':['NASA contact times are predictions, not measured observations.',
              'Source nominal time compared with UT by convention, not independently validated.',
              'No observer, NASA state, adjusted SS constant or altered baseline is used.',
              'Classification is at opposition; no-seed and sampled methods do not establish global absence.',
              'Selected source daily speeds affect contact propagation and disks, not the syzygy phase root.']}


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--debug',action='store_true');args=p.parse_args()
    logging.basicConfig(level=logging.DEBUG if args.debug else logging.WARNING)
    print(json.dumps(run(),indent=2))
