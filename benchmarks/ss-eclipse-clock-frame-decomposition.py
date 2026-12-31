#!/usr/bin/env python3
"""Separate reference TT/UT and ordered declination sensitivities; no fitted model."""
import argparse,datetime,json,logging,math,os
from fractions import Fraction as Q
from pathlib import Path
import swisseph as s
from ss_accuracy import ayana_frame,diagnostics as diag,r94_workflows as r
from ss_recovered import ss_eclipse_pipeline_r93 as pipeline,ss_source_eclipse_rules as iv
from ss_recovered.ss_geometry_disks import disks
ROOT=Path(__file__).resolve().parents[1];W='UNVE_R94_DECLARED';FLAGS=s.FLG_SWIEPH|s.FLG_NONUT|s.FLG_SPEED

def get(j,body,flags=FLAGS):
 v,f=s.calc_ut(float(j),body,flags)
 if not f&s.FLG_SWIEPH:raise ValueError('Swiss fallback rejected')
 return v

def decl(lon,lat,eps):
 out=pipeline.day_context_from_angles(lon,lat,0,0,obliquity_deg=eps)
 if 'declination_deg' not in out:raise ValueError('declination reconstruction failed')
 return out['declination_deg']

def utc(j):return (datetime.datetime(2000,1,1,12)+datetime.timedelta(days=float(j)-2451545)).isoformat(timespec='seconds')+'Z'

def tt_numeric_as_ut(jdtt):
 # Numeric TT -> UT, solving UT + DeltaT(UT) = TT, for this scenario only.
 j=jdtt
 for _ in range(8):j=jdtt-s.deltat(j)
 if abs(j+s.deltat(j)-jdtt)>1e-8:raise ArithmeticError('TT/UT inversion failed')
 return j

def observed_shadow_2021(core):
 # The published range is an observer-derived range, not a confidence bound.
 flags,t=s.lun_eclipse_when(s.julday(2021,5,24,0),s.FLG_SWIEPH)
 if not flags&s.ECL_TOTAL:raise ValueError('2021 Swiss reference event unavailable')
 out=[]
 for name,index in (('swiss_u1',2),('swiss_greatest',0),('swiss_u4',3)):
  jd=t[index];tt=Q(str(jd));moon=get(jd,s.MOON);distance_km=moon[2]*s.AUNIT_TO_KM
  disk=disks(core.speed(tt,'Sun')/float(r.RATES['Sun']),core.speed(tt,'Moon')/float(r.RATES['Moon']))
  angle=disk['umbra_deg'];source_km=2*distance_km*math.tan(math.radians(angle/2))
  observed=lambda diameter:120*math.degrees(math.atan(diameter/(2*distance_km)))
  out.append({'sample':name,'jd_ut':jd,'source_shadow_diameter_arcmin':angle*60,
    'swiss_moon_distance_km':distance_km,'source_shadow_equivalent_km_using_swiss_distance':source_km,
    'observer_method2_reported_range_arcmin_at_swiss_distance':[observed(8030),observed(9651)],
    'observer_method2_central_arcmin_at_swiss_distance':observed(8800),
    'observer_method1_arcmin_at_swiss_distance':observed(10034)})
 return {'source':'https://britastro.org/journal_contents_ite/using-a-lunar-eclipse-to-measure-the-diameter-of-the-earths-shadow',
   'observers':'Lonsdale, Hudson, Lu and McNamara; Canberra, Australia','eclipse_date':'2021-05-26',
   'method1_derived_diameter_km':10034,'method2_derived_diameter_km':8800,
   'method2_reported_range_km':[8030,9651],
   'range_qualification':'Observer-reported estimate range from subjective tangent geometry; no confidence level or complete timing/calibration uncertainty is stated.',
   'samples':out,
   'qualification':'Physical-to-angular conversion uses Swiss geocentric Moon distance as a reference and treats the quoted diameter as representative at each sample; actual photographic timestamps and distance uncertainty are not supplied. This is not a fully independent same-instant measurement or a calibrated uncertainty interval.'}

