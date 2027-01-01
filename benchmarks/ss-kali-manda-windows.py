#!/usr/bin/env python3
"""Sample source-vs-Swiss full moons across Kali 0–2026, no fitted inputs.

Requires Swiss Ephemeris 2.10.03 shared library and verified SWIEPH planetary
and lunar files. This is a model comparison, not a historical observation.
"""
import argparse
import csv
import ctypes
import hashlib
import json
import logging
import math
import statistics
from datetime import datetime
from fractions import Fraction
from pathlib import Path
from scipy.optimize import brentq
from ss_accuracy import r94_workflows as source
from ss_accuracy import observational_intersections as observed

FLAGS=2|64|65536  # SWIEPH, NONUT, SIDEREAL
LOG=logging.getLogger('ss.kali_manda_windows')

def wrap(x): return (x+180)%360-180

class Swiss:
    def __init__(self,library,ephe):
        self.lib=ctypes.CDLL(str(library))
        self.lib.swe_version.argtypes=[ctypes.c_char_p]
        b=ctypes.create_string_buffer(256);self.lib.swe_version(b)
        self.version=b.value.decode()
        if self.version!='2.10.03':raise ValueError('comparison requires Swiss version 2.10.03')
        self.lib.swe_set_ephe_path.argtypes=[ctypes.c_char_p]
        self.lib.swe_set_ephe_path(str(ephe).encode())
        self.lib.swe_set_sid_mode.argtypes=[ctypes.c_int,ctypes.c_double,ctypes.c_double]
        self.lib.swe_set_sid_mode(1,0.,0.)  # Lahiri
        self.lib.swe_calc_ut.argtypes=[ctypes.c_double,ctypes.c_int,ctypes.c_int,ctypes.POINTER(ctypes.c_double),ctypes.c_char_p]
        self.lib.swe_calc_ut.restype=ctypes.c_int
        self.lib.swe_julday.argtypes=[ctypes.c_int,ctypes.c_int,ctypes.c_int,ctypes.c_double,ctypes.c_int]
        self.lib.swe_julday.restype=ctypes.c_double
    def julday(self,y):return self.lib.swe_julday(y,1,1,0,1)
    def calc(self,t,body):
        out=(ctypes.c_double*6)();err=ctypes.create_string_buffer(256)
        flags=self.lib.swe_calc_ut(float(t),body,FLAGS,out,err)
        if flags<0 or not flags&2 or not flags&65536:raise RuntimeError('Swiss file-backed sidereal result unavailable: '+err.value.decode(errors='replace'))
        return out[0]
    def opposition(self,t):return wrap(self.calc(t,1)-self.calc(t,0)-180)

def mean_or_none(values):return statistics.fmean(values) if values else None

