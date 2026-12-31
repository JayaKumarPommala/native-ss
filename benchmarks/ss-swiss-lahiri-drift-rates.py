#!/usr/bin/env python3
"""Descriptive SS-vs-Swiss Lahiri drift rates; never fitted into source."""
import argparse,csv,datetime,json,logging,math,os,statistics
from collections import defaultdict
from fractions import Fraction as Q
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import swisseph as sw
from ss_accuracy import diagnostics as diag,r94_workflows as r
from ss_recovered import ss_source_eclipse_rules as iv
W='UNVE_R94_DECLARED';F=sw.FLG_SWIEPH|sw.FLG_SIDEREAL|sw.FLG_NONUT

def wrap(x):return (x+180)%360-180

def get(jd,body,clock='UT'):
 values,flags=(sw.calc_ut if clock=='UT' else sw.calc)(float(jd),body,F)
 if not flags&sw.FLG_SWIEPH or not flags&sw.FLG_SIDEREAL:raise RuntimeError('Swiss file-backed sidereal Sun/Moon unavailable')
 return values

def phase(core,jd,clock='UT'):
 t=Q(str(jd));S=core.corrected(t,'Sun')['longitude_deg'];M=core.corrected(t,'Moon')['longitude_deg']
 s=get(jd,sw.SUN,clock)[0];m=get(jd,sw.MOON,clock)[0]
 return {'sun_deg':wrap(S-s),'moon_deg':wrap(M-m),'phase_deg':wrap((M-S)-(m-s))}

def fit(rows,key,lo,hi):
 data=[(float(x['astronomical_year'])+.5,x[key]) for x in rows if lo<=x['astronomical_year']<=hi and x['complete_calendar_year']]
 if len(data)<2:raise ValueError('two or more complete years required')
 xbar=statistics.mean(x for x,y in data);ybar=statistics.mean(y for x,y in data)
 if max(y for x,y in data)-min(y for x,y in data)>=180:raise ValueError('annual residual wrapping ambiguous')
 slope=sum((x-xbar)*(y-ybar) for x,y in data)/sum((x-xbar)**2 for x,y in data)
 scatter=math.sqrt(statistics.mean((y-ybar-slope*(x-xbar))**2 for x,y in data))
 return {'calendar_years_inclusive':[lo,hi],'years':len(data),'slope_deg_per_century':slope*100,'slope_arcseconds_per_year':slope*3600,
  'annual_mean_detrended_rms_deg':scatter,'qualification':'Descriptive least-squares slope of sampled model residual annual means; no coefficient is applied to SS and no observational confidence interval is claimed.'}

def chart(rows,path):
 fig,axes=plt.subplots(2,1,figsize=(11,8),layout='constrained')
 x=[q['astronomical_year'] for q in rows];axes[0].plot(x,[q['node_residual_deg'] for q in rows],color='#006f87',lw=1)
 axes[0].set_title('SS − Swiss Lahiri mean lunar node',loc='left',fontweight='bold');axes[0].set_ylabel('degrees');axes[0].axhline(0,color='#777',lw=.6);axes[0].grid(alpha=.25)
 axes[1].plot(x,[q['phase_deg'] for q in rows],color='#9a3074',lw=1)
 axes[1].set_title('Annual mean of sampled SS − Swiss true Sun–Moon phase',loc='left',fontweight='bold');axes[1].set_ylabel('degrees');axes[1].set_xlabel('Astronomical year (0 = 1 BCE)');axes[1].axhline(0,color='#777',lw=.6);axes[1].grid(alpha=.25)
 fig.text(.5,-.005,'Model differences, not observations; UT-like source clock and physical plane are assumed. Ten-day sampling; partial endpoints excluded from slopes.',ha='center',fontsize=8)
 fig.savefig(path,dpi=135,bbox_inches='tight');plt.close(fig)

