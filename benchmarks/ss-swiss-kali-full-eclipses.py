#!/usr/bin/env python3
"""Swiss-at-Kali initialization of a separate SS luminary diagnostic core."""
import argparse, json, logging, math, os
from fractions import Fraction as Q
from pathlib import Path
from scipy.optimize import brentq
import swisseph as swe
from ss_accuracy import diagnostics as diag, r94_workflows as r, eclipse_intersections as e

W='UNVE_R94_DECLARED'
def wrap(x): return (x+180)%360-180

def swiss(jd, body):
    x, flags=swe.calc_ut(float(jd),body,swe.FLG_SWIEPH|swe.FLG_SPEED|swe.FLG_NONUT)
    if not flags & swe.FLG_SWIEPH: raise RuntimeError('Swiss-file fallback is not permitted')
    return x

class InitializedCore(r.Core):
    def __init__(self, offsets):
        super().__init__(W,manda_witness=W); self.offsets=offsets
    def reduced(self,t):
        p=dict(super().reduced(t))
        for k,v in self.offsets.items(): p[k]=(p[k]+v)%360
        return p
    def unwrapped_phase_local(self,t,ref):
        return super().unwrapped_phase_local(t,ref)+self.offsets['Moon']-self.offsets['Sun']

def initialize():
    t=r.EPOCH; sun=swiss(t,swe.SUN);moon=swiss(t,swe.MOON)
    node=swiss(t,swe.MEAN_NODE); apog=swiss(t,swe.MEAN_APOG)
    # nod_aps_ut returns mean Sun apogee in the chosen ecliptic of date.
    sun_apog=swe.nod_aps_ut(float(t),swe.SUN,swe.FLG_SWIEPH|swe.FLG_NONUT,swe.NODBIT_MEAN)[3][0]
    native=r.Core(W,manda_witness=W);p=native.reduced(t); target_sun=p['Sun']
    # Fixed shared reference-origin rotation maps Swiss true Sun into source's
    # native epoch zero; it is an engineering convention, not an SS reading.
    z=wrap(target_sun-sun[0]); true={'Sun':(sun[0]+z)%360,'Moon':(moon[0]+z)%360}
    desired={'Sun.apsis':(sun_apog+z)%360,'Moon.apsis':(apog[0]+z)%360,'Rahu':(node[0]+z)%360}
    for body in ('Sun','Moon'):
        goal=true[body]; apsis=desired[body+'.apsis']
        mean=brentq(lambda x:wrap(x+native.manda_correction(x,apsis,body)-goal),goal-15,goal+15)
        desired[body]=mean%360
    offsets={k:wrap(desired[k]-p[k]) for k in desired}
    core=InitializedCore(offsets)
    residual={b:wrap(core.corrected(t,b)['longitude_deg']-true[b]) for b in ('Sun','Moon')}
    if any(abs(x)>1e-7 for x in residual.values()): raise ArithmeticError('initial longitude inversion failed')
    return core,{'jd_nominal_ut':str(t),'swiss_sun':sun,'swiss_moon':moon,'swiss_mean_node':node,
        'swiss_mean_lunar_apogee':apog,'swiss_mean_sun_apogee_deg':sun_apog,'source_frame_origin_rotation_deg':z,
        'state_offsets_deg':offsets,'longitude_initial_residual_deg':residual}

def references(year,body):
    start=swe.julday(year,1,1,0);end=swe.julday(year+1,1,1,0); cursor=start-3;out=[]
    func=swe.sol_eclipse_when_glob if body=='SOLAR' else swe.lun_eclipse_when
    while True:
        flag,times=func(cursor,swe.FLG_SWIEPH);t=times[0]
        if t>=end: break
        if t>=start: out.append({'jd_ut':t,'flags':flag,'partial':bool(flag&swe.ECL_PARTIAL),'total':bool(flag&swe.ECL_TOTAL),'penumbral':bool(flag&swe.ECL_PENUMBRAL) if body=='LUNAR' else False,'annular':bool(flag&swe.ECL_ANNULAR) if body=='SOLAR' else False})
        cursor=t+10
    return out

def run(log):
    swe.set_ephe_path(os.environ.get('SS_SWISS_EPHE_PATH','/tmp/ss-swiss-eph'))
    with diag.json_log(log,detail=True):
      with diag.trace('swiss_kali_eclipses',stage='forward_holdout_2000_2027'):
        c,anchor=initialize()
        diag.event('swiss_kali_eclipses.initialization',logging.INFO,anchor=anchor,
                   qualification='Swiss lunar mean points have their own analytic model; returned SWIEPH flag is not proof they derive from the checked ephemeris files.')
        output={'anchor':anchor,'years':{},'limitations':['Swiss mean apsides are mapped onto SS mandoccas by an unverified common ecliptic and longitude-origin convention.', 'Swiss apparent ecliptic-of-date positions, SS model plane and nominal UT are not certified equivalent; 3102 BCE delta-T uncertainty applies.', 'Solar envelopes are necessary bounds, not global eclipse predictions; lunar records test umbra at opposition only, not penumbra, contacts or visibility.', 'Swiss eclipse products are model references, not measured observations; no SS constants or baseline changed.', 'SWIEPH flags do not establish file-backed derivation for Swiss mean lunar node or apogee.']}
        for year in range(2000,2028):
          lo=Q(str(swe.julday(year,1,1,0)));hi=Q(str(swe.julday(year+1,1,1,0))); session=r.Session(lo,hi,W,manda_witness=W);session.core=c
          row={}
          for kind in ('SOLAR','LUNAR'):
            stream=session.events('NEW_MOON' if kind=='SOLAR' else 'FULL_MOON')
            if stream['status']!='COMPUTED': raise RuntimeError(str(stream))
            source=[e._instant(c,event,kind,'RANGANATHA_RECURRENCE') for event in stream['events']]
            ref=references(year,kind); matches=[]
            for target in ref:
                near=min(source,key=lambda x:abs(float(x['jd_nominal_ut'])-target['jd_ut']))
                delta=(float(near['jd_nominal_ut'])-target['jd_ut'])*1440
                matches.append({'reference':target,'source_phase_minus_reference_max_min':delta,
                    'source_latitude_arcmin':near['lunar_latitude_arcmin'],
                    'source_status':near.get('envelope_status',near.get('intersection_status')),
                    'within_two_days':abs(delta)<=2880})
            row[kind]={'phase_count':len(source),'reference_count':len(ref),'matches':matches,
              'candidates':[{'jd_nominal_ut':float(x['jd_nominal_ut']),'lunar_latitude_arcmin':x['lunar_latitude_arcmin'],'status':x.get('envelope_status',x.get('intersection_status'))} for x in source if (x.get('envelope_status')=='NOT_EXCLUDED_AT_CONJUNCTION_BOUND' or x.get('intersection_status','').startswith(('PARTIAL','TOTAL','EXTERNAL')))]}
          output['years'][str(year)]=row
          diag.event('swiss_kali_eclipses.year',logging.INFO,year=year,solar_reference_count=len(row['SOLAR']['matches']),lunar_reference_count=len(row['LUNAR']['matches']))
    return output
if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--log',required=True);parser.add_argument('--output',required=True);args=parser.parse_args()
    data=run(args.log);Path(args.output).write_text(json.dumps(data,default=str,indent=2)+'\n')
    print('years',len(data['years']),'anchor',json.dumps(data['anchor'],default=str))
