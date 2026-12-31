#!/usr/bin/env python3
"""Quarterly fixed-frame source and Lahiri audit; no model fit or constant changes."""
import argparse,csv,datetime,gzip,importlib.util,json,logging,math,os
from fractions import Fraction as Q
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import swisseph as sw
from ss_accuracy import diagnostics as diag,r94_workflows as r
from ss_recovered import ss_source_eclipse_rules as iv
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('kali_init',ROOT/'benchmarks/ss-2018-lahiri-kali-initialization.py')
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
W=m.W

def sample(core,jd,ref):
 t=Q(str(jd));p=core.reduced(t);sun=core.corrected(t,'Sun');moon=core.corrected(t,'Moon');node=p['Rahu']
 phase=m.wrap(moon['longitude_deg']-sun['longitude_deg']);refphase=m.wrap(ref['moon']-ref['sun'])
 arc=m.wrap(moon['longitude_deg']-node);refarc=m.wrap(ref['moon']-ref['node'])
 beta=iv.lunar_latitude_for_core(core,moon['longitude_deg'],node)
 out={'sun_mean':p['Sun'],'moon_mean':p['Moon'],'sun_apsis':p['Sun.apsis'],'moon_apsis':p['Moon.apsis'],
 'sun_manda':sun['manda_deg'],'moon_manda':moon['manda_deg'],'sun_true':sun['longitude_deg'],'moon_true':moon['longitude_deg'],
 'sun_rate_deg_per_day':core.speed(t,'Sun'),'moon_rate_deg_per_day':core.speed(t,'Moon'),'node_rate_deg_per_day':float(r.RATES['Rahu']),
 'node':node,'latitude_arcmin':beta,'phase_residual_deg':m.wrap(phase-refphase),
 'moon_node_residual_deg':m.wrap(arc-refarc),'node_sun_residual_deg':m.wrap((node-sun['longitude_deg'])-(ref['node']-ref['sun'])),
 'latitude_residual_arcmin':beta-ref['lat_arcmin'],'node_residual_deg':m.wrap(node-ref['node']),
 'moon_apsis_residual_deg':m.wrap(p['Moon.apsis']-ref['moon_apsis']),
 'sun_apsis_residual_deg':m.wrap(p['Sun.apsis']-ref['sun_apsis']),
 'sun_longitude_residual_deg':m.wrap(sun['longitude_deg']-ref['sun']),
 'moon_longitude_residual_deg':m.wrap(moon['longitude_deg']-ref['moon'])}
 if abs(m.wrap(out['phase_residual_deg']-out['node_sun_residual_deg']-out['moon_node_residual_deg']))>1e-8:raise ArithmeticError('relative angular identity')
 return out

def reference(jd):
 sun,moon,node,ap=[m.get(jd,k) for k in (sw.SUN,sw.MOON,sw.MEAN_NODE,sw.MEAN_APOG)]
 sun_ap_trop=sw.nod_aps_ut(jd,sw.SUN,m.F & ~sw.FLG_SIDEREAL,sw.NODBIT_MEAN)[3][0]
 return {'sun':sun[0],'moon':moon[0],'node':node[0],'moon_apsis':ap[0],
  'sun_apsis':(sun_ap_trop-sw.get_ayanamsa_ut(jd))%360,'lat_arcmin':moon[1]*60,
  'sun_rate_deg_per_day':sun[3],'moon_rate_deg_per_day':moon[3],'delta_t_seconds':sw.deltat(jd)*86400,
  'ayanamsa_deg':sw.get_ayanamsa_ut(jd)}

def interventions(offsets,center,label):
 # A one-at-a-time restoration of the source Kali mean/apsis/node phase;
 # results are intervention-order dependent and not source-backed fixes.
 combos={'seeded':offsets,'restore_sun_mean':{**offsets,'Sun':0},'restore_moon_mean':{**offsets,'Moon':0},
 'restore_node':{**offsets,'Rahu':0},'restore_solar_apsis':{**offsets,'Sun.apsis':0},
 'restore_lunar_apsis':{**offsets,'Moon.apsis':0},
 'restore_both_apsides':{**offsets,'Sun.apsis':0,'Moon.apsis':0},
 'restore_mean_and_node':{**offsets,'Sun':0,'Moon':0,'Rahu':0},
 'baseline':{k:0 for k in offsets}}
 out={}
 for name,off in combos.items():
  core=m.ExperimentalCore(off);out[name]=m.evaluate(core,center,label)
  diag.event('lahiri.interval.intervention',logging.INFO,scenario=name,event_label=label,source_minus_swiss_opposition_minutes=out[name]['source_minus_swiss_opposition_minutes'],
   source_window_classification=out[name]['at_source_opposition']['classification'],image_classification=out[name]['at_evidence_time']['classification'])
 return out

