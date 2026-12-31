#!/usr/bin/env python3
"""Trace the 1860 calendar, corrected durations and independent crater record."""
import argparse,datetime,json,logging,math,os
from fractions import Fraction as Q
from pathlib import Path
from scipy.optimize import brentq
import swisseph as sw
from ss_accuracy import burgess_1860 as b,diagnostics as diag,epoch_rules as ep,r94_workflows as r
ROOT=Path(__file__).resolve().parents[1]

def iso(j):return (datetime.datetime(2000,1,1,12)+datetime.timedelta(seconds=round((float(j)-2451545)*86400))).isoformat(timespec='seconds')
def jul(day,hour):return sw.julday(1860,2,day,hour)
def phase(j):
    flags=sw.FLG_SWIEPH|sw.FLG_NONUT
    a,fa=sw.calc_ut(j,sw.SUN,flags);m,fm=sw.calc_ut(j,sw.MOON,flags)
    if not fa&sw.FLG_SWIEPH or not fm&sw.FLG_SWIEPH:raise ValueError('Swiss ephemeris fallback')
    return ((m[0]-a[0]-180+180)%360)-180

def run(log):
    sw.set_ephe_path(os.environ.get('SS_SWISS_EPHE_PATH','/tmp/ss-swiss-eph'))
    with diag.json_log(log,detail=True):
      with diag.trace('burgess1860.independent',stage='calendar_duration_observations'):
        strict=b.replay();p=b.replay(boundary='PRINTED_DAY'); root=Q(p['source_opposition_nominal_jd'])
        choices=[]
        for n,days in [('printed_day',1811981),('literal_14_tithis',1811982)]:
          midnight=r.EPOCH+days+b.MERIDIAN_SIDEREAL_DAYS*b.SIDEREAL_TO_CIVIL
          result=r.Session(midnight-2,midnight+2,b.W,manda_witness=b.W).events('FULL_MOON')
          if len(result['events'])!=1:raise ValueError('expected one nearby source opposition')
          near=result['events'][0]['jd']
          delta=float(near-midnight)*24
          choices.append({'interpretation':n,'kali_day':days,'washington_midnight_ut_like':iso(midnight),
              'source_opposition_ut_like':iso(near),'opposition_minus_midnight_hours':delta,
              'is_preceding_midnight_for_this_source_opposition':delta>0})
        rows={x['quantity']:x for x in p['stages']}
        contacts={}
        for label,name,sign in [('U1','external_first_half_duration',-1),('U2','internal_first_half_duration',-1),('U3','internal_last_half_duration',1),('U4','external_last_half_duration',1)]:
          value=rows[name]['value'];j=root+sign*Q(str(value))*b.SIDEREAL_TO_CIVIL/60
          contacts[label]={'source_jd_ut_like':float(j),'source_ut_like':iso(j),'computed_half_sidereal_ghati':value,
              'printed_half_sidereal_ghati':rows[name]['printed']}
        flag,t=sw.lun_eclipse_when(jul(4,0),sw.FLG_SWIEPH)
        if not flag&sw.ECL_PARTIAL or abs(t[0]-jul(7,2))>1:raise ValueError('Swiss partial eclipse missing')
        swroot=brentq(phase,t[0]-.5,t[0]+.5,xtol=1e-9)
        # Historical table labels astronomical Feb 6 GMT hours from noon; the
        # conversion is conditional on that convention. It is not modern UTC.
        observed=[]
        for label,hours,mins,secs in [('Aristarchus ingress bisected',13,9,55),('Grimaldi cleared',14,55,17),('Aristarchus egress bisected',15,14,14),('Picard egress bisected',15,47,44)]:
          j=jul(6,12+hours+mins/60+secs/3600)
          obs={'feature_event':label,'printed_astronomical_gmt_hms':f'{hours:02}:{mins:02}:{secs:02}',
              'converted_mean_gmt_civil_label':iso(j),'jd_mean_gmt':j,
              'inside_source_computed_totality_under_nominal_clock':contacts['U2']['source_jd_ut_like']<j<contacts['U3']['source_jd_ut_like'],
              'qualification':'Lunar crater-edge observation, not whole-Moon contact; mean GMT noon-based date conversion and source UT-like clock are assumptions. No quantified visual-edge uncertainty.'}
          observed.append(obs);diag.event('burgess1860.independent.crater',logging.INFO,**obs)
        visual=b.visual_collation(); scan={'source_description':'1935 Calcutta reprint of Burgess translation',
            'reprint_sha256':visual['source_sha256'],'checked_pdf_pages_one_based':[392,393,401,402,403],
            'qualification':'Re-inspection of cached 1935 reprint images, not independent 1860 printing or manuscript.'}
        return {'calendar':{'strict_status':strict['status'],'strict_calendar':strict['calendar'],'candidate_midnights':choices,
            'scope':'Printed day identifies the immediately preceding model midnight; historical reason for 14-tithi arithmetic discrepancy remains unproven.'},
          'inner_arithmetic':visual,'conditional_1860_source':{'opposition_ut_like':iso(root),'contacts':contacts,
              'reported_classification':'total',
              'qualification':'Printed day and source numeric JD compared as UT-like; copied rounding and physical time mapping remain conditional.'},
          'swiss_reference':{'classification':'partial','greatest_ut':iso(t[0]),'opposition_ut':iso(swroot),
              'u1_ut':iso(t[2]),'u4_ut':iso(t[3]),'backend':'Swiss ephemeris',
              'source_opposition_minus_swiss_minutes':(float(root)-swroot)*1440,
              'qualification':'Ephemeris calculation is a modern reference model, not an independently observed contact.'},
          'observed_1860':{'source':'https://academic.oup.com/mnras/article-pdf/20/5/218/2967393/mnras20-0218.pdf',
              'observer':'Norman Pogson, Hartwell Observatory; 1860 report','raw_convention':'Feb 6 G.M.T. h 13–15, interpreted as noon-based astronomical GMT',
              'observation_notes':'Observer reports the shadow edge was indefinite and neither whole-Moon first nor last contact could be observed.',
              'crater_events':observed,'printed_precision':'1 second; not an uncertainty bound',
              'qualification':'Contemporary direct feature-shadow observations, not measured U1/U2/U3/U4 or calibrated error intervals.'},
          'reprint_evidence':scan,'constants_changed':False,'baseline_changed':False,
          'limits':['Calendar midpoint selection is model-internal, not proof of a historical observed tithi convention or typo.',
             'The local true-tithi boundary cannot be substituted for mean omitted-tithi arithmetic without source support.',
             'The 1860 case and 2025 contact record constrain model output, not a unique parameter.',
             'Chronology, photographic/visual edge, noon-based date interpretation and source-to-GMT mapping have unresolved uncertainties.']}
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--log',required=True);p.add_argument('--output',required=True);a=p.parse_args()
    d=run(a.log);Path(a.output).write_text(json.dumps(d,indent=2,default=str)+'\n');print(json.dumps(d,indent=2,default=str))
