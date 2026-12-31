#!/usr/bin/env python3
"""Trace SS vs Swiss lunar phase, node, latitude, and IV contact durations."""
import argparse,datetime,json,logging,math,os
from fractions import Fraction as Q
from pathlib import Path
from scipy.optimize import brentq
import swisseph as s
from ss_accuracy import diagnostics as diag, r94_workflows as r
from ss_recovered import ss_source_eclipse_rules as iv
ROOT=Path(__file__).resolve().parents[1];W='UNVE_R94_DECLARED';FLAGS=s.FLG_SWIEPH|s.FLG_NONUT|s.FLG_SPEED

def wrap(x):return (x+180)%360-180

def get(j,body):
 v,flags=s.calc_ut(float(j),body,FLAGS)
 if not flags&s.FLG_SWIEPH:raise ValueError('Swiss ephemeris fallback rejected')
 return v

def reference_phase(j):return wrap(get(j,s.MOON)[0]-get(j,s.SUN)[0]-180)

def ref_opposition(guess):
 xs=[guess+(i-48)/96 for i in range(97)]
 for a,b in zip(xs,xs[1:]):
  fa,fb=reference_phase(a),reference_phase(b)
  if fa<=0<=fb and fb-fa<30:return brentq(reference_phase,a,b,xtol=1e-9)
 raise ValueError('Swiss opposition root not bracketed')

def state(c,j,label):
 t=Q(str(j));p=c.reduced(t);moon=c.corrected(t,'Moon');sun=c.corrected(t,'Sun')
 sy=get(j,s.SUN);my=get(j,s.MOON);mn=get(j,s.MEAN_NODE);tn=get(j,s.TRUE_NODE)
 phase=wrap(wrap(moon['longitude_deg']-sun['longitude_deg'])-wrap(my[0]-sy[0]))
 node=wrap(wrap(p['Rahu']-sun['longitude_deg'])-wrap(mn[0]-sy[0]))
 arc=wrap(wrap(moon['longitude_deg']-p['Rahu'])-wrap(my[0]-mn[0]))
 if abs(wrap(phase-node-arc))>1e-8:raise ArithmeticError('angle decomposition failure')
 beta=iv.lunar_latitude_for_core(c,moon['longitude_deg'],p['Rahu'])
 # Fixed 270 arcmin SS table, replacing only the argument with Swiss Moon-node.
 # This is a sensitivity hybrid, not an SS state or independent measurement.
 swiss_mean_arg=wrap(my[0]-mn[0]);swiss_true_arg=wrap(my[0]-tn[0])
 meanbeta=iv.lunar_latitude_for_core(c,swiss_mean_arg,0);truebeta=iv.lunar_latitude_for_core(c,swiss_true_arg,0)
 out={'label':label,'jd_ut_like':j,'ss_moon_minus_sun_deg':wrap(moon['longitude_deg']-sun['longitude_deg']),
      'swiss_moon_minus_sun_deg':wrap(my[0]-sy[0]),'phase_residual_deg':phase,
      'ss_node_minus_sun_deg':wrap(p['Rahu']-sun['longitude_deg']), 'swiss_mean_node_minus_sun_deg':wrap(mn[0]-sy[0]),
      'node_sun_residual_deg':node,'ss_moon_minus_node_deg':wrap(moon['longitude_deg']-p['Rahu']),
      'swiss_moon_minus_mean_node_deg':swiss_mean_arg,'swiss_moon_minus_true_node_deg':swiss_true_arg,
      'moon_node_residual_deg':arc,'ss_latitude_arcmin':beta,'swiss_latitude_arcmin':my[1]*60,
      'ss_rule_with_swiss_mean_argument_arcmin':meanbeta,'ss_rule_with_swiss_true_argument_arcmin':truebeta,
      'ss_solar_mean_deg':p['Sun'],'ss_lunar_mean_deg':p['Moon'],'ss_solar_mandocca_deg':p['Sun.apsis'],
      'ss_lunar_mandocca_deg':p['Moon.apsis'],'ss_node_deg':p['Rahu'],'ss_solar_manda_deg':sun['manda_deg'],
      'ss_lunar_manda_deg':moon['manda_deg'],'ss_solar_speed_deg_day':c.speed(t,'Sun'),'ss_lunar_speed_deg_day':c.speed(t,'Moon')}
 diag.event('ujjain.lunar.stages',logging.INFO,**out)
 return out