def run(log,csvfile,chartfile):
 sw.set_ephe_path(os.environ.get('SS_SWISS_EPHE_PATH','/tmp/ss-swiss-eph'));sw.set_sid_mode(sw.SIDM_LAHIRI);core=r.Core(W,manda_witness=W)
 epoch=float(r.EPOCH);end=sw.julday(2027,1,1,0,sw.GREG_CAL);groups=defaultdict(lambda:defaultdict(list));count=0
 with diag.json_log(log,detail=False):
  with diag.trace('lahiri.drift_rates',stage='ten_day_samples_and_annual_means'):
   jd=epoch
   while jd<end:
    y=sw.revjul(jd,sw.GREG_CAL)[0];p=phase(core,jd)
    for k,v in p.items():groups[y][k].append(v)
    count+=1;jd=epoch+count*10
   rows=[]
   for y in sorted(groups):
    data=groups[y];p={k:statistics.fmean(v) for k,v in data.items()}
    if any(max(data[k])-min(data[k])>=180 for k in data):raise ValueError('phase wraps within calendar year')
    middle=sw.julday(y,7,1,12,sw.GREG_CAL);s=core.reduced(Q(str(middle)))['Rahu'];n=get(middle,sw.MEAN_NODE)[0]
    full=sw.julday(y,1,1,0,sw.GREG_CAL)>=epoch and sw.julday(y+1,1,1,0,sw.GREG_CAL)<=end
    row={'astronomical_year':y,'sample_count':len(data['phase_deg']),'complete_calendar_year':full,**p,'node_residual_deg':wrap(s-n)}
    rows.append(row)
   spans=[(-3100,2026),(1800,1900),(1900,1999),(2000,2026),(1800,2026)]
   fits={f'{lo}_{hi}':{k:fit(rows,k,lo,hi) for k in ('node_residual_deg','phase_deg','sun_deg','moon_deg')} for lo,hi in spans}
   # Independent denser cadence checks modern annual-mean phase slope.
   dense_start=sw.julday(2000,1,1,0,sw.GREG_CAL);dense_groups=defaultdict(list);dcount=0
   while dense_start+5*dcount<end:
    at=dense_start+5*dcount;y=sw.revjul(at,sw.GREG_CAL)[0];dense_groups[y].append(phase(core,at)['phase_deg']);dcount+=1
   dense_rows=[{'astronomical_year':y,'complete_calendar_year':True,'phase_deg':statistics.fmean(v)} for y,v in sorted(dense_groups.items())]
   dense_fit=fit(dense_rows,'phase_deg',2000,2026)
   # Separate prior model event comparisons; no use of eclipse dates as seeds.
   gate=json.loads((Path(__file__).resolve().parents[1]/'research/ss-accuracy/SS_KALI_CLOCK_PLANE_ECLIPSE_GATE.json').read_text())
   nodeledger=json.loads((Path(__file__).resolve().parents[1]/'research/ss-accuracy/SS_LAHIRI_NODE_PHASE_LEDGER.json').read_text())
   kali_ut=phase(core,epoch,'UT');kali_tt=phase(core,epoch,'TT');
   image2022=next(x for x in gate['events'] if x['date']=='2022-05-16');j2022=sw.julday(2022,5,16,4+14/60+9/3600);event=phase(core,j2022,'UT')
   event_tt=phase(core,j2022,'TT');elapsed=j2022-epoch;endpoint={'start_phase_residual_ut_deg':kali_ut['phase_deg'],'end_2022_opposition_phase_residual_deg':event['phase_deg'],
    'elapsed_nominal_days':elapsed,'start_to_end_phase_change_wrapped_deg':wrap(event['phase_deg']-kali_ut['phase_deg']),
    'endpoint_ratio_deg_per_century':wrap(event['phase_deg']-kali_ut['phase_deg'])/elapsed*36525,
    'kali_same_numeric_tt_phase_residual_deg':kali_tt['phase_deg'],
    'end_2022_opposition_same_numeric_tt_phase_residual_deg':event_tt['phase_deg'],
    'tt_endpoint_ratio_deg_per_century':wrap(event_tt['phase_deg']-kali_tt['phase_deg'])/elapsed*36525,
    'qualification':'Two-instant ratio includes short-period phase and clock assumptions; it is not a measured secular rate.'}
   with open(csvfile,'w',newline='') as f:
    writer=csv.DictWriter(f,fieldnames=rows[0].keys());writer.writeheader();writer.writerows(rows)
   chart(rows,chartfile)
   result={'method':{'source':'unchanged R94 SS baseline; no Swiss-seeded positions','reference':'Swiss Lahiri geocentric apparent no-nutation; source numeric JD UT-like',
     'sampling':'every 10 nominal days grouped into proleptic Gregorian astronomical calendar years; full years only in slopes',
     'sample_count':count,'year_rows':len(rows),'fit':'linear descriptive fit to annual means; raw angles must not wrap within a year; no fitted values applied'},
    'source_mean_rates_deg_per_day':{k:float(r.RATES[k]) for k in ('Sun','Moon','Rahu')},
    'source_mean_moon_minus_sun_deg_per_day':float(r.RATES['Moon']-r.RATES['Sun']),
    'annual_mean_fit':fits,'modern_5day_phase_cadence_check':{'sample_count':dcount,'fit':dense_fit,'qualification':'Independent five-day calendar-start sample schedule versus the ten-day epoch-start schedule; this checks sampling sensitivity, not observational uncertainty.'},'phase_endpoint_diagnostic':endpoint,'node_exact_annual_unwrap_prior':nodeledger['node_endpoints'],
    'eclipse_opposition_errors_minutes':{x['date']:x['ss_minus_swiss_opposition_minutes'] for x in gate['events']},
    'ss_values_seeded_from_swiss':False,'ss_constants_changed':False,'baseline_changed':False,
    'limitations':['Ten-day sampled yearly means and least-squares rates are descriptive model-to-model summaries, not observational estimates, independent data or exact mean elements.',
     'Sun and Moon absolute longitude residual slopes depend on assuming a common SS/Swiss physical plane and Lahiri zero. Relative phase removes common zero but not plane or time mismatch.',
     'Calendar-year sampling can alias motions; no formal error bars are claimed. Correlated modeled data do not justify independent-sample uncertainty.',
     'Ancient SS axis UT mapping is unverified; same numeric JD interpreted as TT changes the ancient reference phase and can alter long-term rate estimates.',
     'Mean-node reference is an analytical Swiss model, not a measured node. SS and Swiss node definitions may differ.',
     'Eclipse-opposition residuals are distinct from eclipse maxima or contact errors; a secular phase rate cannot explain a single eclipse timing without periodic terms.',
     'No regression coefficient, observation or Swiss state changes the source model or baseline.']}
   diag.event('lahiri.drift_rates.summary',logging.INFO,samples=count,years=len(rows));return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--log',required=True);p.add_argument('--csv',required=True);p.add_argument('--chart',required=True);p.add_argument('--output',required=True);a=p.parse_args()
 d=run(a.log,a.csv,a.chart);Path(a.output).write_text(json.dumps(d,indent=2)+'\n');print(json.dumps(d,indent=2))
