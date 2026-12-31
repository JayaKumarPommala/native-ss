#!/usr/bin/env python3
"""Finite source/seed ablation over two independent lunar eclipse images."""
import argparse,importlib.util,itertools,json,logging,os
from pathlib import Path
import swisseph as sw
from ss_accuracy import diagnostics as diag,r94_workflows as r
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('kali_init',ROOT/'benchmarks/ss-2018-lahiri-kali-initialization.py')
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
PARAMS=('Sun','Moon','Rahu','Sun.apsis','Moon.apsis')

def iso(j):return m.iso(j)+'Z'

def reference(year,month,expected_day):
 flag,t=sw.lun_eclipse_when(sw.julday(year,month,1,0),sw.FLG_SWIEPH)
 if not flag&sw.ECL_TOTAL or abs(t[0]-sw.julday(year,month,expected_day,12))>2:raise ValueError('Swiss total eclipse not found in expected month')
 # A separate position call checks file-backed flags; eclipse flag bits
 # describe eclipse type and do not themselves disclose the ephemeris backend.
 for body in (sw.SUN,sw.MOON):m.get(t[0],body)
 return {'flags':flag,'type':'total','greatest_utc':iso(t[0]),'U1_utc':iso(t[2]),'U2_utc':iso(t[4]),'U3_utc':iso(t[5]),'U4_utc':iso(t[3]),
  'qualification':'Swiss eclipse search gives model reference times; these are not independently measured contacts.'}

def run(log):
 sw.set_ephe_path(os.environ.get('SS_SWISS_EPHE_PATH','/tmp/ss-swiss-eph'));sw.set_sid_mode(sw.SIDM_LAHIRI)
 with diag.json_log(log,detail=True):
  with diag.trace('lahiri.eclipse_acceptance',stage='all_predeclared_seed_combinations'):
   seeded,anchor=m.initialize('UT');offset=anchor['inferred_epoch_offsets_deg'];cases=[('2018_ESA',sw.julday(2018,7,27,21+3/60)),('2022_NASA_USGS',sw.julday(2022,5,16,4+22/60+38/3600))]
   refs={'2018_ESA':reference(2018,7,27),'2022_NASA_USGS':reference(2022,5,16)};rows=[]
   for bits in itertools.product((0,1),repeat=5):
    offsets={k:offset[k]*b for k,b in zip(PARAMS,bits)};core=m.ExperimentalCore(offsets);events={}
    for name,jd in cases:
     event=m.evaluate(core,jd,name);events[name]=event
    row={'seeded_parameters':[k for k,b in zip(PARAMS,bits) if b],
         'offsets_deg':offsets,'events':events,
         'both_image_instants_total_in_source_geometry':all(z['at_evidence_time']['classification']=='total' for z in events.values()),
         'both_windows_total_candidate':all(z['at_source_opposition']['classification']=='total_candidate' for z in events.values())}
    diag.event('lahiri.eclipse_acceptance.scenario',logging.INFO,seeded_parameters=row['seeded_parameters'],
      both_image_instants_total_in_source_geometry=row['both_image_instants_total_in_source_geometry'],
      both_windows_total_candidate=row['both_windows_total_candidate']);rows.append(row)
   return {'anchor':anchor,'swiss_model_reference':refs,'scenarios':rows,'parameter_order':PARAMS,
    'decision':'UNRESOLVED_NO_SOURCE_AUTHENTICATED_CORRECTION','baseline_changed':False,'ss_constants_changed':False,
    'limitations':['All 32 original-versus-seeded input subsets are diagnostics, not source-backed interventions or independent predictions; results cannot be chosen against these two target images and declared validation.',
      'The observed image time is an eclipse-state observation, not a U1–U4 limb-contact measurement; Swiss eclipse contacts are computed model results.',
      'Source clock UT, apsis correspondence and a common physical ecliptic plane remain unverified.',
      'Per scenario, the source window uses a bounded sampled ±6-hour latitude trace, fixed opposition disk diameters and local relative longitude rate; a no-candidate result does not prove global nonexistence.',
      'The calculation uses the unchanged existing source constants and interpolated jyā witness; it does not prove all rules or manuscripts are implemented.',
      'There is no parameter fitting or automatic promotion; post-hoc selection would require new predeclared held-out eclipses and a historical source basis.']}
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--log',required=True);p.add_argument('--output',required=True);a=p.parse_args()
 result=run(a.log);Path(a.output).write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({'scenarios':len(result['scenarios']),'passing_image_combinations':[s['seeded_parameters'] for s in result['scenarios'] if s['both_image_instants_total_in_source_geometry']],'swiss':result['swiss_model_reference']},indent=2))
