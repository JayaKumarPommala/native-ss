#!/usr/bin/env python3
"""Experimental Swiss Lahiri Kali anchor; SS rates and baseline unchanged."""
import argparse,datetime,importlib.util,json,logging,math,os
from fractions import Fraction as Q
from pathlib import Path
from scipy.optimize import brentq
import swisseph as sw
from ss_accuracy import diagnostics as diag,r94_workflows as r
from ss_recovered import ss_source_eclipse_rules as iv,lunar_window
ROOT=Path(__file__).resolve().parents[1];W='UNVE_R94_DECLARED'
F=sw.FLG_SWIEPH|sw.FLG_NONUT|sw.FLG_SPEED|sw.FLG_SIDEREAL

def wrap(x):return (x+180)%360-180

def iso(j):return (datetime.datetime(2000,1,1,12)+datetime.timedelta(seconds=round((float(j)-2451545)*86400))).isoformat(timespec='seconds')

def get(j,b,clock='UT'):
    data,flags=(sw.calc_ut if clock=='UT' else sw.calc)(float(j),b,F)
    if not flags&sw.FLG_SWIEPH or not flags&sw.FLG_SIDEREAL:raise RuntimeError('Swiss file or sidereal mode unavailable')
    return data

class ExperimentalCore(r.Core):
    def __init__(self,offsets):super().__init__(W,manda_witness=W);self.offsets=offsets
    def reduced(self,t):
        p=dict(super().reduced(t))
        for k,v in self.offsets.items():p[k]=(p[k]+v)%360
        return p

def initialize(clock):
    epoch=r.EPOCH;baseline=r.Core(W,manda_witness=W);state=baseline.reduced(epoch)
    sun,moon,node,apogee=[get(epoch,b,clock) for b in (sw.SUN,sw.MOON,sw.MEAN_NODE,sw.MEAN_APOG)]
    fn=sw.nod_aps_ut if clock=='UT' else sw.nod_aps
    # This installed Swiss binding returns identical solar apsis output with or
    # without SIDEREAL. Request tropical explicitly and subtract the Lahiri
    # ayanamsha for the same time scale and ecliptic of date.
    solar_apogee_tropical=fn(float(epoch),sw.SUN,F & ~sw.FLG_SIDEREAL,sw.NODBIT_MEAN)[3][0]
    ayanamsha=(sw.get_ayanamsa_ut if clock=='UT' else sw.get_ayanamsa)(float(epoch))
    solar_apogee=(solar_apogee_tropical-ayanamsha)%360
    desired={'Sun.apsis':solar_apogee,'Moon.apsis':apogee[0],'Rahu':node[0]}
    for body,target in [('Sun',sun[0]),('Moon',moon[0])]:
        ap=desired[body+'.apsis']
        desired[body]=brentq(lambda x:wrap(x+baseline.manda_correction(x%360,ap,body)-target),target-12,target+12,xtol=1e-11)%360
    offsets={k:wrap(v-state[k]) for k,v in desired.items()};core=ExperimentalCore(offsets)
    replay={body:wrap(core.corrected(epoch,body)['longitude_deg']-target) for body,target in [('Sun',sun[0]),('Moon',moon[0])]}
    if max(abs(x) for x in replay.values())>1e-7:raise ArithmeticError('epoch longitude closure failure')
    result={'clock_input':clock,'sun_true_deg':sun[0],'moon_true_deg':moon[0],'moon_latitude_arcmin':moon[1]*60,
      'mean_lunar_node_deg':node[0],'mean_lunar_apogee_deg':apogee[0],'mean_solar_apogee_deg':solar_apogee,
      'solar_apogee_tropical_deg':solar_apogee_tropical,'lahiri_ayanamsa_deg':ayanamsha,
      'solar_apogee_conversion':'Explicit tropical solar apogee minus matching Lahiri ayanamsha, modulo 360; installed binding returned identical values with and without SIDEREAL.',
      'source_mean_inferred_deg':{k:desired[k] for k in ('Sun','Moon')},'inferred_epoch_offsets_deg':offsets,
      'source_epoch_longitude_closure_deg':replay,
      'source_epoch_latitude_arcmin':iv.lunar_latitude_for_core(core,moon[0],node[0]),
      'qualification':'Swiss mean node and mean apsides are modeled; maps mean apsides to SS mandoccas and assumes common physical plane and Lahiri origin; Kali JD and time scale not authenticated.'}
    return core,result

def root(fn,center):
    lo,hi=center-2,center+2;fa,fb=fn(lo),fn(hi)
    if fa*fb>=0 or max(abs(fa),abs(fb))>50:raise ValueError('opposition root unbracketed or branch ambiguous')
    return brentq(fn,lo,hi,xtol=1e-9)