def run(library,ephe,output_csv):
    sw=Swiss(library,ephe);core=source.Core('UNVE_R94_DECLARED',manda_witness='UNVE_R94_DECLARED')
    # Kali 0 then six-year windows at century boundaries, plus 2020–2026.
    windows=[('KALI_0',float(source.EPOCH),float(source.EPOCH)+6*365.2425)]
    windows.extend((str(y),sw.julday(y),sw.julday(y+6)) for y in range(-3000,2001,100))
    windows.append(('2020',sw.julday(2020),sw.julday(2027)))
    summaries=[];all_rows=[]
    for label,lo,hi in windows:
        roots=[];t=lo;v=sw.opposition(t)
        while t<hi:
            nxt=min(t+2,hi);w=sw.opposition(nxt)
            if v<0<=w and w-v<120:
                root=brentq(sw.opposition,t,nxt,xtol=1e-9)
                def ss_phase(x):
                    q=Fraction(str(x));return wrap(core.corrected(q,'Moon')['longitude_deg']-core.corrected(q,'Sun')['longitude_deg']-180)
                a,b=root-3,root+3
                if not ss_phase(a)<0<ss_phase(b):raise ValueError('source opposition not bracketed near reference')
                ss_root=brentq(ss_phase,a,b,xtol=1e-9)
                q=Fraction(str(root));p=core.reduced(q);sm=core.corrected(q,'Moon');ss=core.corrected(q,'Sun')
                error=wrap(sm['longitude_deg']-ss['longitude_deg']-180)
                node=wrap(p['Rahu']-sw.calc(root,10));apsis=wrap(p['Moon.apsis']-sw.calc(root,12))
                item={'window':label,'swiss_opposition_jd_ut':root,'ss_opposition_jd_nominal':ss_root,
                      'ss_minus_swiss_minutes':(ss_root-root)*1440,
                      'source_phase_residual_deg':error,'source_lunar_anomaly_deg':wrap(p['Moon']-p['Moon.apsis'])%360,
                      'source_lunar_manda_deg':sm['manda_deg'],'source_solar_manda_deg':ss['manda_deg'],
                      'ss_minus_swiss_mean_node_deg':node,'ss_minus_swiss_mean_apogee_deg':apsis}
                roots.append(item);all_rows.append(item)
                LOG.debug('root window=%s jd=%.9f minutes=%+.5f anomaly=%.5f manda=%+.5f node=%+.5f apogee=%+.5f',label,root,item['ss_minus_swiss_minutes'],item['source_lunar_anomaly_deg'],sm['manda_deg'],node,apsis)
            t=nxt;v=w
        if len(roots)<40:raise ValueError('too few Swiss oppositions in window '+label)
        stats={}
        for lag in (1,6,13,14,15,28):
            pairs=list(zip(roots,roots[lag:]));x=[a['ss_minus_swiss_minutes'] for a,b in pairs];y=[b['ss_minus_swiss_minutes'] for a,b in pairs]
            if statistics.pstdev(x)==0 or statistics.pstdev(y)==0:raise ValueError('degenerate residuals')
            stats[str(lag)]={'pairs':len(pairs),'correlation':statistics.correlation(x,y),
                'mean_elapsed_days':mean_or_none([b['swiss_opposition_jd_ut']-a['swiss_opposition_jd_ut'] for a,b in pairs]),
                'mean_abs_difference_minutes':mean_or_none([abs(a-b) for a,b in zip(x,y)]),
                'mean_abs_anomaly_difference_deg':mean_or_none([abs(wrap(b['source_lunar_anomaly_deg']-a['source_lunar_anomaly_deg'])) for a,b in pairs])}
        summary={'window':label,'start_jd':lo,'end_jd':hi,'roots':len(roots),'lag':stats,
          'mean_residual_minutes':mean_or_none([x['ss_minus_swiss_minutes'] for x in roots]),
          'mean_node_residual_deg':mean_or_none([x['ss_minus_swiss_mean_node_deg'] for x in roots]),
          'mean_apogee_residual_deg':mean_or_none([x['ss_minus_swiss_mean_apogee_deg'] for x in roots])}
        summaries.append(summary);LOG.info('window=%s roots=%d lag14_r=%+.4f lag14_abs_min=%.2f',label,len(roots),stats['14']['correlation'],stats['14']['mean_abs_difference_minutes'])
    with open(output_csv,'w',newline='',encoding='utf8') as f:
        writer=csv.DictWriter(f,fieldnames=list(all_rows[0]));writer.writeheader();writer.writerows(all_rows)
    files={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(Path(ephe).glob('*.se1'))}
    syn=360/float(source.RATES['Moon']-source.RATES['Sun'])
    anom=360/float(source.RATES['Moon']-source.RATES['Moon.apsis'])
    now=sw.julday(2027);q=Fraction(str(now));p=core.reduced(q)
    sun=core.corrected(q,'Sun')['longitude_deg'];moon=core.corrected(q,'Moon')['longitude_deg']
    today={'time_ut':'2027-01-01T00:00:00','jd_ut':now,
      'ss_minus_swiss_phase_deg':wrap((moon-sun)-(sw.calc(now,1)-sw.calc(now,0))),
      'ss_minus_swiss_mean_node_deg':wrap(p['Rahu']-sw.calc(now,10)),
      'ss_minus_swiss_mean_apogee_deg':wrap(p['Moon.apsis']-sw.calc(now,12)),
      'qualification':'Same numerical UT-like axis and assumed common plane; no actual observation.'}
    obs_rows=[]
    for timestamp,label in [('2025-03-14T06:59:00','during observed 2025 totality'),
                            ('2026-08-28T04:00:00','approximate time of reported partial image')]:
        d=datetime.fromisoformat(timestamp);seconds=d.hour*3600+d.minute*60+d.second
        jd=Fraction(d.toordinal()*2+3442849,2)+Fraction(seconds,86400)
        sample=observed.lunar_shadow_series([str(jd)],source.AXIS,witness='RANGANATHA_RECURRENCE',manda_witness='UNVE_R94_DECLARED')['instants'][0]
        sample['jd_nominal_ut']=str(sample['jd_nominal_ut']);sample['time_ut_like']=timestamp;sample['observation_context']=label
        obs_rows.append(sample)
    roots=source.Session('2460747','2460750','UNVE_R94_DECLARED',manda_witness='UNVE_R94_DECLARED').events('FULL_MOON')['events']
    if len(roots)!=1:raise ValueError('2025 source opposition not uniquely resolved')
    window=source.lunar_window_audit(str(roots[0]['jd']),source.AXIS,
        latitude_witness='UNVE_R94_DECLARED',manda_witness='UNVE_R94_DECLARED')
    quadrant={str(a):core.manda_correction(a,0,'Moon') for a in (0,90,180,270)}
    return {'status':'COMPUTED_MODEL_COMPARISON','swiss_version':sw.version,'source_version':'R94_NOMINAL_JD / UNVE_R94_DECLARED',
      'source_epoch_jd':str(source.EPOCH),'reference_flags':FLAGS,'reference':'Swiss Lahiri geocentric apparent NONUT; file-backed Sun/Moon',
      'ss_seeded_with_swiss':False,'ss_constants_changed':False,'baseline_changed':False,
      'ephemeris_data_source':'aloistr/swisseph commit 7311318f62f59e7b91d2021415d80cbcd86579e0','file_sha256':files,
      'mean_synodic_days':syn,'mean_anomalistic_days':anom,'fourteen_minus_fifteen_cycle_minutes':(14*syn-15*anom)*1440,
      'windows':summaries,'total_oppositions':len(all_rows),'reference_at_2027_utc0':today,'observed_event_time_checks':obs_rows,
      'source_moon_manda_quadrants_deg':quadrant,'source_2025_sampled_shadow_window':window,
      'qualification':'Six-year windows per century, not continuous full-era coverage; 2020 through 2026 only. '
      'Swiss is a reference model, not an observation. Ancient time, physical plane, apsis/node equivalence are assumptions. '
      'Correlations use overlapping pairs and are descriptive, not significance or independent validation.'}

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--library',required=True);p.add_argument('--ephe-dir',required=True)
    p.add_argument('--output-csv',required=True);p.add_argument('--output-json',required=True);p.add_argument('--log',required=True)
    p.add_argument('--debug',action='store_true');a=p.parse_args()
    logging.basicConfig(filename=a.log,filemode='x',level=logging.DEBUG if a.debug else logging.INFO,format='%(asctime)s %(levelname)s %(message)s')
    result=run(a.library,a.ephe_dir,a.output_csv);Path(a.output_json).write_text(json.dumps(result,indent=2)+'\n',encoding='utf8')
    print(json.dumps({'status':result['status'],'windows':len(result['windows']),'oppositions':result['total_oppositions']}))