def charts(rows,path):
 plt.rcParams.update({'font.size':8,'svg.fonttype':'none'})
 fig,axes=plt.subplots(3,2,figsize=(13,10),layout='constrained');fig.suptitle('SS from Kali 0 vs Swiss Lahiri • quarterly samples, 1800–2022',fontsize=14,fontweight='bold')
 keys=[('phase_residual_deg','Moon − Sun residual','degrees'),('moon_node_residual_deg','Moon − mean node residual','degrees'),
       ('latitude_residual_arcmin','Lunar latitude residual','arcminutes'),('node_residual_deg','Mean node residual','degrees'),
       ('moon_apsis_residual_deg','Lunar mandocca / mean apogee residual','degrees'),('sun_apsis_residual_deg','Solar mandocca / mean apogee residual','degrees')]
 x=[datetime.datetime.strptime(q['date'],'%Y-%m-%d') for q in rows]
 for ax,(key,title,unit) in zip(axes.flat,keys):
  for profile,color,label in [('baseline','#8c4d20','SS baseline'),('seeded','#006f87','Lahiri-at-Kali experiment')]:
   vals=[q[profile][key] for q in rows]; ys=[];prev=None
   for v in vals:
    if unit=='degrees' and prev is not None and abs(v-prev)>180:ys.append(float('nan'))
    else:ys.append(v)
    prev=v
   ax.plot(x,ys,lw=1,color=color,label=label)
  ax.axhline(0,color='#777',lw=.6);ax.set_title(title,loc='left',fontweight='bold');ax.set_ylabel(unit);ax.grid(alpha=.22)
  for year in (2018,2022):ax.axvline(datetime.datetime(year,1,1),color='#7d3f8c',alpha=.35,lw=.7)
 axes[0,0].legend(loc='best',fontsize=8)
 fig.text(.5,-.006,'Differences are model-to-model, not observations; SS plane and clock assumed compatible. Quarterly sampling can alias lunar variations.',ha='center',fontsize=8)
 fig.savefig(path,dpi=130,bbox_inches='tight');plt.close(fig)

def clock_chart(rows,path):
 x=[datetime.datetime.strptime(q['date'],'%Y-%m-%d') for q in rows]
 fig,axes=plt.subplots(2,2,figsize=(13,7),layout='constrained');fig.suptitle('Motion and clock diagnostics • quarterly samples, 1800–2022',fontsize=13,fontweight='bold')
 for ax,key,title in [(axes[0,0],'sun_rate_deg_per_day','Sun: source − Swiss true motion'),(axes[0,1],'moon_rate_deg_per_day','Moon: source − Swiss true motion')]:
  for profile,color,label in [('baseline','#8c4d20','SS baseline'),('seeded','#006f87','Lahiri-at-Kali experiment')]:
   ax.plot(x,[q[profile][key]-q['reference'][key] for q in rows],color=color,lw=.8,label=label)
  ax.set_title(title,loc='left');ax.set_ylabel('degrees/day');ax.axhline(0,color='#777',lw=.6);ax.grid(alpha=.2)
 axes[0,0].legend(fontsize=8)
 ax=axes[1,0]
 for profile,color,label in [('baseline','#8c4d20','SS baseline'),('seeded','#006f87','Lahiri-at-Kali experiment')]:ax.plot(x,[q[profile]['sun_longitude_residual_deg'] for q in rows],color=color,lw=.8,label=label)
 ax.set_title('Sun: absolute longitude residual (frame conditional)',loc='left');ax.set_ylabel('degrees');ax.axhline(0,color='#777',lw=.6);ax.grid(alpha=.2)
 ax=axes[1,1];ax.plot(x,[q['reference']['delta_t_seconds'] for q in rows],color='#6e4185',lw=1)
 ax.set_title('Swiss modeled TT − UT (not an SS clock)',loc='left');ax.set_ylabel('seconds');ax.grid(alpha=.2)
 fig.text(.5,-.006,'Source motion: central numerical difference; Swiss: reported speed. Quarterly sampling can alias short-period variation.',ha='center',fontsize=8)
 fig.savefig(path,dpi=130,bbox_inches='tight');plt.close(fig)