def evaluate(core,center,label):
    def source_phase(j):
        t=Q(str(j));return wrap(core.corrected(t,'Moon')['longitude_deg']-core.corrected(t,'Sun')['longitude_deg']-180)
    def swiss_phase(j):return wrap(get(j,sw.MOON)[0]-get(j,sw.SUN)[0]-180)
    t=root(source_phase,center); tref=root(swiss_phase,center);qt=Q(str(t));state=core.reduced(qt)
    vs,vm=core.speed(qt,'Sun'),core.speed(qt,'Moon')
    ds=iv.corrected_diameter(iv.SUN_D,vs,float(r.RATES['Sun']));dm=iv.lunar_angular_diameter(iv.corrected_diameter(iv.MOON_D,vm,float(r.RATES['Moon'])))
    shadow=iv.shadow_diameter(ds,vm,float(r.RATES['Moon']));sd=shadow['diameter_arcmin'];inner=(sd-dm)/2;outer=(sd+dm)/2
    def lat(h):
        at=qt+Q(str(h))/60;p=core.reduced(at);return iv.lunar_latitude_for_core(core,core.corrected(at,'Moon')['longitude_deg'],p['Rahu'])
    window=lunar_window.search(dm,sd,(vm-vs)*60,lat,half_window_ghatika=15,sample_step_ghatika=1/24)
    minimum=window['minimum']['separation_arcmin'];beta=lat(0)
    c=Q(str(center));st=core.reduced(c);sun=core.corrected(c,'Sun')['longitude_deg'];moon=core.corrected(c,'Moon')['longitude_deg']
    phase=wrap(moon-sun-180);beta_image=iv.lunar_latitude_for_core(core,moon,st['Rahu']);sep=math.hypot(phase*60,beta_image)
    result={'label':label,'source_opposition_ut_like':iso(t),'swiss_opposition_utc':iso(tref),'source_minus_swiss_opposition_minutes':(t-tref)*1440,
      'at_source_opposition':{'latitude_arcmin':beta,'moon_diameter_arcmin':dm,'shadow_diameter_arcmin':sd,'inner_threshold_arcmin':inner,'outer_threshold_arcmin':outer,
        'window_minimum_arcmin':minimum,'minimum_minus_inner_arcmin':minimum-inner,'minimum_minus_outer_arcmin':minimum-outer,
        'classification':'total_candidate' if minimum<inner else 'partial_candidate' if minimum<outer else 'no_umbral_candidate'},
      'at_evidence_time':{'source_phase_deg':phase,'source_latitude_arcmin':beta_image,'fixed_diameter_separation_arcmin':sep,'minus_inner_arcmin':sep-inner,'minus_outer_arcmin':sep-outer,
        'classification':'total' if sep<inner else 'partial' if sep<outer else 'no_umbra'},
      'qualification':'Nominal clock treated as UT; sampled source window with fixed opposition diameters and source longitude rate, dynamic node and latitude; no certified observed contacts.'}
    diag.event('kali.lahiri_anchor.holdout',logging.INFO,**result);return result

def run(log):
    sw.set_ephe_path(os.environ.get('SS_SWISS_EPHE_PATH','/tmp/ss-swiss-eph'));sw.set_sid_mode(sw.SIDM_LAHIRI)
    with diag.json_log(log,detail=True):
      with diag.trace('kali.lahiri_anchor',stage='initialize_then_holdout'):
        core_ut,anchor_ut=initialize('UT');core_tt,anchor_tt=initialize('TT');baseline=r.Core(W,manda_witness=W)
        for row in [anchor_ut,anchor_tt]:diag.event('kali.lahiri_anchor.initialization',logging.INFO,**row)
        cases=[('2018_ESA',sw.julday(2018,7,27,21+3/60)),('2022_NASA_USGS',sw.julday(2022,5,16,4+22/60+38/3600))]
        output={name:{label:evaluate(core,t,label) for label,t in cases} for name,core in [('ss_baseline',baseline),('lahiri_kali_ut_hypothesis',core_ut),('lahiri_kali_tt_hypothesis',core_tt)]}
        return {'epoch_nominal_jd_exact':str(r.EPOCH),'julian_calendar':sw.revjul(float(r.EPOCH),sw.JUL_CAL),
         'swiss_model_delta_t_seconds':sw.deltat(float(r.EPOCH))*86400,'anchor_ut_hypothesis':anchor_ut,'anchor_tt_hypothesis':anchor_tt,
         'cases':output,'baseline_changed':False,'ss_constants_changed':False,
         'limitations':['Kali nominal JD treated first as UT, then as TT; TT experiment is sensitivity only and neither historical instant is certified.',
          'Swiss ancient celestial state is reconstructed; mean lunar node and apsides are analytical points, not directly observed.',
          'The Swiss mean apsides are assumed equivalent to SS mandoccas and both models to have a common Lahiri physical ecliptic plane; unverified.',
          'Unmodified SS rates propagated; experimental epoch inputs alter the initial state but do not alter constants or the source baseline.',
          'Phase roots and fixed-opposition-diameter sampled windows are model calculations, not observed contact times or precise visibility tests.',
          'UT versus TT at an ancient epoch illustrates sensitivity, not an uncertainty interval or confidence bound.']}
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--log',required=True);p.add_argument('--output',required=True);a=p.parse_args()
    d=run(a.log);Path(a.output).write_text(json.dumps(d,indent=2)+'\n');print(json.dumps(d,indent=2))
