#!/usr/bin/env python3
"""Independent agency evidence: lunar geometry and ISRO solar necessary bound."""
import argparse,datetime,importlib.util,json,logging,os
from fractions import Fraction as Q
from pathlib import Path
import swisseph as s
from ss_accuracy import ayana_frame,diagnostics as diag,eclipse_intersections as inter,r94_workflows as r
from ss_recovered import lunar_window
ROOT=Path(__file__).resolve().parents[1];W='UNVE_R94_DECLARED'
spec=importlib.util.spec_from_file_location('source_phase_trace',ROOT/'benchmarks/ss-phase-node-clock-trace.py');phase=importlib.util.module_from_spec(spec);spec.loader.exec_module(phase)

def iso(j):return (datetime.datetime(2000,1,1,12)+datetime.timedelta(seconds=round((float(j)-2451545)*86400))).isoformat(timespec='seconds')
def jd(timestamp):
    t=datetime.datetime.fromisoformat(timestamp);return s.julday(t.year,t.month,t.day,t.hour+t.minute/60+t.second/3600)
def wrap(x):return (x+180)%360-180

def run(log):
    s.set_ephe_path(os.environ.get('SS_SWISS_EPHE_PATH','/tmp/ss-swiss-eph'))
    earlier=json.loads((ROOT/'research/ss-accuracy/SS_AGENCY_ECLIPSE_OBSERVATIONS.json').read_text())
    core=ayana_frame.CommentarySubtractCore(W,manda_witness=W);rows=[]
    with diag.json_log(log,detail=True):
      with diag.trace('eclipse.agency_validation',stage='observed_lunar_and_solar_bound'):
       for case in earlier['cases']:
        t=jd(case['observed_image_utc']);p=phase.check(core,t,case['id'],case['evidence'])
        session=r.Session(Q(str(t))-2,Q(str(t))+2,W,manda_witness=W);root=session.events('FULL_MOON')['events'][0]['jd']
        modes=[]
        for mode in ('DERIVATIVE','SS_II_47_49'):
          w=r.lunar_window_audit(str(root),r.AXIS,latitude_witness=W,manda_witness=W,motion_mode=mode,half_window_ghatika=15,sample_step_ghatika=1/24)
          window=w['window'];modes.append({'mode':mode,'minimum_arcmin':window['minimum']['separation_arcmin'],
            'inner_threshold_arcmin':window['inner_threshold_arcmin'],
            'minimum_minus_inner_threshold_arcmin':window['minimum']['separation_arcmin']-window['inner_threshold_arcmin'],
            'source_totality_offsets_ghatika':window['inner_totality_offsets_ghatika']})
        derivative=r.lunar_window_audit(str(root),r.AXIS,latitude_witness=W,manda_witness=W,half_window_ghatika=15,sample_step_ghatika=1/24)
        lat=r.latitude_callback({'model':'R94_CORRECTED_LUMINARIES','axis':r.AXIS,'mid':str(root),'latitude_witness':W,'manda_witness':W})
        dynamic=lunar_window.search(derivative['moon_diameter_arcmin'],derivative['shadow_diameter_arcmin'],derivative['relative_motion_arcmin_per_day'],lat,half_window_ghatika=15,sample_step_ghatika=1/24)
        row={'id':case['id'],'observed_image_utc':case['observed_image_utc'],'observed_evidence':case['evidence'],
           'agency_source':case['source'],'source_total_at_image_under_ut_like_assumption':case['source_total_at_image_under_clock_assumption'],
           'swiss_total_at_image':case['swiss_total_at_image'],'phase_node_trace':p,'source_motion_modes':modes,
           'corrected_lunar_latitude_scan':{'minimum_arcmin':dynamic['minimum']['separation_arcmin'],
             'inner_threshold_arcmin':dynamic['inner_threshold_arcmin'],
             'margin_arcmin':dynamic['minimum']['separation_arcmin']-dynamic['inner_threshold_arcmin'],
             'inner_totality_offsets_ghatika':dynamic['inner_totality_offsets_ghatika']},
           'qualification':'Observed image is not a measured U1–U4; source clock/plane unverified; sampled fixed-geometry window does not prove a global exclusion.'}
        rows.append(row);diag.event('eclipse.agency_validation.lunar',logging.INFO,**row)
       # Image series reported from 07:45 IST (~02:15 UTC), not a precise
       # acquisition timestamp and not a solar-eclipse maximum/contact.
       image=s.julday(2009,7,22,2.25);sess=r.Session(Q(str(image))-2,Q(str(image))+2,W,manda_witness=W)
       evs=sess.events('NEW_MOON')['events']
       if len(evs)!=1:raise ValueError('one source solar conjunction expected')
       solar=inter._instant(sess.core,evs[0],'SOLAR','RANGANATHA_RECURRENCE')
       flag,st=s.sol_eclipse_when_glob(image-2,s.FLG_SWIEPH)
       if not flag&s.ECL_TOTAL:raise ValueError('Swiss 2009 total solar reference missing')
       t=Q(str(image));state=sess.core.reduced(t);sun=sess.core.corrected(t,'Sun')['longitude_deg'];moon=sess.core.corrected(t,'Moon')['longitude_deg']
       rs,rsf=s.calc_ut(image,s.SUN,s.FLG_SWIEPH|s.FLG_NONUT);rm,rmf=s.calc_ut(image,s.MOON,s.FLG_SWIEPH|s.FLG_NONUT)
       if not rsf&s.FLG_SWIEPH or not rmf&s.FLG_SWIEPH:raise ValueError('Swiss ephemeris fallback')
       isro={'observed_source':'https://medium.com/teamindus/how-chandrayaan-1-viewed-a-solar-eclipse-from-the-moon-79b36c90dbf4',
        'timestamp_source':'https://m.rediff.com/news/slide-show/slide-show-1-chandrayaan-captures-eclipse/20090729.htm',
        'time_approx_utc':'2009-07-22T02:15:00','time_basis':'Report says images from 07:45 IST; no individual frame timestamp/uncertainty',
        'source_true_conjunction_ut_like':iso(evs[0]['jd']),'source_conjunction_minus_reported_start_minutes':float(evs[0]['jd']-t)*1440,
        'source_conjunction_latitude_arcmin':solar['lunar_latitude_arcmin'],'source_necessary_envelope_status':solar['envelope_status'],
        'source_envelope_margin_arcmin':solar['possible_earth_envelope_clearance_arcmin'],
        'source_phase_at_reported_start_deg':wrap(moon-sun),'swiss_phase_at_reported_start_deg':wrap(rm[0]-rs[0]),
        'source_minus_swiss_phase_at_reported_start_deg':wrap((moon-sun)-(rm[0]-rs[0])),
        'swiss_global_greatest_ut':iso(st[0]),'swiss_global_type':'TOTAL',
        'qualification':'Sunlit Earth shadow images are solar not lunar; the SS bound is necessary at conjunction only, not a global intersection, site eclipse, exact image-time test or validated event type. Observation timestamp, spacecraft geometry and source UT mapping lack required uncertainty.'}
       diag.event('eclipse.agency_validation.solar_bound',logging.INFO,**isro)
       return {'lunar_cases':rows,'isro_2009_solar':isro,'constants_changed':False,'baseline_changed':False,
        'disposition':'OBSERVED_LUNAR_MISMATCH_UNRESOLVED_SOLAR_BOUND_INCONCLUSIVE',
        'limits':['No independent U1–U4 measured in the agency image records; recorded states do not provide contact errors.',
         '2018 source and Swiss coordinate planes and source nominal time remain conditional; reference mean node is analytical, not measured.',
         'Solar spacecraft images require actual per-frame timing, observer trajectory and camera calibration; the necessary conjunction bound cannot certify the eclipse.',
         'Two lunar images and one solar observation are selected cases, not an all-engine accuracy benchmark.',
         'No verified implementation defect was identified and no fitting, constant change or baseline mutation was performed.']}
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--log',required=True);p.add_argument('--output',required=True);a=p.parse_args()
    d=run(a.log);Path(a.output).write_text(json.dumps(d,indent=2,default=str)+'\n');print(json.dumps(d,indent=2,default=str))