def run(log,csvfile,chartfile,clockchart):
 sw.set_ephe_path(os.environ.get('SS_SWISS_EPHE_PATH','/tmp/ss-swiss-eph'));sw.set_sid_mode(sw.SIDM_LAHIRI)
 with diag.json_log(log,detail=True):
  with diag.trace('lahiri.interval_audit',stage='quarterly_1800_2022_and_interventions'):
   seeded,anchor=m.initialize('UT');baseline=r.Core(W,manda_witness=W);rows=[]
   for year in range(1800,2023):
    for month in (1,4,7,10):
     jd=sw.julday(year,month,1,12);ref=reference(jd);a=sample(baseline,jd,ref);b=sample(seeded,jd,ref)
     row={'date':f'{year:04d}-{month:02d}-01','jd_ut':jd,'reference':ref,'baseline':a,'seeded':b};rows.append(row)
     diag.event('lahiri.interval.sample',logging.DEBUG,date=row['date'],jd_ut=jd,reference=ref,baseline=a,seeded=b)
   # Capture the actual held-out images, not nearest quarterly samples.
   images={}
   for label,jd in [('2018_ESA',sw.julday(2018,7,27,21+3/60)),('2022_NASA_USGS',sw.julday(2022,5,16,4+22/60+38/3600))]:
    ref=reference(jd);images[label]={'jd_ut':jd,'reference':ref,'baseline':sample(baseline,jd,ref),'seeded':sample(seeded,jd,ref),
      'interventions':interventions(anchor['inferred_epoch_offsets_deg'],jd,label)}
   # Source-only checkpoints across the period without local Swiss files.
   source_centuries=[]
   for year in range(-3000,1800,100):
    jd=sw.julday(year,1,1,12);at=Q(str(jd));p=seeded.reduced(at);sun=seeded.corrected(at,'Sun');moon=seeded.corrected(at,'Moon')
    source_centuries.append({'astronomical_year':year,'jd_nominal':jd,'sun_mean':p['Sun'],'moon_mean':p['Moon'],'sun_apsis':p['Sun.apsis'],
      'moon_apsis':p['Moon.apsis'],'node':p['Rahu'],'sun_true':sun['longitude_deg'],'moon_true':moon['longitude_deg'],
      'latitude_arcmin':iv.lunar_latitude_for_core(seeded,moon['longitude_deg'],p['Rahu'])})
   def flat(q):
    x={'date':q['date'],'jd_ut':q['jd_ut']}
    for group in ('reference','baseline','seeded'):
     for k,v in q[group].items():x[group+'_'+k]=round(v,8)
    return x
   with gzip.open(csvfile,'wt',newline='') as f:
    writer=csv.DictWriter(f,fieldnames=list(flat(rows[0])));writer.writeheader();writer.writerows(map(flat,rows))
   charts(rows,chartfile);clock_chart(rows,clockchart)
   summary={'range':'1800-01-01 to 2022-10-01, quarterly at 12:00 numeric UT','sample_count':len(rows),
    'source_only_century_samples':source_centuries,'images':images,'epoch_anchor':anchor,
    'local_swiss_file_coverage_limit':'Local Swiss planetary/lunar files supplied for approximately -3600 to -3001 and 1800 to 2399; no Swiss comparisons are computed between epoch vicinity and 1800.',
    'source_vs_swiss_parameters':'Geocentric apparent longitudes, analytical mean nodes/apsides, ecliptic latitude. Source mean apsides versus Swiss mean apogees are proxies.',
    'baseline_changed':False,'ss_constants_changed':False,
    'status':'INTERVAL_TRACE_COMPLETE_DISCREPANCY_UNRESOLVED',
    'limitations':['The quarterly series can alias lunar and node variation; do not infer instantaneous maxima, periodicity, or robust secular rates from it.',
    'Clock: numeric source epoch interpreted as UT and source modern JD treated UT-like; no independent SS-to-UT proof. TT-anchor alternative retained in earlier initialization report.',
    'Swiss Lahiri plane and SS physical ecliptic / mean apsides equivalence are unverified; absolute residuals are frame-conditional.',
    'True phase and Moon−node differences cancel a common zero rotation, not a physical plane mismatch.',
    'No Swiss comparisons are claimed between ancient anchor file and 1800; source-only century checkpoints are not observations.',
    'One-at-a-time offset restoration is a diagnostic relative to a chosen anchor, order-dependent and not an independently validated fix.',
    'Image window uses fixed source opposition diameters and local source speed, sampled node and latitude; not a contact/visibility certificate.',
    'Swiss output is a model reference; actual ESA and NASA images are independent event-state evidence.']}
   diag.event('lahiri.interval.summary',logging.INFO,sample_count=len(rows),status=summary['status']);return summary
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--log',required=True);p.add_argument('--csv-gz',required=True);p.add_argument('--chart',required=True);p.add_argument('--clock-chart',required=True);p.add_argument('--output',required=True);a=p.parse_args()
 d=run(a.log,a.csv_gz,a.chart,a.clock_chart);Path(a.output).write_text(json.dumps(d,indent=2)+'\n');print(json.dumps({'count':d['sample_count'],'images':d['images']},indent=2))
