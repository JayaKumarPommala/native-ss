#!/usr/bin/env python3
"""Two-eclipse reverse states and cross-tests using fixed SS source laws."""
import argparse,importlib.util,json,logging,os
from fractions import Fraction as Q
from pathlib import Path
import swisseph as sw
from ss_accuracy import diagnostics as diag,r94_workflows as r
from ss_recovered import ss_source_eclipse_rules as iv
ROOT=Path(__file__).resolve().parents[1]
def load(name,path):
 s=importlib.util.spec_from_file_location(name,ROOT/path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
m=load('kali_init','benchmarks/ss-2018-lahiri-kali-initialization.py')
rev=load('reverse','benchmarks/ss-2018-kali-lahiri-reverse.py')
W='UNVE_R94_DECLARED'

def sample(core,jd):
 t=Q(str(jd));p=core.reduced(t);sun=core.corrected(t,'Sun');moon=core.corrected(t,'Moon');node=p['Rahu']
 return {'sun_true_deg':sun['longitude_deg'],'moon_true_deg':moon['longitude_deg'],'node_deg':node,
  'moon_latitude_arcmin':iv.lunar_latitude_for_core(core,moon['longitude_deg'],node),
  'sun_mean_deg':p['Sun'],'moon_mean_deg':p['Moon'],'sun_mandocca_deg':p['Sun.apsis'],'moon_mandocca_deg':p['Moon.apsis'],
  'sun_manda_deg':sun['manda_deg'],'moon_manda_deg':moon['manda_deg'],
  'phase_from_opposition_deg':m.wrap(moon['longitude_deg']-sun['longitude_deg']-180),
  'moon_minus_node_deg':m.wrap(moon['longitude_deg']-node)}

def swiss(jd):
 sun,moon,node,true_node,apogee=[m.get(jd,b) for b in (sw.SUN,sw.MOON,sw.MEAN_NODE,sw.TRUE_NODE,sw.MEAN_APOG)]
 solar_trop=sw.nod_aps_ut(jd,sw.SUN,m.F & ~sw.FLG_SIDEREAL,sw.NODBIT_MEAN)[3][0]
 return {'sun_true_deg':sun[0],'moon_true_deg':moon[0],'node_deg':node[0],'true_node_deg':true_node[0],
  'moon_latitude_arcmin':moon[1]*60,'moon_mean_apogee_deg':apogee[0],
  'sun_mean_apogee_deg':(solar_trop-sw.get_ayanamsa_ut(jd))%360,
  'phase_from_opposition_deg':m.wrap(moon[0]-sun[0]-180),'moon_minus_node_deg':m.wrap(moon[0]-node[0]),
  'delta_t_seconds':sw.deltat(jd)*86400,'lahiri_ayanamsa_deg':sw.get_ayanamsa_ut(jd)}

def reverse_at(core,jd,reference):
 t=Q(str(jd));days=t-r.EPOCH;state=core.reduced(t);epoch_state=core.reduced(r.EPOCH)
 offsets={'Sun.apsis':0.,'Moon.apsis':0.};result={}
 for body,key in [('Sun','sun_true_deg'),('Moon','moon_true_deg')]:
  target=reference[key];apsis=state[body+'.apsis'];mean=rev.invert_mean(core,target,apsis,body)
  epoch=float((Q(str(mean))-days*r.RATES[body])%360);offset=m.wrap(epoch-epoch_state[body]);offsets[body]=offset
  replay=(mean+core.manda_correction(mean,apsis,body))%360
  result[body]={'target_true_deg':target,'source_apsis_held_deg':apsis,'event_mean_inferred_deg':mean,'kali_mean_inferred_deg':epoch,
   'offset_from_baseline_epoch_deg':offset,'inverse_replay_residual_deg':m.wrap(replay-target)}
 node_epoch=float((Q(str(reference['node_deg']))-days*r.RATES['Rahu'])%360)
 offsets['Rahu']=m.wrap(node_epoch-epoch_state['Rahu'])
 result['Rahu']={'target_mean_node_deg':reference['node_deg'],'kali_node_inferred_deg':node_epoch,'offset_from_baseline_epoch_deg':offsets['Rahu']}
 return result,offsets

def run(log):
 sw.set_ephe_path(os.environ.get('SS_SWISS_EPHE_PATH','/tmp/ss-swiss-eph'));sw.set_sid_mode(sw.SIDM_LAHIRI)
 baseline=r.Core(W,manda_witness=W);seeded,anchor=m.initialize('UT')
 cases={'2018':sw.julday(2018,7,27,21+3/60),'2022':sw.julday(2022,5,16,4+22/60+38/3600)}
 with diag.json_log(log,detail=True):
  with diag.trace('lahiri.two_eclipse_reverse',stage='opposition_reverse_and_cross_test'):
   rows={};inferred={};offs={}
   for label,center in cases.items():
    def fn(t):return m.wrap(m.get(t,sw.MOON)[0]-m.get(t,sw.SUN)[0]-180)
    jd=m.root(fn,center);reference=swiss(jd);native=sample(baseline,jd);seed=sample(seeded,jd)
    result,offsets=reverse_at(baseline,jd,reference);inferred[label]=result;offs[label]=offsets
    rows[label]={'swiss_opposition_utc':m.iso(jd)+'Z','jd_ut':jd,'swiss_lahiri':reference,'ss_baseline_at_same_jd':native,
      'ss_lahiri_kali_seed_at_same_jd':seed,'reverse_from_this_opposition':result}
    diag.event('lahiri.two_eclipse_reverse.reference',logging.INFO,label=label,jd_ut=jd,swiss=reference,baseline=native,seeded=seed,reverse=result)
   cross={}
   for source,target in [('2018','2022'),('2022','2018')]:
    core=m.ExperimentalCore(offs[source]);cross[source+'_to_'+target]=m.evaluate(core,cases[target],target)
    diag.event('lahiri.two_eclipse_reverse.cross',logging.INFO,anchor_event=source,held_out_event=target,result=cross[source+'_to_'+target])
   differences={k:m.wrap(inferred['2022'][k]['offset_from_baseline_epoch_deg']-inferred['2018'][k]['offset_from_baseline_epoch_deg']) for k in ('Sun','Moon','Rahu')}
   return {'cases':rows,'reverse_offset_2022_minus_2018_deg':differences,'cross_tests':cross,
      'method':'Reverse Swiss true Sun and Moon through existing SS manda with baseline apsides held fixed, and Swiss mean node using SS rate. Each event derives its own Sun/Moon/node starting offsets; cross-test uses source rates unchanged.',
      'baseline_changed':False,'ss_constants_changed':False,'status':'TWO_EVENT_CROSS_DIAGNOSTIC_NOT_A_HISTORICAL_EPOCH_SOLUTION',
      'limitations':['Swiss ephemeris is a model, not an independently measured instantaneous 3D state; oppositions are model roots, not actual eclipse maxima.',
       'Nominal source JD assumed UT-like and SS/Lahiri physical ecliptic assumed compatible. Actual historical clock and plane equivalence are unverified.',
       'Swiss mean node and source calculated pata may not have identical physical definitions; apsis source phases are held unchanged.',
       'Reverse solutions are conditioned on each event and are not independently authenticated Kali 0 states.',
       'Cross-validation uses only one other event, fixed source eclipse geometry and limited windows; it is not an accuracy certificate.',
       'No source constants or baseline were changed; no inferred offset is promoted to production.']}
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--log',required=True);p.add_argument('--output',required=True);a=p.parse_args()
 d=run(a.log);Path(a.output).write_text(json.dumps(d,indent=2)+'\n');print(json.dumps(d,indent=2))