def frame_point(core,j,label):
 t=Q(str(j));p=core.reduced(t);moon=core.corrected(t,'Moon');src_lon=(moon['longitude_deg']+core.ayana(t))%360
 src_beta=iv.lunar_latitude_for_core(core,moon['longitude_deg'],p['Rahu'])/60
 swiss=get(j,s.MOON);eq=get(j,s.MOON,FLAGS|s.FLG_EQUATORIAL);eps=s.calc_ut(j,s.ECL_NUT,s.FLG_NONUT)[0][1]
 # Ordered substitution is a sensitivity decomposition, not causation.
 d0=decl(src_lon,src_beta,24.0);d1=decl(swiss[0],src_beta,24.0);d2=decl(swiss[0],swiss[1],24.0);d3=decl(swiss[0],swiss[1],eps)
 steps={'source_decl_deg':d0,'after_reference_longitude_deg':d1,'after_reference_latitude_deg':d2,
        'after_reference_obliquity_deg':d3,'reference_equatorial_decl_deg':eq[1],
        'longitude_step_arcmin':(d1-d0)*60,'latitude_step_arcmin':(d2-d1)*60,
        'obliquity_step_arcmin':(d3-d2)*60,'closure_arcmin':(d3-eq[1])*60}
 if abs(steps['closure_arcmin'])>0.001:raise ArithmeticError('Swiss frame transform did not close')
 rtt,flag=s.calc(float(j)+s.deltat(float(j)),s.MOON,FLAGS)
 if not flag&s.FLG_SWIEPH:raise ValueError('Swiss TT fallback rejected')
 ut_tt_arcsec=max(abs(((rtt[0]-swiss[0]+180)%360)-180)*3600,abs(rtt[1]-swiss[1])*3600)
 if ut_tt_arcsec>1e-5:raise ArithmeticError('Swiss equivalent UT/TT reference calls differ')
 out={'label':label,'jd_ut':j,'delta_t_seconds':s.deltat(j)*86400,
      'swiss_requested_flags':FLAGS,'swiss_returned_ecliptic_flags':s.calc_ut(float(j),s.MOON,FLAGS)[1],
      'swiss_returned_equatorial_flags':s.calc_ut(float(j),s.MOON,FLAGS|s.FLG_EQUATORIAL)[1],
      'source_trial_ayana_subtract_deg':core.ayana(t),'source_longitude_deg':src_lon,'source_latitude_deg':src_beta,
      'swiss_ecliptic_longitude_deg':swiss[0],'swiss_ecliptic_latitude_deg':swiss[1],
      'swiss_obliquity_deg':eps,'source_obliquity_deg':24.0,'reference_ut_tt_max_difference_arcsec':ut_tt_arcsec,
      'ordered_declination_steps':steps,
      'qualification':'Swiss own coordinates close in a declared frame; SS-to-Swiss longitude substitution assumes their physical planes and zero points match. Ordered contributions depend on substitution order.'}
 diag.event('clock_frame.point',logging.INFO,**out);return out

