#!/usr/bin/env python3
"""Forward/reverse Kali-phase diagnostic; inferred offsets are not SS fixes."""
import argparse, datetime, json, logging, math, os
from fractions import Fraction as Q
from pathlib import Path
from scipy.optimize import brentq
import swisseph as sw
from ss_accuracy import diagnostics as diag, r94_workflows as r
from ss_recovered import ss_source_eclipse_rules as iv

W='UNVE_R94_DECLARED';FLAGS=sw.FLG_SWIEPH|sw.FLG_SIDEREAL|sw.FLG_NONUT|sw.FLG_SPEED

def wrap(x):return (x+180)%360-180

def calc(j,body):
    values,flags=sw.calc_ut(float(j),body,FLAGS)
    if not flags&sw.FLG_SWIEPH or not flags&sw.FLG_SIDEREAL:raise RuntimeError('Swiss ephemeris fallback or sidereal mode rejected')
    return values

def invert_mean(core,true,apsis,body):
    # Locally invert the existing source manda rule, retaining the source apsis.
    return brentq(lambda m:wrap(m+core.manda_correction(m%360,apsis,body)-true),true-12,true+12,xtol=1e-11)%360

def run(log_path):
    sw.set_ephe_path(os.environ.get('SS_SWISS_EPHE_PATH','/tmp/ss-swiss-eph'));sw.set_sid_mode(sw.SIDM_LAHIRI)
    t=Q(str(sw.julday(2018,7,27,21+3/60)));core=r.Core(W,manda_witness=W);epoch=r.EPOCH;days=t-epoch
    with diag.json_log(log_path,detail=True):
      with diag.trace('kali.lahiri_reverse',stage='2018_source_phases_and_inferred_offsets'):
        initial=core.reduced(epoch);state=core.reduced(t)
        ref_sun,ref_moon,ref_node=[calc(t,x) for x in (sw.SUN,sw.MOON,sw.MEAN_NODE)]
        bodymap={'Sun':ref_sun[0],'Moon':ref_moon[0]}
        inferred={};steps={}
        for body in ('Sun','Moon','Rahu','Sun.apsis','Moon.apsis'):
            rate=r.RATES[body];advance=days*rate
            reconstructed=(Q(str(initial[body]))+advance)%360
            difference=wrap(float(reconstructed)-state[body])
            if abs(difference)>1e-8:raise ArithmeticError('forward source phase failed')
            steps[body]={'initial_deg':initial[body],'rate_deg_per_day':float(rate),
               'completed_signed_revolutions_floor':int(advance//360),'advance_mod360_deg':float(advance%360),
               'final_mean_deg':state[body],'forward_closure_deg':difference}
            diag.event('kali.lahiri_reverse.forward',logging.INFO,body=body,**steps[body])
        for body,true in bodymap.items():
            mean=invert_mean(core,true,state[body+'.apsis'],body)
            inferred_epoch=(Q(str(mean))-days*r.RATES[body])%360
            offset=wrap(float(inferred_epoch)-initial[body])
            reconstructed=(float((Q(str(initial[body]))+days*r.RATES[body])%360)+offset)%360
            reconstructed_true=(reconstructed+core.manda_correction(reconstructed,state[body+'.apsis'],body))%360
            if abs(wrap(reconstructed_true-true))>1e-7:raise ArithmeticError('reverse phase failed')
            inferred[body]={'swiss_true_deg':true,'source_apsis_held_deg':state[body+'.apsis'],
              'required_mean_at_event_deg':mean,'implied_kali_mean_deg':float(inferred_epoch),'diagnostic_initial_offset_deg':offset,
              'forward_replay_true_deg':reconstructed_true,'replay_residual_deg':wrap(reconstructed_true-true)}
        n0=(Q(str(ref_node[0]))-days*r.RATES['Rahu'])%360
        inferred['Rahu']={'swiss_mean_node_deg':ref_node[0],'implied_kali_node_deg':float(n0),
          'diagnostic_initial_offset_deg':wrap(float(n0)-initial['Rahu'])}
        ss_sun=core.corrected(t,'Sun');ss_moon=core.corrected(t,'Moon')
        # Unmodified source diameters at source opposition, reused as fixed-geometry sensitivity.
        session=r.Session(t-2,t+2,W,manda_witness=W);mid=session.events('FULL_MOON')['events'][0]['jd']
        window=r.lunar_window_audit(str(mid),r.AXIS,latitude_witness=W,manda_witness=W,half_window_ghatika=15,sample_step_ghatika=1/24)
        inner=window['window']['inner_threshold_arcmin'];outer=window['window']['outer_threshold_arcmin']
        def scenario(name,sun_shift,moon_shift,node_shift):
            su=(state['Sun']+sun_shift)%360;mo=(state['Moon']+moon_shift)%360;node=(state['Rahu']+node_shift)%360
            sun=(su+core.manda_correction(su,state['Sun.apsis'],'Sun'))%360
            moon=(mo+core.manda_correction(mo,state['Moon.apsis'],'Moon'))%360
            phase=wrap(moon-sun-180);beta=iv.lunar_latitude_for_core(core,moon,node);sep=math.hypot(phase*60,beta)
            item={'scenario':name,'sun_true_deg':sun,'moon_true_deg':moon,'node_deg':node,'phase_deg':phase,'latitude_arcmin':beta,
               'planar_separation_arcmin':sep,'inner_margin_arcmin':sep-inner,'outer_margin_arcmin':sep-outer,
               'state_at_sample':'total_in_fixed_source_geometry' if sep<=inner else 'partial_in_fixed_source_geometry' if sep<=outer else 'no_umbra_in_fixed_source_geometry'}
            diag.event('kali.lahiri_reverse.scenario',logging.INFO,**item);return item
        so,mo,no=[inferred[x]['diagnostic_initial_offset_deg'] for x in ('Sun','Moon','Rahu')]
        scenarios=[scenario('unmodified',0,0,0),scenario('node_only',0,0,no),scenario('sun_moon_only',so,mo,0),scenario('all_three',so,mo,no)]
        # Analytic indistinguishability: an initial-phase shift and uniform rate shift
        # yielding the same final phase differ elsewhere; neither is an SS correction.
        aliases={body:{'equivalent_rate_shift_deg_per_day':inferred[body]['diagnostic_initial_offset_deg']/float(days),
                       'qualification':'single endpoint, one circular branch only; offset and rate are not separately identified'} for body in ('Sun','Moon','Rahu')}
        # Swiss at same numeric Kali JD is a model comparison; UT/TT uncertainty is large.
        ancient=[calc(epoch,x) for x in (sw.SUN,sw.MOON,sw.MEAN_NODE)]
        kali_sun=core.corrected(epoch,'Sun');kali_moon=core.corrected(epoch,'Moon')
        kali_source={'sun_true_deg':kali_sun['longitude_deg'],'moon_true_deg':kali_moon['longitude_deg'],
          'sun_manda_deg':kali_sun['manda_deg'],'moon_manda_deg':kali_moon['manda_deg'],
          'moon_minus_sun_deg':wrap(kali_moon['longitude_deg']-kali_sun['longitude_deg']),
          'node_deg':initial['Rahu'],'latitude_arcmin':iv.lunar_latitude_for_core(core,kali_moon['longitude_deg'],initial['Rahu'])}
        comparison={'sun_true_deg':ancient[0][0],'moon_true_deg':ancient[1][0],'mean_node_deg':ancient[2][0],
          'moon_minus_sun_deg':wrap(ancient[1][0]-ancient[0][0]),'swiss_tt_minus_ut_seconds':sw.deltat(float(epoch))*86400,
          'qualification':'Swiss reconstruction at the same numeric nominal JD; uncertain ancient UT/TT, physical-frame and historical epoch equivalence; not an observation.'}
        result={'axis':r.AXIS,'source_epoch_jd_exact':str(epoch),'elapsed_days_exact':str(days),'elapsed_days':float(days),
           'sample_jd_assumed_ut':float(t),'sample_time_utc_assumed':'2018-07-27T21:03:00',
           'witness':W,'source_kali_mean_phases_deg':initial,'forward_source_stages':steps,
           'event_source_true':{'sun_deg':ss_sun['longitude_deg'],'moon_deg':ss_moon['longitude_deg'],
             'sun_manda_deg':ss_sun['manda_deg'],'moon_manda_deg':ss_moon['manda_deg'],'node_deg':state['Rahu']},
           'reverse_inferred_diagnostic_only':inferred,'parameter_aliases_single_endpoint':aliases,
           'source_kali_true_state':kali_source,'swiss_same_numeric_kali_jd':comparison,'fixed_source_totality_threshold_arcmin':inner,'fixed_source_overlap_threshold_arcmin':outer,
           'diagnostic_scenarios_at_anchor_only':scenarios,
           'ss_constants_changed':False,'baseline_changed':False,'status':'UNRESOLVED_REVERSE_OFFSETS_ARE_NOT_SOURCE_CORRECTIONS',
           'limitations':['Reverse inference uses the event being assessed as its own input; it is not independent validation or prediction.',
            'Inversion holds source apsides fixed and applies SS mean rates; different apsis, rate or clock assumptions change inferred initial state.',
            'SS and Swiss physical planes and historical epoch/UT correspondence are unverified; Swiss node is a model mean node.',
            'Whole-revolution ambiguity, correlated epoch offsets and rate aliases prevent unique attribution from one event.',
            'Fixed source shadow diameters are a local diagnostic, not recomputed contacts or a source-backed algorithm.',
            'No SS constants or baseline were changed, and no calculated offset was applied to production.']}
        diag.event('kali.lahiri_reverse.result',logging.INFO,elapsed_days=float(days),offsets_deg={k:v['diagnostic_initial_offset_deg'] for k,v in inferred.items()},status=result['status'])
        return result
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--log',required=True);p.add_argument('--output',required=True);a=p.parse_args()
    result=run(a.log);Path(a.output).write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