def run(log):
 s.set_ephe_path(os.environ.get('SS_SWISS_EPHE_PATH','/tmp/ss-swiss-eph'))
 cases=json.loads((ROOT/'research/ss-accuracy/SS_UJJAIN_AYANA_OBSERVATIONS.json').read_text())['cases'];core=r.Core(W,manda_witness=W);out=[]
 with diag.json_log(log,detail=True):
  with diag.trace('ujjain.lunar.audit',stage='phase_latitude_contacts'):
   for case in cases:
    year,month,day=map(int,case['date'].split('-'));j0=s.julday(year,month,day-2,0);flags,times=s.lun_eclipse_when(j0,s.FLG_SWIEPH)
    if not flags&s.ECL_TOTAL:raise ValueError('expected Swiss total lunar eclipse')
    ev=case['native']['source_events'][0];mid=float(Q(ev['syzygy']));opp=ref_opposition(times[0]);delta=(mid-opp)*1440
    pair=[]
    for label,key,i in [('U1','external_first',2),('U2','internal_first',4),('U3','internal_last',5),('U4','external_last',3)]:
     raw=(float(Q(ev['contacts'][key]))-times[i])*1440
     source_duration=(float(Q(ev['contacts'][key]))-mid)*1440
     reference_duration=(times[i]-opp)*1440
     remaining=source_duration-reference_duration
     if abs((raw-delta)-remaining)>1e-5:raise ArithmeticError('contact residual identity failed')
     pair.append({'contact':label,'source_minus_swiss_contact_minutes':raw,'source_minus_swiss_relative_to_opposition_minutes':remaining,
                  'source_contact_from_opposition_minutes':source_duration,'swiss_contact_from_opposition_minutes':reference_duration})
    datum={'date':case['date'],'swiss_reference_opposition_jd_ut':opp,'source_opposition_jd_ut_like':mid,
       'source_minus_swiss_opposition_minutes':delta,'state_at_swiss_opposition':state(core,opp,'swiss_opposition'),
       'state_at_source_opposition':state(core,mid,'source_opposition'),'source_moon_diameter_arcmin':ev['moon_diameter_arcmin'],
       'source_shadow_diameter_arcmin':ev['shadow']['diameter_arcmin'],'source_moon_limb_contact_residuals':pair}
    out.append(datum);diag.event('ujjain.lunar.contact_decomposition',logging.INFO,date=case['date'],opposition_residual_min=delta,contacts=pair)
 return {'cases':out,'site':'Ujjain; shadow contacts geocentric; source actual visibility UNKNOWN',
         'limitations':['Nominal source JD treated as UT-like; no source-derived UT/TT conversion or uncertainty certified.',
         'Swiss apparent ecliptic-of-date vs SS source plane: source/Sun-relative angles cancel only a common zero, not unequal plane or apparent-geometric effects.',
         'Swiss mean and osculating node are not identical to SS mean pata; mixed-latitude calculations are sensitivities only.',
         'Source shadow and Moon disk sizes are SS IV model quantities, not independently measured Swiss shadow sizes.',
         'Swiss eclipse times are model predictions; the Ujjain local news report is not a timed contact observation.',
         'No SS constants, production baseline, clock or ayana sign was fitted or changed.']}
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--log',required=True);p.add_argument('--output',required=True);a=p.parse_args();d=run(a.log);Path(a.output).write_text(json.dumps(d,indent=2)+'\n');print(json.dumps(d,indent=2))
