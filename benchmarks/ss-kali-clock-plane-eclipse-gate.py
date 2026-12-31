#!/usr/bin/env python3
"""Test common-clock and longitude-zero hypotheses with unchanged SS states."""
import argparse,importlib.util,json,logging,os
from fractions import Fraction as Q
from pathlib import Path
import swisseph as sw
from ss_accuracy import diagnostics as diag,r94_workflows as r
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('kali_init',ROOT/'benchmarks/ss-2018-lahiri-kali-initialization.py')
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
W='UNVE_R94_DECLARED'

def ref(j,body,sidereal):
 f=m.F if sidereal else m.F&~sw.FLG_SIDEREAL
 data,flag=sw.calc_ut(float(j),body,f)
 if not flag&sw.FLG_SWIEPH or (sidereal and not flag&sw.FLG_SIDEREAL):raise RuntimeError('Swiss backend or sidereal mode not active')
 return data

def run(log):
 sw.set_ephe_path(os.environ.get('SS_SWISS_EPHE_PATH','/tmp/ss-swiss-eph'));sw.set_sid_mode(sw.SIDM_LAHIRI)
 with diag.json_log(log,detail=True):
  with diag.trace('kali.clock_plane_gate',stage='four_total_lunar_eclipses'):
   core=r.Core(W,manda_witness=W);events=[]
   for year in (2018,2022):
    start=sw.julday(year,1,1,0);end=sw.julday(year+1,1,1,0);cursor=start-3
    while True:
     flags,t=sw.lun_eclipse_when(cursor,sw.FLG_SWIEPH);jd=t[0]
     if jd>=end:break
     cursor=jd+10
     if jd<start or not flags&sw.ECL_TOTAL:continue
     for body in (sw.SUN,sw.MOON):ref(jd,body,True)
     y,mon,day,_=sw.revjul(jd);label=f'{y:04d}-{mon:02d}-{day:02d}'
     result=m.evaluate(core,jd,label)
     def sf(j):return m.wrap(ref(j,sw.MOON,True)[0]-ref(j,sw.SUN,True)[0]-180)
     opposition=m.root(sf,jd)
     # This compares two coordinate-zero choices at precisely the same epoch,
     # using the same ecliptic-of-date and non-nutated reference flags.
     a={};b={}
     for name,body in [('sun',sw.SUN),('moon',sw.MOON),('node',sw.MEAN_NODE)]:
      a[name]=ref(opposition,body,False);b[name]=ref(opposition,body,True)
     tr_phase=m.wrap(a['moon'][0]-a['sun'][0]);si_phase=m.wrap(b['moon'][0]-b['sun'][0]);
     tr_axis=m.wrap(a['node'][0]-a['sun'][0]);si_axis=m.wrap(b['node'][0]-b['sun'][0])
     inv={'moon_sun_rotation_residual_deg':m.wrap(tr_phase-si_phase),'node_sun_rotation_residual_deg':m.wrap(tr_axis-si_axis),
      'moon_latitude_rotation_residual_arcmin':(a['moon'][1]-b['moon'][1])*60}
     if max(abs(x) for x in inv.values())>1e-8:raise ArithmeticError('sidereal rotation unexpectedly changes relative geometry')
     true_node=ref(opposition,sw.TRUE_NODE,True)[0];mean_node=b['node'][0]
     c=core.reduced(Q(str(opposition)));phase_error=result['source_minus_swiss_opposition_minutes']
     item={'date':label,'swiss_eclipse_type':'total','swiss_max_utc':m.iso(jd)+'Z','swiss_opposition_utc':m.iso(opposition)+'Z',
       'ss_opposition_ut_like':result['source_opposition_ut_like'],'ss_minus_swiss_opposition_minutes':phase_error,
       'swiss_u1_utc':m.iso(t[2])+'Z','swiss_u2_utc':m.iso(t[4])+'Z','swiss_u3_utc':m.iso(t[5])+'Z','swiss_u4_utc':m.iso(t[3])+'Z',
       'ss_source_window':result['at_source_opposition'],'ss_at_swiss_max':result['at_evidence_time'],
       'node_at_swiss_opposition':{'ss_node_deg':c['Rahu'],'swiss_mean_node_deg':mean_node,'swiss_true_node_deg':true_node,
        'ss_minus_mean_deg':m.wrap(c['Rahu']-mean_node),'ss_minus_true_deg':m.wrap(c['Rahu']-true_node)},
       'same_plane_zero_rotation_check':inv,
       'qualification':'Swiss contacts and maximum are modeled; source has UT-like clock, source window fixed diameters/local speed; not observed limb contacts.'}
     events.append(item);diag.event('kali.clock_plane_gate.event',logging.INFO,**item)
   if len(events)!=4:raise ValueError('expected four Swiss total lunar eclipse cases in 2018 and 2022')
   errors=[x['ss_minus_swiss_opposition_minutes'] for x in events];range_minutes=max(errors)-min(errors)
   first=next(x for x in events if x['date']=='2018-07-27');second=next(x for x in events if x['date']=='2022-05-16')
   pair_interval_difference=second['ss_minus_swiss_opposition_minutes']-first['ss_minus_swiss_opposition_minutes']
   clock={'pair_2018_2022_interval_difference_minutes':pair_interval_difference,
     'pair_common_additive_clock_lower_bound_minutes':abs(pair_interval_difference)/2,
     'four_event_residual_range_minutes':range_minutes,'four_event_common_additive_clock_lower_bound_minutes':range_minutes/2,
     'logic':'A single additive clock conversion changes every computed time by the same amount; it cannot change their interval. Half the residual range is a mathematical lower bound on the worst absolute residual for any common offset. No offset is applied.',
     'qualification':'Applies only to a single constant reporting offset and these computed roots; it does not rule out time-dependent clocks, epoch interpretation, or model differences.'}
   epoch_declared_offset_hours=(Q('588465.5')-r.EPOCH)*24
   source_time={'declared_epoch_jd_exact':str(r.EPOCH),'meridian_offset_from_declared_jd_hours':float(epoch_declared_offset_hours),
     'clock_qualification':'Source axis incorporates the declared 75°46′ longitude offset; physical longitude and historical UT interpretation are not independently authenticated. Do not apply a second offset without a documented conversion.'}
   ledger=json.loads((ROOT/'research/ss-accuracy/SS_LAHIRI_NODE_PHASE_LEDGER.json').read_text())
   out={'events':events,'common_clock_test':clock,'source_epoch_clock':source_time,
    'prior_epoch_clock_and_node_reference_sensitivity':ledger['phase_and_reference_sensitivities'],
    'ss_values_seeded_from_swiss':False,'baseline_changed':False,'ss_constants_changed':False,
    'status':'COMMON_CONSTANT_CLOCK_AND_COMMON_ZERO_INSUFFICIENT_DISCREPANCY_UNRESOLVED',
    'limitations':['Reference eclipse maximum and contacts are Swiss computed events, not measured contacts.',
      'Source nominal time interpreted UT-like; the lower bound applies to constant output-time offsets, not arbitrary time-dependent mappings or reinitialization.',
      'Longitude-zero rotation check holds only for Swiss reference outputs with the same ecliptic of date; it is not a proof of physical SS/Swiss plane equivalence.',
      'Swiss mean/true node reference definitions and SS node need not be physically identical; no modern correction is applied.',
      'Fixed opposition diameters, sampled source ±6-hour window and local source speed are not certified eclipse contacts or visibility.',
      'Prior TT/UT epoch switch tests a numerical time-scale interpretation, not observed ancient ΔT or a historical confidence bound.']}
   diag.event('kali.clock_plane_gate.summary',logging.INFO,event_count=len(events),**clock);return out
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--log',required=True);p.add_argument('--output',required=True);a=p.parse_args()
 d=run(a.log);Path(a.output).write_text(json.dumps(d,indent=2)+'\n');print(json.dumps(d,indent=2))
