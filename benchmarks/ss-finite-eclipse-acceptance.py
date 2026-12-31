#!/usr/bin/env python3
"""Finite acceptance: source worked example, observed events, hybrid holdout."""
import argparse,datetime,importlib.util,json,logging,math,os
from collections import Counter
from fractions import Fraction as Q
from pathlib import Path
import swisseph as sw
from ss_accuracy import burgess_1860,diagnostics as diag,observation_frame_v2,r94_workflows as r, observational_intersections as obs, eclipse_intersections as intersect
from ss_recovered import ss_eclipse_pipeline_r93 as pipeline
ROOT=Path(__file__).resolve().parents[1];W='UNVE_R94_DECLARED'

def load(path):
    sp=importlib.util.spec_from_file_location('old_eclipse_pilot',ROOT/path);m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);return m
plane=load('benchmarks/ss-observation-four-holdout.py')

def iso(j):return (datetime.datetime(2000,1,1,12)+datetime.timedelta(days=float(j)-2451545)).isoformat(timespec='seconds')+'Z'
def jd(day,hour=12):
    y,m,d=map(int,day.split('-'));return sw.julday(y,m,d,hour)
def sw_event(center):
    flag,t=sw.lun_eclipse_when(center-2,sw.FLG_SWIEPH)
    if abs(t[0]-center)>2:raise ValueError('Swiss event outside target window')
    cls='TOTAL' if flag&sw.ECL_TOTAL else 'PARTIAL' if flag&sw.ECL_PARTIAL else 'PENUMBRAL'
    return {'classification':cls,'maximum_jd_ut':t[0],'maximum_ut':iso(t[0]),'flag':flag}
def src_event(center):
    session=r.Session(Q(str(center))-2,Q(str(center))+2,W,manda_witness=W)
    phases=session.events('FULL_MOON')['events']
    if len(phases)!=1:raise ValueError('one source full moon required')
    root=phases[0]['jd'];w=r.lunar_window_audit(str(root),r.AXIS,latitude_witness=W,manda_witness=W,half_window_ghatika=15,sample_step_ghatika=5/24)['window']
    minimum=w['minimum']['separation_arcmin']; outer=w['outer_threshold_arcmin'];inner=w['inner_threshold_arcmin']
    cls='TOTAL' if inner is not None and minimum<inner else 'PARTIAL' if minimum<outer else 'NO_UMBRAL_OVERLAP'
    return {'classification':cls,'opposition_ut_like':iso(root),'minimum_arcmin':minimum,
      'outer_margin_arcmin':minimum-outer,'inner_margin_arcmin':minimum-inner if inner is not None else None,
      'qualification':'±6h 5min sampled, one refined local minimum; not a certified absence or blind eclipse search.'}

