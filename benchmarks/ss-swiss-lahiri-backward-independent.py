#!/usr/bin/env python3
"""Independent Swiss Lahiri backward samples vs unchanged SS forward path."""
import argparse,csv,datetime,hashlib,json,logging,math,os
from fractions import Fraction as Q
from pathlib import Path
from scipy.optimize import brentq
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import swisseph as sw
from ss_accuracy import diagnostics as diag,r94_workflows as r
from ss_recovered import ss_source_eclipse_rules as iv
W='UNVE_R94_DECLARED';F=sw.FLG_SWIEPH|sw.FLG_NONUT|sw.FLG_SPEED|sw.FLG_SIDEREAL

def wrap(x):return (x+180)%360-180

def get(jd,body):
 out,flags=sw.calc_ut(float(jd),body,F)
 if not flags&sw.FLG_SWIEPH or not flags&sw.FLG_SIDEREAL:raise RuntimeError(f'Swiss file-backed body unavailable at {float(jd)}')
 return out

def opposition(center):
 def f(t):return wrap(get(t,sw.MOON)[0]-get(t,sw.SUN)[0]-180)
 if f(center-1)*f(center+1)>=0:raise ValueError('Swiss opposition is not bracketed')
 return brentq(f,center-1,center+1,xtol=1e-9)

def sample(jd,label,year,core):
 sun,moon,node,apogee=[get(jd,b) for b in (sw.SUN,sw.MOON,sw.MEAN_NODE,sw.MEAN_APOG)]
 t=Q(str(jd));p=core.reduced(t);S=core.corrected(t,'Sun');M=core.corrected(t,'Moon');n=p['Rahu']
 sun_apogee_trop=sw.nod_aps_ut(float(jd),sw.SUN,F&~sw.FLG_SIDEREAL,sw.NODBIT_MEAN)[3][0]
 ref={'sun_true_deg':sun[0],'moon_true_deg':moon[0],'lunar_node_mean_deg':node[0],'moon_lat_arcmin':moon[1]*60,
  'lunar_apogee_mean_deg':apogee[0],'solar_apogee_mean_deg':(sun_apogee_trop-sw.get_ayanamsa_ut(float(jd)))%360,
  'moon_minus_sun_deg':wrap(moon[0]-sun[0]),'node_minus_sun_deg':wrap(node[0]-sun[0]),'moon_minus_node_deg':wrap(moon[0]-node[0]),
  'delta_t_model_seconds':sw.deltat(float(jd))*86400,'ayanamsa_deg':sw.get_ayanamsa_ut(float(jd))}
 src={'sun_true_deg':S['longitude_deg'],'moon_true_deg':M['longitude_deg'],'lunar_node_mean_deg':n,
  'moon_lat_arcmin':iv.lunar_latitude_for_core(core,M['longitude_deg'],n),'sun_mean_deg':p['Sun'],'moon_mean_deg':p['Moon'],
  'lunar_apogee_mean_deg':p['Moon.apsis'],'solar_apogee_mean_deg':p['Sun.apsis'],'sun_manda_deg':S['manda_deg'],'moon_manda_deg':M['manda_deg'],
  'moon_minus_sun_deg':wrap(M['longitude_deg']-S['longitude_deg']), 'node_minus_sun_deg':wrap(n-S['longitude_deg']),
  'moon_minus_node_deg':wrap(M['longitude_deg']-n)}
 keys=('sun_true_deg','moon_true_deg','lunar_node_mean_deg','lunar_apogee_mean_deg','solar_apogee_mean_deg','moon_minus_sun_deg','node_minus_sun_deg','moon_minus_node_deg')
 delta={k:wrap(src[k]-ref[k]) for k in keys};delta['moon_lat_arcmin']=src['moon_lat_arcmin']-ref['moon_lat_arcmin']
 if abs(wrap(delta['moon_minus_sun_deg']-delta['node_minus_sun_deg']-delta['moon_minus_node_deg']))>1e-8:raise ArithmeticError('relative-angle identity')
 out={'label':label,'astronomical_year':year,'jd_ut_like':float(jd),'swiss_lahiri':ref,'ss_forward':src,'ss_minus_swiss':delta}
 diag.event('swiss_lahiri.backward.sample',logging.INFO,**out);return out

def chart(rows,path):
 regular=[x for x in rows if x['label']=='century'];fig,axes=plt.subplots(2,2,figsize=(12,8),layout='constrained')
 fig.suptitle('Swiss Lahiri backward samples vs unchanged SS forward states',fontsize=14,fontweight='bold')
 for ax,key,title in [(axes[0,0],'moon_minus_sun_deg','Moon − Sun residual'),(axes[0,1],'moon_minus_node_deg','Moon − mean node residual'),(axes[1,0],'node_minus_sun_deg','Mean node − Sun residual')]:
  ax.scatter([x['astronomical_year'] for x in regular],[x['ss_minus_swiss'][key] for x in regular],s=18,color='#006f87',label='100-year samples')
  for label,marker,color in [('KALI','D','#ad6129'),('2018','x','#9a3074'),('2022','+','#202020')]:
   row=next(x for x in rows if x['label']==label);ax.scatter([row['astronomical_year']],[row['ss_minus_swiss'][key]],s=52,marker=marker,color=color,label=label)
  ax.axhline(0,color='#777',lw=.6);ax.grid(alpha=.25);ax.set_title(title,loc='left');ax.set_ylabel('degrees, wrapped')
 ax=axes[1,1];ax.scatter([x['astronomical_year'] for x in regular],[x['swiss_lahiri']['delta_t_model_seconds']/3600 for x in regular],s=18,color='#714485')
 ax.set_title('Swiss modeled TT − UT',loc='left');ax.set_ylabel('hours; model, not observed uncertainty');ax.grid(alpha=.25)
 for ax in axes.flat:ax.set_xlabel('Astronomical year (0 = 1 BCE)')
 axes[0,0].legend(fontsize=8,loc='best')
 fig.text(.5,-.004,'Discrete 100-year samples; phase cycles alias between points. SS time and physical-plane equivalence are unverified.',ha='center',fontsize=8)
 fig.savefig(path,dpi=135,bbox_inches='tight');plt.close(fig)

