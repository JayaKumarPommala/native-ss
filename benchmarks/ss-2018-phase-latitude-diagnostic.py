#!/usr/bin/env python3
"""2018 lunar phase/latitude counterfactuals; no state or constant changes."""
import argparse,datetime,json,logging,math,os
from fractions import Fraction as Q
from pathlib import Path
from scipy.optimize import minimize_scalar
import swisseph as s
from ss_accuracy import diagnostics as diag,r94_workflows as r
from ss_recovered import ss_source_eclipse_rules as iv
ROOT=Path(__file__).resolve().parents[1];W='UNVE_R94_DECLARED';F=s.FLG_SWIEPH|s.FLG_NONUT

def iso(j):return (datetime.datetime(2000,1,1,12)+datetime.timedelta(seconds=round((float(j)-2451545)*86400))).isoformat(timespec='seconds')
def wrap(x):return (x+180)%360-180

def inputs(core,t):
    j=float(t);st=core.reduced(t);sun=core.corrected(t,'Sun')['longitude_deg'];moon=core.corrected(t,'Moon')['longitude_deg']
    sm,sf=s.calc_ut(j,s.SUN,F);mm,mf=s.calc_ut(j,s.MOON,F)
    if not sf&s.FLG_SWIEPH or not mf&s.FLG_SWIEPH:raise ValueError('Swiss fallback rejected')
    return {'source_phase_deg':wrap(moon-sun-180),'source_latitude_arcmin':iv.lunar_latitude_for_core(core,moon,st['Rahu']),
            'swiss_phase_deg':wrap(mm[0]-sm[0]-180),'swiss_latitude_arcmin':mm[1]*60,
            'source_moon_minus_node_deg':wrap(moon-st['Rahu'])}

def check_case(day):
    y,mo,d=map(int,day.split('-'));center=s.julday(y,mo,d,12);sess=r.Session(Q(str(center))-2,Q(str(center))+2,W,manda_witness=W)
    roots=sess.events('FULL_MOON')['events']
    if len(roots)!=1:raise ValueError('one source full-moon root required')
    mid=roots[0]['jd'];core=sess.core
    base=r.lunar_window_audit(str(mid),r.AXIS,latitude_witness=W,manda_witness=W,half_window_ghatika=15,sample_step_ghatika=1/24)
    inner=(base['shadow_diameter_arcmin']-base['moon_diameter_arcmin'])/2
    outer=(base['shadow_diameter_arcmin']+base['moon_diameter_arcmin'])/2
    if inner<=0:raise ValueError('umbra smaller than moon; no totality threshold')
    # Same physical time reference numerical axis. Mixed substitutions are
    # analyses, not reinitialization or an SS-sourced recipe.
    def components(h):
        x=inputs(core,mid+Q(str(h))/24)
        return x
    grid=[-6+i/12 for i in range(145)];cache=[components(h) for h in grid]
    def sep(x,phase_source,latitude_source):
        return math.hypot(x[phase_source+'_phase_deg']*60,x[latitude_source+'_latitude_arcmin'])
    cases=[]
    for a,b in [('source','source'),('swiss','source'),('source','swiss'),('swiss','swiss')]:
        vals=[sep(x,a,b) for x in cache];i=min(range(len(grid)),key=vals.__getitem__)
        if i in (0,len(grid)-1):raise ValueError('minimum on boundary')
        sol=minimize_scalar(lambda h:sep(components(h),a,b),bounds=(grid[i-1],grid[i+1]),method='bounded',options={'xatol':1e-8})
        if not sol.success:raise RuntimeError('minimization failed')
        rec={'phase_component':a,'latitude_component':b,'time_ut_like':iso(mid+Q(str(sol.x))/24),
             'min_arcmin':sol.fun,'fixed_source_inner_threshold_arcmin':inner,'margin_arcmin':sol.fun-inner,
             'source_fixed_diameters':True,'classification':'TOTAL_IN_DIAGNOSTIC_WINDOW' if sol.fun<inner else 'NO_TOTAL_IN_DIAGNOSTIC_WINDOW',
             'qualification':'Swapping one or both Swiss quantities is an analytical mixed-model counterfactual, not an SS prediction, source interpretation, observation or fit; allocation depends on substitution design.'}
        cases.append(rec);diag.event('eclipse.phase_latitude_diagnostic.counterfactual',logging.INFO,day=day,**rec)
    samples=[]
    if day=='2018-07-27':
        for h,source in [(20+22/60,'ASSA visual estimates at stated time; image schedule and catalog phase times must not be treated as measured U1–U4'),(21+3/60,'ESA image 23:03 CEST, image timestamp minute precision, clock uncertainty unstated')]:
            j=s.julday(y,mo,d,h);x=inputs(core,Q(str(j)));dist=sep(x,'source','source')
            samples.append({'nominal_utc':iso(j),'source_description':source,**x,
                'source_separation_arcmin':dist,'fixed_source_inner_threshold_arcmin':inner,
                'fixed_source_outer_threshold_arcmin':outer,'source_outer_margin_arcmin':dist-outer,
                'source_total_under_clock_and_plane_assumptions':dist<=inner,
                'source_umbra_overlap_under_clock_and_plane_assumptions':dist<=outer})
    return {'date':day,'source_opposition_ut_like':iso(mid),'source_moon_diameter_arcmin':base['moon_diameter_arcmin'],
       'source_shadow_diameter_arcmin':base['shadow_diameter_arcmin'],'counterfactual_minima':cases,'observed_samples':samples,
       'qualification':'Fixed source diameters, ±6 hour sampled window and single local minimum; source numeric axis treated as UT-like; physical SS and Swiss planes not authenticated.'}

def run(log):
    s.set_ephe_path(os.environ.get('SS_SWISS_EPHE_PATH','/tmp/ss-swiss-eph'))
    with diag.json_log(log,detail=True):
      with diag.trace('eclipse.phase_latitude_diagnostic',stage='2018_case_and_2022_control'):
        cases=[check_case('2018-07-27'),check_case('2022-05-16')]
        return {'cases':cases,'constants_changed':False,'baseline_changed':False,
          'sources':['https://www.esa.int/About_Us/ESAC/Lunar_eclipse_27_July_2018',
            'https://www.mnassa.org.za/html/Dec2018/2018MNASSA..77..Dec.pdf',
            'https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta!ranganatha.2.57',
            'https://indike.org/pramana/in.astro.siddhanta.early.suryasiddhanta!ranganatha.4.15'],
          'limitations':['Counterfactual combinations use reference quantities and source diameters; they are not SS outputs or permission to adjust constants.',
            'ASSA report table 1 attributes contacts to Espenak predictions; images, visual estimates and spectra are observations, not independent measured U1–U4.',
            'Source-to-UT time mapping and physical reference plane remain conditional; Swiss is not an independent observation.',
            'This analysis does not identify a uniquely responsible SS parameter or prove a global absence of an eclipse.',
            'One source-geometry minimum per sampled window; no formal calibrated error or observer-specific projection.']}
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--log',required=True);p.add_argument('--output',required=True);a=p.parse_args()
    d=run(a.log);Path(a.output).write_text(json.dumps(d,indent=2)+'\n');print(json.dumps(d,indent=2))