def run(log):
 s.set_ephe_path(os.environ.get('SS_SWISS_EPHE_PATH','/tmp/ss-swiss-eph'));core=ayana_frame.CommentarySubtractCore(W,manda_witness=W)
 ep=json.loads((ROOT/'research/ss-accuracy/SS_OBSERVED_SEVILLE_NODE_TRACE.json').read_text()); cases=json.loads((ROOT/'research/ss-accuracy/SS_UJJAIN_LUNAR_STAGE_TRACE.json').read_text())['cases'];obs=json.loads((ROOT/'research/ss-accuracy/MEASURED_CRATER_2022_TESKE.json').read_text());uj=json.loads((ROOT/'research/ss-accuracy/SS_UJJAIN_AYANA_OBSERVATIONS.json').read_text())
 with diag.json_log(log,detail=True):
  with diag.trace('clock_frame.audit',stage='measured_event_and_common_transform'):
   ref=[('2019 measured flash',ep['observation']['flash_jd_ut'])]+[(c['date']+' swiss opposition',c['swiss_reference_opposition_jd_ut']) for c in cases]
   frames=[frame_point(core,j,label) for label,j in ref]
   flash=ep['observation']['flash_jd_ut'];sess=r.Session(Q(str(flash))-2,Q(str(flash))+2,W,manda_witness=W)
   stream=pipeline.source_eclipse_pipeline(sess,None,kind='lunar')['source_streams']['lunar'];ev=stream['events'][0];u2=float(ev['contacts']['internal_first']);u2_as_ut=tt_numeric_as_ut(u2)
   c22=next(x for x in uj['cases'] if x['date']=='2022-11-08')['native']['source_events'][0]['contacts'];u22=float(Q(c22['internal_first']));u23=float(Q(c22['internal_last']))
   def parse(v):
    h,m,sec=map(int,v.split(':'));return s.julday(2022,11,8,h+m/60+sec/3600)
   entries=[parse(x['time_ut']) for x in obs['measured_entries']]
   counts={'raw_source_ut_like':sum(u22<x<u23 for x in entries),
      'source_numeric_tt_to_ut':sum(tt_numeric_as_ut(u22)<x<tt_numeric_as_ut(u23) for x in entries)}
   clock={'swiss_model_kali_epoch_tt_minus_ut_hours':s.deltat(float(r.EPOCH))*24,
      'swiss_model_2019_tt_minus_ut_seconds':s.deltat(flash)*86400,
      'ss_2019_u2_nominal_jd':u2,'source_u2_if_numeric_ut':utc(u2),'source_u2_if_numeric_tt_converted_to_ut':utc(u2_as_ut),
      'u2_minus_measured_flash_if_numeric_ut_minutes':(u2-flash)*1440,
      'u2_minus_measured_flash_if_numeric_tt_minutes':(u2_as_ut-flash)*1440,
      'crater_entries_within_source_totality_by_clock_hypothesis':counts,
      'qualification':'UT-like vs TT-numeric are two explicit hypotheses for the entire source axis, not a source-derived decision. Same numerical Kali origin corresponds to different physical instants. Modern delta-T is not its ancient uncertainty.'}
   diag.event('clock_frame.clock',logging.INFO,**clock)
   shadow=observed_shadow_2021(core);diag.event('clock_frame.observed_shadow',logging.INFO,**shadow)
   return {'frame_decompositions':frames,'clock_hypotheses':clock,'observed_shadow_2021':shadow,
    'observations':{'seville_2019':{'source':'https://arxiv.org/abs/1905.04487','flash_ut':'2019-01-21T04:41:38.09','reported_uncertainty_seconds':0.01,'qualification':'uncertainty of flash time only; authors report it shortly after totality began, not an observed U2 measurement'},
      'ipswich_2019':{'source':'https://www.oasi.org.uk/archive/observations/20190121_LE/20190121_LE.php','evidence':'independent eclipse images and observing narrative, including image labelled 05:01 UT','timing_uncertainty':'not provided; minute-format label is not an uncertainty estimate','qualification':'Handbook U1–U4 on the page are predicted, not direct measurements.'},
      'louisville_2022':{'source':obs['source'],'observed_crater_entries':len(entries),'clock_uncertainty':obs['uncertainty'],'qualification':'crater crossings, not whole-Moon contacts; no source error bounds'}},
    'limitations':['No source-derived physical SS ecliptic-to-Swiss frame equivalence has been established. Frame replacement steps are order-dependent sensitivities, not unique physical causes.',
      'Both epoch time-scale interpretations change the physical instant assigned to the same ancient numerical JD; neither is established by a modern eclipse fit.',
      'Swiss own UT/TT equivalence verifies functional time conversion, not the historical SS clock or ancient delta-T accuracy.',
      'Recorded eclipse images, crater timings and flash are not independent measured node coordinates or measured U1-U4 times with quantified uncertainties. The 2021 observer-derived shadow range lacks a stated confidence level and its angular comparison uses Swiss distance.',
      'No constants, epochs, source phases, native baseline, or eclipse predictions were fitted or changed.']}
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--log',required=True);p.add_argument('--output',required=True);a=p.parse_args();d=run(a.log);Path(a.output).write_text(json.dumps(d,indent=2)+'\n');print(json.dumps(d,indent=2))