def run(log):
    sw.set_ephe_path(os.environ.get('SS_SWISS_EPHE_PATH','/tmp/ss-swiss-eph'))
    # Set windows and produce forecasts before comparing observation labels.
    dates=('2019-01-21','2022-11-08','2025-03-14','2026-08-28')
    holdout_dates=dates[1:]
    anchor=jd('2019-01-21',4+41/60+38.09/3600)
    flags=sw.FLG_SWIEPH|sw.FLG_EQUATORIAL|sw.FLG_J2000|sw.FLG_NONUT
    sun,ret=sw.calc_ut(anchor,sw.SUN,flags)
    if not ret&sw.FLG_SWIEPH:raise ValueError('Swiss backend fallback rejected')
    projection=plane.reference_plane({'ra_deg':sun[0],'dec_deg':sun[1]}, {'ra_deg':8.16674*15,'dec_deg':20.43615})
    frame='J2000 equatorial Sun-aligned trial plane; not SS authenticated'
    meta={'frame_convention':frame,'time_convention':'Nominal SS JD treated as UT-like, not authenticated','uncertainty_description':'Image-derived Moon center has no complete state covariance; Swiss Sun is modeled; no propagated error.'}
    # Sun defines the trial plane, so the guard is tautological; the allowance
    # is a numerical tolerance, not a measured or confidence uncertainty.
    ref={'jd_nominal_ut':str(anchor),'coordinate_frame':frame,'sun_latitude_arcmin':projection['sun_latitude_arcmin'],
         'sun_latitude_uncertainty_arcmin':1e-6,'source':'Swiss model Sun; derived trial plane','input_kind':'EPHEMERIS_REFERENCE'}
    windows=[{'id':day,'start':str(jd(day)-2),'end':str(jd(day)+2)} for day in holdout_dates]
    with diag.json_log(log,detail=True):
      with diag.trace('acceptance.finite',stage='replay_sources_before_evaluation'):
        strict=burgess_1860.replay();conditional=burgess_1860.replay(boundary='PRINTED_DAY')
        counts=dict(Counter(x['status'] for x in conditional['stages']))
        baseline={day:src_event(jd(day)) for day in dates}
        model={day:sw_event(jd(day)) for day in dates}
        trial=[]
        for branch in ('ASCENDING','DESCENDING'):
          a={'jd_nominal_ut':str(anchor),'moon_minus_sun_deg':projection['moon_minus_sun_deg'],
             'moon_latitude_arcmin':projection['moon_latitude_arcmin'],'latitude_direction':branch,
             'source':'Zuluaga et al. image-derived 2019 Moon + Swiss modeled Sun; hybrid, not fully measured','input_kind':'EPHEMERIS_REFERENCE'}
          result=observation_frame_v2.predict_lunar_holdouts(r.AXIS,anchor=a,metadata=meta,windows=windows,reference_frame=ref)
          if result['status']!='COMPUTED':raise ValueError('hybrid initialization or holdouts unavailable: '+result['status'])
          init=result['result']['initialization']
          anchored=obs._AnchoredCore(intersect.WITNESSES['RANGANATHA_RECURRENCE'],init['moon_mean_phase_offset_deg'],init['lunar_node_phase_offset_deg'],manda_witness=W)
          session=r.Session(Q(str(jd('2025-03-14')))-2,Q(str(jd('2025-03-14')))+2,W,manda_witness=W)
          session.core=anchored
          pipeline_result=pipeline.source_eclipse_pipeline(session,None,kind='lunar')
          source_events=pipeline_result['source_streams']['lunar']['events']
          if len(source_events)>1:raise ValueError('unexpected multiple source eclipse events')
          trial.append({'branch':branch,'result':result,'2025_pipeline_events':source_events})
        # Evidence classifications applied only after calculating both branches.
        evidence={'2019-01-21':{'type':'TOTAL','url':'https://arxiv.org/abs/1905.04487','kind':'timed flash during totality, not independently timed contact'},
          '2022-11-08':{'type':'TOTAL','url':'https://alpo-astronomy.org/content/Eclipse/Reports/2022-11-08/Crater_Timings_Teske.pdf','kind':'observer report of total eclipse and crater times; uncertainty unspecified'},
          '2025-03-14':{'type':'TOTAL','url':'https://alpo-astronomy.org/content/Eclipse/Reports/2026-08-28/ALPO_Lunar_Eclipse_Report_Robert_H_Hays_Jr_2025-03-14.pdf','kind':'observer reports U1–U4; timing uncertainty unspecified'},
          '2026-08-28':{'type':'PARTIAL','url':'https://alpo-astronomy.org/Gallery/Home/List/255?pg=1&section=Eclipse','kind':'post-event images; catalog classification; image uncertainty and edge reductions not supplied'}}
        for branch in trial:
          for event in branch['result']['result']['events']:
            key=event['id']; cls=event['classification_bounded_minimum']
            converted={'TOTAL_UMBRAL_OVERLAP':'TOTAL','PARTIAL_OR_CONTAINED_OVERLAP':'PARTIAL','NO_UMBRAL_OVERLAP':'NO_UMBRAL_OVERLAP'}.get(cls,'UNRESOLVED')
            if cls=='PARTIAL_OR_CONTAINED_OVERLAP' and event['umbra_diameter_arcmin']<event['moon_diameter_arcmin']:converted='UNRESOLVED'
            event['conditional_category']=converted;event['reported_observation_type']=evidence[key]['type'];event['matches_reported_type']=converted==evidence[key]['type']
        observed_contacts=json.loads((ROOT/'research/ss-accuracy/SS_INDEPENDENT_ECLIPSE_READINGS.json').read_text())['visual_contacts_2025']['contacts']
        for b in trial:
          events=b['2025_pipeline_events']; rows=[]
          for item,key in zip(observed_contacts,('external_first','internal_first','internal_last','external_last')):
            raw=events[0]['contacts'].get(key) if events else None
            hh,mi,sec=map(float,item['reported_observed_ut'].split(':'))
            observed=jd('2025-03-14',hh+mi/60+sec/3600)
            rows.append({'contact':item['contact'],'observed_ut':item['reported_observed_ut'],
               'prediction_ut_like':iso(Q(raw)) if raw is not None else None,
               'prediction_minus_observed_minutes':(float(Q(raw))-observed)*1440 if raw is not None else None,
               'qualification':'Conditional nominal UT-like; visual contact uncertainty unspecified.'})
          b['2025_contact_comparison']=rows
        outcome={'gate_status':'NOT_ACCEPTED',
           'historical_replay':{'strict_status':strict['status'],'conditional_status':conditional['status'],'counts':counts,
             'calendar':strict['calendar'],'conditional_disagreements':[x for x in conditional['stages'] if x['status']=='DISAGREES']},
           'kali_origin':baseline,'swiss_reference':model,'observation_context':evidence,
           'hybrid_anchor':{'jd_ut':anchor,'source':'https://doi.org/10.1093/mnras/stz3531','observed_moon_j2000_ra_hours':8.16674,'observed_moon_j2000_declination_deg':20.43615,
             'sun_provenance':'Swiss model, not an independent solar observation','projection':projection,
             'branch':'unmeasured: both branches retained','classification':'HYBRID_MEASURED_MOON_PLUS_SWISS_SUN_NOT_COMPLETE_MEASURED_STATE',
             'qualification':'Trial plane is constructed through reference Sun and J2000 x-axis; its zero-solar-latitude guard passes by construction, not frame validation. No Sun–Moon/node uncertainty covariance or independent branch measurement available.'},
           'hybrid_branch_results':trial,'constants_changed':False,'baseline_changed':False,
           'qualification':'Finite, post-hoc selected eclipse windows and approximate shadow model; not blind prediction, parameter identification or independent SS epoch verification.',
           'missing_acceptance_evidence':'Worked-example calendar conflict unresolved; no complete contemporaneous independently measured solar/lunar state, signed-latitude branch and uncertainties.'}
        diag.event('acceptance.finite.summary',logging.INFO,strict_status=strict['status'],counts=counts,
             baseline={k:v['classification'] for k,v in baseline.items()},
             branch_categories={b['branch']:[e['conditional_category'] for e in b['result']['result']['events']] for b in trial})
        return outcome
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--log',required=True);p.add_argument('--output',required=True);a=p.parse_args()
    d=run(a.log);Path(a.output).write_text(json.dumps(d,indent=2,default=str)+'\n');print(json.dumps(d,indent=2,default=str))
