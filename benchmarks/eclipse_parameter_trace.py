#!/usr/bin/env python3
"""Trace reference-selected eclipses without changing SS engine state.

Replacements are diagnostic evaluations of the existing latitude function,
not accepted source inputs or proposed adjustments. Two substitution orders
expose the interaction between longitude and node. Mean/manda decomposition
is an exact identity inside the selected source implementation.
"""
import argparse,csv,json,logging,math,statistics
from fractions import Fraction
from collections import defaultdict
from eclipse_drift_1500 import Swiss,wrap,swiss_position,ss,iv
LOG=logging.getLogger('ss.eclipse.parameter_trace')

def calc(sw,core,row,kind):
    t=float(row['swiss_opposition_jd' if kind=='lunar' else 'swiss_conjunction_jd']);q=Fraction(str(t));p=core.reduced(q)
    moon=core.corrected(q,'Moon');sun=core.corrected(q,'Sun');swmoon,swlat=swiss_position(sw,t,1);swnode=sw.calc(t,10)
    b=lambda m,n:float(iv.lunar_latitude_for_core(core,m,n))
    bss=b(moon['longitude_deg'],p['Rahu']);b_node=b(moon['longitude_deg'],swnode);b_moon=b(swmoon,p['Rahu']);b_both=b(swmoon,swnode)
    meanphase=wrap(p['Moon']-p['Sun']-(180 if kind=='lunar' else 0));mcorr=moon['manda_deg'];scorr=-sun['manda_deg'];source_phase=wrap(moon['longitude_deg']-sun['longitude_deg']-(180 if kind=='lunar' else 0))
    if abs(wrap(meanphase+mcorr+scorr-source_phase))>1e-8:raise ValueError('phase identity failed')
    if abs((bss-b_node)+(b_node-b_both)+(b_both-swlat*60)-(bss-swlat*60))>1e-8:raise ValueError('latitude identity failed')
    if abs(bss-float(row['ss_latitude_at_reference_opposition_arcmin' if kind=='lunar' else 'ss_latitude_at_reference_conjunction_arcmin']))>1e-7:raise ValueError('source state mismatch')
    a=dict(kind=kind,year=int(row['year']),month=int(row['month']),day=int(row['day']),reference_phase_jd=t,
      ss_moon_longitude=moon['longitude_deg'],swiss_moon_longitude=swmoon,ss_node=p['Rahu'],swiss_mean_node=swnode,
      mean_phase_deg=meanphase,lunar_manda_deg=mcorr,minus_solar_manda_deg=scorr,ss_phase_residual_deg=source_phase,
      ss_lat_arcmin=bss,swiss_lat_arcmin=swlat*60,lat_residual_arcmin=bss-swlat*60,
      node_first_term_arcmin=bss-b_node,longitude_second_term_arcmin=b_node-b_both,
      longitude_first_term_arcmin=bss-b_moon,node_second_term_arcmin=b_moon-b_both,
      remainder_arcmin=b_both-swlat*60,
      source_minus_swiss_node_deg=wrap(p['Rahu']-swnode),source_minus_swiss_mean_apogee_deg=wrap(p['Moon.apsis']-sw.calc(t,12)))
    LOG.debug('kind=%s year=%s jd=%.8f mean_phase=%+.5f moon_manda=%+.5f minus_sun_manda=%+.5f latitude=%+.4f nodefirst=%+.4f moonsecond=%+.4f remainder=%+.4f',kind,a['year'],t,meanphase,mcorr,scorr,a['lat_residual_arcmin'],a['node_first_term_arcmin'],a['longitude_second_term_arcmin'],a['remainder_arcmin'])
    return a

def run(library,ephe,lunar_csv,solar_csv,out_csv,out_json):
    sw=Swiss(library,ephe);core=ss.Core('UNVE_R94_DECLARED',manda_witness='UNVE_R94_DECLARED');rows=[]
    for kind,path in [('lunar',lunar_csv),('solar',solar_csv)]:
        with open(path,encoding='utf8',newline='') as f:
            for row in csv.DictReader(f):rows.append(calc(sw,core,row,kind))
    if not rows:raise ValueError('empty inputs')
    with open(out_csv,'w',encoding='utf8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
    stats=[]
    for kind in ('lunar','solar'):
      for lo,hi in ((1500,1599),(1600,1699),(1700,1799),(1800,1899),(1900,1999),(2000,2026)):
        a=[r for r in rows if r['kind']==kind and lo<=r['year']<=hi]
        if not a:raise ValueError('missing expected century')
        meanabs=lambda k:statistics.fmean(abs(x[k]) for x in a)
        stats.append({'kind':kind,'period':f'{lo}–{hi}','n':len(a), 'mean_abs_lat_residual_arcmin':meanabs('lat_residual_arcmin'),
          'mean_abs_node_first_arcmin':meanabs('node_first_term_arcmin'),'mean_abs_longitude_second_arcmin':meanabs('longitude_second_term_arcmin'),
          'mean_abs_longitude_first_arcmin':meanabs('longitude_first_term_arcmin'),'mean_abs_node_second_arcmin':meanabs('node_second_term_arcmin'),
          'mean_abs_remainder_arcmin':meanabs('remainder_arcmin'),'mean_node_deg':statistics.fmean(x['source_minus_swiss_node_deg'] for x in a),
          'mean_mandocca_deg':statistics.fmean(x['source_minus_swiss_mean_apogee_deg'] for x in a)})
    result={'event_count':len(rows),'summary':stats,'ss_constants_changed':False,'ss_initialized_from_swiss':False,
      'qualification':'Diagnostics at Swiss phase times only. Hypothetical substitutions are not SS predictions or observed inputs; order changes attribution. Remainder combines model amplitude, true-node effects, plane differences, and other effects. Means of absolute terms do not add. No physical causality or clock/frame equivalence established.'}
    with open(out_json,'w',encoding='utf8') as f:json.dump(result,f,indent=2,ensure_ascii=False)
    LOG.info('completed %d events',len(rows));return result

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--library',required=True);p.add_argument('--ephe-dir',required=True);p.add_argument('--lunar-csv',required=True);p.add_argument('--solar-csv',required=True);p.add_argument('--csv',required=True);p.add_argument('--json',required=True);p.add_argument('--log',required=True);p.add_argument('--debug',action='store_true');a=p.parse_args();logging.basicConfig(filename=a.log,filemode='x',level=logging.DEBUG if a.debug else logging.INFO,format='%(asctime)s %(levelname)s %(message)s');print(json.dumps(run(a.library,a.ephe_dir,a.lunar_csv,a.solar_csv,a.csv,a.json),ensure_ascii=False))
