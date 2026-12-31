#!/usr/bin/env python3
"""Compare two agency-published observed eclipse images to fixed SS and Swiss."""
import argparse,datetime,json,logging,os
from fractions import Fraction as Q
from pathlib import Path
import swisseph as s
from ss_accuracy import diagnostics as diag,r94_workflows as r
from ss_recovered import ss_source_eclipse_rules as iv
ROOT=Path(__file__).resolve().parents[1];W='UNVE_R94_DECLARED'
CASES=[{'id':'ESA_2018_MADRID','date':(2018,7,27),'utc_hour':21+3/60,
        'evidence':'ESA photograph during total eclipse; 23:03 CEST = 21:03 UTC, page does not state clock uncertainty',
        'source':'https://www.esa.int/ESA_Multimedia/Images/2018/07/Lunar_eclipse_27_July_2018'},
       {'id':'NASA_USGS_2022_LANDSAT','date':(2022,5,16),'utc_hour':4+22/60+38/3600,
        'evidence':'NASA research paper identifies a thermal image as full eclipse at 04:22:38 UTC; independent contact time not measured',
        'source':'https://ntrs.nasa.gov/api/citations/20230010150/downloads/montanaro_TIRS_eclipse_SPIE_12686.pdf'}]

def iso(j):return (datetime.datetime(2000,1,1,12)+datetime.timedelta(seconds=round((float(j)-2451545)*86400))).isoformat(timespec='seconds')

def run(log):
    s.set_ephe_path(os.environ.get('SS_SWISS_EPHE_PATH','/tmp/ss-swiss-eph')); rows=[]
    with diag.json_log(log,detail=True):
      with diag.trace('eclipse.agency_images',stage='model_window_vs_recorded_image'):
       for x in CASES:
        y,m,d=x['date'];j=s.julday(y,m,d,x['utc_hour']);session=r.Session(Q(str(j))-2,Q(str(j))+2,W,manda_witness=W)
        roots=session.events('FULL_MOON')['events']
        if len(roots)!=1:raise ValueError('expected one source opposition')
        root=roots[0]['jd'];data=r.lunar_window_audit(str(root),r.AXIS,latitude_witness=W,manda_witness=W,half_window_ghatika=15,sample_step_ghatika=1/24)
        window=data['window']; roots_inner=window['inner_totality_offsets_ghatika']
        inner_times=[root+Q(str(v))/60 for v in roots_inner]
        minimum=window['minimum']['separation_arcmin']; threshold=window['inner_threshold_arcmin']
        model_class='TOTAL' if threshold is not None and minimum<threshold else 'NO_TOTAL_FOUND_IN_BOUNDED_WINDOW'
        if len(inner_times)==2:source_total_at_sample=inner_times[0]<=Q(str(j))<=inner_times[1]
        elif len(inner_times)==0 and minimum>threshold:source_total_at_sample=False
        else:source_total_at_sample=None
        flag,t=s.lun_eclipse_when(j-2,s.FLG_SWIEPH)
        if not flag&s.ECL_TOTAL or abs(j-t[0])>2:raise ValueError('expected one Swiss total eclipse')
        row={'id':x['id'],'source':x['source'],'evidence':x['evidence'],'observed_image_utc':iso(j),
          'source_opposition_nominal_ut_like':iso(root),'source_bounded_classification':model_class,
          'source_minimum_arcmin':minimum,'source_inner_threshold_arcmin':threshold,
          'source_inner_margin_arcmin':minimum-threshold,
          'source_total_interval_ut_like':[iso(q) for q in inner_times],
          'source_total_at_image_under_clock_assumption':source_total_at_sample,
          'swiss_total_interval_ut':[iso(t[4]),iso(t[5])],
          'swiss_total_at_image':t[4]<=j<=t[5],
          'limitations':'Image label is observation context; exact contact times and clock uncertainty are not published. Source nominal clock and physical frame unverified. Search is bounded/sampled and not a global-exclusion proof.'}
        rows.append(row);diag.event('eclipse.agency_images.case',logging.INFO,**row)
    return {'cases':rows,'constants_changed':False,'baseline_changed':False,
       'limitations':['2018 photograph and 2022 thermal image are observed image states, not contact timings.','2018 CEST-to-UTC conversion assumes UTC+02:00; source page reports only a minute.',
        'Do not confuse satellite-acquisition timestamps or planned eclipse contacts with independently measured U1–U4.',
        'A lunar-surface or satellite observer has a different viewpoint; direct contact matching requires spacecraft/site geometry.',
        'SS numerical epoch/time is only UT-like; observational and model frames are not fully authenticated.']}
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--log',required=True);p.add_argument('--output',required=True);a=p.parse_args()
    d=run(a.log);Path(a.output).write_text(json.dumps(d,indent=2)+'\n');print(json.dumps(d,indent=2))