def run(log,csvpath,chartpath):
 ephe=os.environ.get('SS_SWISS_EPHE_PATH','/tmp/ss-swiss-eph');sw.set_ephe_path(ephe);sw.set_sid_mode(sw.SIDM_LAHIRI)
 core=r.Core(W,manda_witness=W)
 with diag.json_log(log,detail=True):
  with diag.trace('swiss_lahiri.backward',stage='independent_swiss_and_ss_paths'):
   # No Swiss position or inferred offset is ever passed to the source core.
   years=list(range(-3000,2001,100));points=[(f'{y:04d}',y,sw.julday(y,1,1,12,sw.GREG_CAL),'century') for y in years]
   e2018=opposition(sw.julday(2018,7,27,21+3/60));e2022=opposition(sw.julday(2022,5,16,4+22/60+38/3600))
   points += [('2018',2018,e2018,'2018'),('2022',2022,e2022,'2022'),('KALI',-3101,float(r.EPOCH),'KALI')]
   points.sort(key=lambda x:x[2],reverse=True)
   rows=[sample(j,label,year,core) for _,year,j,label in points]
   epoch=next(x for x in rows if x['label']=='KALI');closure={}
   for label in ('2018','2022'):
    end=next(x for x in rows if x['label']==label);check={}
    for k in ('sun_true_deg','moon_true_deg','lunar_node_mean_deg','moon_minus_sun_deg','node_minus_sun_deg','moon_minus_node_deg'):
     source_advance=wrap(end['ss_forward'][k]-epoch['ss_forward'][k]);swiss_advance=wrap(end['swiss_lahiri'][k]-epoch['swiss_lahiri'][k]);
     residual_change=wrap(end['ss_minus_swiss'][k]-epoch['ss_minus_swiss'][k]);err=wrap((source_advance-swiss_advance)-residual_change)
     if abs(err)>1e-8:raise ArithmeticError('backward/forward endpoint closure failed')
     check[k]={'source_forward_deg_modulo':source_advance,'swiss_forward_deg_modulo':swiss_advance,'residual_change_deg':residual_change,'closure_error_deg':err}
    closure[label]=check
   def flat(row):
    d={'label':row['label'],'astronomical_year':row['astronomical_year'],'jd_ut_like':row['jd_ut_like']}
    for group in ('swiss_lahiri','ss_forward','ss_minus_swiss'):
     for k,v in row[group].items():d[group+'_'+k]=round(v,8)
    return d
   with open(csvpath,'w',newline='') as f:
    writer=csv.DictWriter(f,fieldnames=list(flat(rows[0])));writer.writeheader();writer.writerows(map(flat,rows))
   chart(rows,chartpath)
   ephe_files={}
   for path in sorted(Path(ephe).glob('*.se1')):
    if path.name.startswith(('semo','sepl')):ephe_files[path.name]=hashlib.sha256(path.read_bytes()).hexdigest()
   return {'mode':'SWISS_LAHIRI_INDEPENDENT_BACKWARD_SS_ORIGINAL_FORWARD','rows':rows,'endpoint_modulo_closure':closure,
    'source_epoch_nominal_jd_exact':str(r.EPOCH),'source_parameters':'SS source mean phases at creation-derived Kali 0; UNVE_R94_DECLARED jyā for both manda and lunar latitude.',
    'swiss_version':sw.version,'swiss_data_repo':'https://github.com/aloistr/swisseph/tree/7311318f62f59e7b91d2021415d80cbcd86579e0/ephe',
    'ephemeris_file_sha256':ephe_files,'ss_constants_changed':False,'baseline_changed':False,'swiss_values_passed_to_ss':False,
    'limitations':['Swiss states are independently evaluated at the declared JDs, not numerical integration backward from an observation or measured ancient sky.',
     'Sampling every 100 years aliases lunar cycles; wrapped endpoint advances do not count revolutions or prove intermediate trajectories.',
     'SS nominal JD is assumed UT-like; ancient UT/TT and original historical epoch are not independently established.',
     'SS and Swiss mean node and ecliptic planes are not proven equivalent; relative angles remove a common longitude zero only, not plane differences.',
     'Swiss mean lunar node and apogee are analytic model points; a returned SWIEPH flag does not prove those points are file-backed.',
     'Observed eclipses have not been used to initialize either SS or Swiss; Swiss references are modeled opposition times rather than measured eclipse contacts.']}
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--log',required=True);p.add_argument('--csv',required=True);p.add_argument('--chart',required=True);p.add_argument('--output',required=True);a=p.parse_args()
 out=run(a.log,a.csv,a.chart);Path(a.output).write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({'samples':len(out['rows']),'endpoint_closure':out['endpoint_modulo_closure']},indent=2))
