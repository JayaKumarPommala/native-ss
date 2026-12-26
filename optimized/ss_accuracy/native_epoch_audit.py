"""SS I–II source audit; no calibration or alternative astronomical constants.

The literal numeric fixtures below are independent readings for validation,
not parameter inputs to the forward model. Published 1860 calculations
are worked arithmetic examples, not observed sky positions.
"""
from fractions import Fraction as Q
import argparse
import json
import logging

import numpy as np

from native_model import (D, REV, AC, NODE_KALPA, MEAN0, AP0, NODE0,
                          YUGA_YEARS, KALI_START_YEARS, KRTA_END_YEARS,
                          MP, SP, mean_exact, EPOCH)
from . import exact, epoch_rules, planet_rules, ss_only
from .birth_workflow import WitnessNative, TABLES
from .birth_calendar import label, REFERENCE_LONGITUDE_DEG
from .birth_time import EPOCH_Q
from .phase_clock import mean_hand, rotor

LOG=logging.getLogger('ss.native_epoch_audit')
# Source fixtures decoded from I.29–44, not a new model.
MAHAYUGA=4320000
SIDEREAL=1582237828
CIVIL=SIDEREAL-MAHAYUGA
SOURCE_REV={'Sun':4320000,'Moon':57753336,'Mars':2296832,'Mercury':4320000,
            'Venus':4320000,'Jupiter':364220,'Saturn':146568,'Rahu':-232238,
            'MercuryS':17937060,'VenusS':7022376,'MoonA':488203}
SOURCE_APSIS={'Sun':387,'Mars':204,'Mercury':368,'Jupiter':900,'Venus':535,'Saturn':39}
SOURCE_NODE={'Mars':214,'Mercury':488,'Jupiter':174,'Venus':903,'Saturn':662}
SOURCE_MP={'Sun':(Q(14),Q(41,3)),'Moon':(Q(32),Q(95,3)),'Mars':(75,72),
           'Mercury':(30,28),'Jupiter':(33,32),'Venus':(12,11),'Saturn':(49,48)}
SOURCE_SP={'Mars':(235,232),'Mercury':(133,132),'Jupiter':(70,72),'Venus':(262,260),'Saturn':(39,40)}
# Explicit mapping: Mercury/Venus published mean tables refer to their śīghrocca.
KEY={'Sun':'SUN','Moon':'MOON','Mars':'MARS','Jupiter':'JUPITER','Saturn':'SATURN',
     'Mercury':'MERCURY_MEAN','Venus':'VENUS_MEAN','MercuryS':'MERCURY_SIGHROCCA',
     'VenusS':'VENUS_SIGHROCCA','MoonA':'MOON_APOGEE','Rahu':'MOON_NODE'}
# I.22–24,45–47: independent elapsed solar year calculation.
KRTA=6*71*MAHAYUGA+7*1728000+27*MAHAYUGA+1728000-47400*360
KALI=KRTA+1296000+864000

# Burgess 1860, I.53 notes, uncorrected column only (sign, degree, minute, second).
MEAN_1860={'Sun':(8,17,48,7),'MercuryS':(4,15,13,8),'VenusS':(10,21,8,59),
           'Mars':(5,24,17,36),'Jupiter':(2,26,0,7),'Saturn':(3,20,11,12),
           'Moon':(11,15,23,24),'MoonA':(10,9,42,26),'Rahu':(9,24,26,4)}
# Burgess II.39 and II.43–45 notes, final nirayana values at Washington.
TRUE_1860={'Sun':(8,18,15,0),'Moon':(11,17,39,0),'Mercury':(7,24,51,0),
           'Venus':(9,14,35,0),'Mars':(6,18,45,0),'Jupiter':(3,4,11,0),
           'Saturn':(4,1,2,0)}
# First, second, third, fourth complete equations as printed, minutes of arc.
# The half corrections in the vector trace are multiplied by 2 for comparison.
STAGES_1860={'Mercury':(-1272,-127,-122,-1280),'Venus':(1567,22,23,1559),
             'Mars':(1861,-602,-570,2024),'Jupiter':(113,305,304,185),
             'Saturn':(220,380,393,257)}
STAGE_KEYS=('first_sighra','first_manda','third_manda','fourth_sighra')
MEAN_NATIVE_DAY=Q(1811945)
TRUE_NATIVE_DAY=MEAN_NATIVE_DAY+Q('0.42453') # printed I.67, not inferred UTC
LIMIT_DEG=1e-7

def dms(row):
    s,d,m,ss=row
    return 30*s+d+Q(m,60)+Q(ss,3600)

def delta(a,b):
    return (a-b+180)%360-180

def expected_phase(years, rev, per_kalpa=False, elapsed=Q(0)):
    mult=1000 if per_kalpa else 1
    return (Q(years*360*rev,mult*MAHAYUGA)+Q(elapsed)*Q(360*rev,mult*CIVIL))%360

def audit(witness='GRETIL_NUMBER_WORDS',native_days=()):
    if witness not in TABLES:raise ValueError('explicit source witness required')
    model=WitnessNative(witness,-1)
    checks=[]
    def check(name,ok,detail=None):
        row={'id':name,'passed':bool(ok)}
        if detail is not None:row['detail']=detail
        checks.append(row)
        if not ok:LOG.error('SOURCE_AUDIT_FAIL id=%s detail=%s',name,detail)
    check('mahayuga_years',YUGA_YEARS==exact.MY==MAHAYUGA)
    check('civil_days',D==exact.CIVIL==CIVIL)
    check('krta_creation_years',KRTA_END_YEARS==epoch_rules.KRTA_YEARS==KRTA)
    check('kali_creation_years',KALI_START_YEARS==epoch_rules.KALI_YEARS==KALI)
    check('birth_calendar_epoch_jdn',EPOCH==588466)
    check('reference_epoch_calendar',label(1811945,REFERENCE_LONGITUDE_DEG/360)['iso_astronomical']=='1860-01-01T00:00:00')
    # Compare both numeric paths against literal source readings.
    for body,rev in SOURCE_REV.items():
        check('revolution_'+body,REV[body]==exact.REV[KEY[body]]==rev)
    for body,rev in SOURCE_APSIS.items():
        check('apsis_revolution_'+body,AC[body]==exact.KALPA_REV[body.upper()+'_APSIS']==rev)
    for body,rev in SOURCE_NODE.items():
        check('node_revolution_'+body,NODE_KALPA[body]==-exact.KALPA_REV[body.upper()+'_NODE']==rev)
    for family,vector,scalar,source in [('manda',MP,planet_rules.MP,SOURCE_MP),('sighra',SP,planet_rules.SP,SOURCE_SP)]:
        for body,pair in source.items():
            check(f'{family}_endpoints_{body}',tuple(scalar[body.upper()])==tuple(pair) and
                  all(abs(float(a)-float(b))<1e-12 for a,b in zip(vector[body],pair)))
    anchors=[]
    for body,rev in SOURCE_REV.items():
        krta=expected_phase(KRTA,rev)
        kali=expected_phase(KALI,rev)
        ref_k=KEY[body]
        sourced=epoch_rules.epoch_anchors()
        check('krta_phase_'+body,krta==sourced['krta_phases_deg'][ref_k])
        check('kali_phase_'+body,kali==sourced['kali_phases_deg'][ref_k]==mean_hand(body).origin and
              float(kali)==MEAN0[body]==mean_exact(0,body))
        anchors.append({'body':body,'kind':'mean_or_auxiliary','revolutions':rev,'period':'MAHAYUGA',
                        'krta_deg':str(krta),'kali_deg':str(kali)})
    for name,values,sign,engine_origins,suffix in [('apsis',SOURCE_APSIS,1,AP0,'_APSIS'),('node',SOURCE_NODE,-1,NODE0,'_NODE')]:
        for body,val in values.items():
            rev=val*sign
            krta=expected_phase(KRTA,rev,True);kali=expected_phase(KALI,rev,True)
            key=body.upper()+suffix;sourced=epoch_rules.epoch_anchors()
            check('krta_'+name+'_'+body,krta==sourced['krta_phases_deg'][key])
            check('kali_'+name+'_'+body,kali==sourced['kali_phases_deg'][key]==rotor(rev,1000*D,True).origin and float(kali)==engine_origins[body])
            anchors.append({'body':body,'kind':name,'revolutions':rev,'period':'KALPA','krta_deg':str(krta),'kali_deg':str(kali)})
    # I.57–58 independent verbal epoch anchors.
    check('krta_mean_conjunction',all(expected_phase(KRTA,SOURCE_REV[b])==0 for b in SOURCE_REV if b not in ('MoonA','Rahu')))
    check('krta_moon_apsis_capricorn',expected_phase(KRTA,SOURCE_REV['MoonA'])==270)
    check('kali_moon_apsis_cancer',expected_phase(KALI,SOURCE_REV['MoonA'])==90)
    check('both_epochs_moon_node_libra',expected_phase(KRTA,SOURCE_REV['Rahu'])==expected_phase(KALI,SOURCE_REV['Rahu'])==180)
    check('kali_mean_conjunction',all(expected_phase(KALI,SOURCE_REV[b])==0 for b in SOURCE_REV if b not in ('MoonA','Rahu')))
    # I.53,54,67 signed fractions, large days, integer boundary and 1860.
    points=[Q(-1234567,10),Q(-1,2),Q(0),Q(1,4),Q(1),MEAN_NATIVE_DAY,TRUE_NATIVE_DAY]+[Q(x) for x in native_days]
    sample_rows=[]
    for t in points:
        ph=ss_only.phase_state(t)['phases_deg'];tf=float(t)
        for b,rev in SOURCE_REV.items():
            ex=expected_phase(KALI,rev,elapsed=t);true=ph[KEY[b]]
            v=float(model.mean(np.array([tf]),b)[0])
            f=mean_exact(t,b);mf=float(mean_hand(b).at(t)%360)
            err=max(abs(float(delta(v,float(ex)))),abs(float(delta(f,float(ex)))),abs(float(delta(mf,float(ex)))))
            check(f'phase_sample:{b}:{t}',ex==true and err<LIMIT_DEG)
        for name,values,sign,suffix in [('apsis',SOURCE_APSIS,1,'_APSIS'),('node',SOURCE_NODE,-1,'_NODE')]:
            for b,val in values.items():
                rev=sign*val;ex=expected_phase(KALI,rev,True,t);v=float((model.ap if name=='apsis' else model.mean_node)(np.array([tf]),b)[0])
                check(f'{name}_sample:{b}:{t}',ex==ph[b.upper()+suffix] and abs(float(delta(v,float(ex))))<LIMIT_DEG)
        # The exact source path and vector path are compared at the same
        # representable instant. The arbitrary rational t is only used for phase laws.
        trace=[]
        for b in SOURCE_MP:
            s=ss_only.planet_state(Q.from_float(tf),b.upper(),witness,motion_radius='TRIJYA')
            vv=float(model.graha(np.array([tf]),b)[0]);src=float(s['true_longitude_deg'])
            err=abs(float(delta(vv,src)));stages=s['stages']
            row={'body':b,'mean_deg':float(s['mean_state']['mean_longitude_deg']),
                 'apsis_deg':float(s['mean_state']['apsis_deg']),
                 'sighrocca_deg':None if s['mean_state']['sighrocca_deg'] is None else float(s['mean_state']['sighrocca_deg']),
                 'true_deg':src,'vector_true_deg':vv,'true_error_deg':err,'stage_equations_deg':{}}
            if b in SOURCE_SP:
                vector=model.planet_stages(np.array([tf]),b)
                for sk,vk,scale in zip(STAGE_KEYS,('half_shighra','half_manda','full_manda','full_shighra'),(2,2,1,1)):
                    sv=float(stages[sk]['equation_deg']);ve=float(vector[vk][0])*scale;de=abs(sv-ve)
                    row['stage_equations_deg'][sk]={'source':sv,'vector':ve,'abs_error':de}
                    check(f'stage:{b}:{sk}:{t}',de<LIMIT_DEG)
                for sk,vk in [('half_corrected_longitude_deg','intermediate'),('manda_corrected_longitude_deg','after_manda')]:
                    de=abs(float(delta(float(stages[sk]),float(vector[vk][0]))))
                    check(f'stage:{b}:{sk}:{t}',de<LIMIT_DEG)
            else:
                sv=float(stages['single_manda']['equation_deg'])
                ve=float(model.mcor(model.ap(np.array([tf]),b)-model.mean(np.array([tf]),b),b)[0])
                de=abs(sv-ve);row['stage_equations_deg']['single_manda']={'source':sv,'vector':ve,'abs_error':de}
                check(f'stage:{b}:single_manda:{t}',de<LIMIT_DEG)
            check(f'longitude:{b}:{t}',err<LIMIT_DEG)
            trace.append(row)
        sample_rows.append({'native_day_exact':str(t),'planet_traces':trace})
    # Published calculations are independent of the software. Their rounding
    # widths are comparison criteria, not changes to any astronomical constant.
    means=[]
    for b,worked in MEAN_1860.items():
        ref=dms(worked);value=expected_phase(KALI,SOURCE_REV[b],elapsed=MEAN_NATIVE_DAY)
        err=float(delta(value,ref)*3600)
        means.append({'body':b,'printed_deg':float(ref),'calculated_deg':float(value),'signed_error_arcsec':err})
        check('worked_1860_mean_'+b,abs(err)<2.)
    true=[];stages=[]
    for b,worked in TRUE_1860.items():
        s=ss_only.planet_state(TRUE_NATIVE_DAY,b.upper(),witness,motion_radius='TRIJYA')
        val=s['true_longitude_deg'];ref=dms(worked);err=float(delta(val,ref)*60)
        true.append({'body':b,'printed_deg':float(ref),'calculated_deg':float(val),'signed_error_arcmin':err})
        # Printed hand calculation only, not a sub-arcsecond ephemeris assertion.
        check('worked_1860_true_'+b,abs(err)<3.)
        if b in STAGES_1860:
            for key,printed in zip(STAGE_KEYS,STAGES_1860[b]):
                v=s['stages'][key]['equation_deg']*60
                stages.append({'body':b,'stage':key,'printed_arcmin':printed,'calculated_arcmin':float(v),
                               'signed_error_arcmin':float(v-printed)})
    # Avoid silently treating two calendar origins as identical.
    r94=epoch_rules.AXES['R94_NOMINAL_JD']
    passed=sum(x['passed'] for x in checks)
    LOG.info('SOURCE_AUDIT witness=%s passed=%d total=%d',witness,passed,len(checks))
    return {'profile':'SS_NATIVE_EPOCH_AUDIT_V1','witness':witness,'passed':passed,'checks':len(checks),'assertions':checks,
            'epoch':{'krta_years':KRTA,'kali_years':KALI,'krta_civil_days':str(Q(KRTA*CIVIL,MAHAYUGA)),
                     'kali_civil_days':str(Q(KALI*CIVIL,MAHAYUGA)),
                     'birth_epoch_jd_exact':str(EPOCH_Q),'r94_nominal_jd_exact':str(r94),
                     'calendar_axis_difference_seconds':float((EPOCH_Q-r94)*86400),
                     'qualification':'Separate declared calendar coordinates, not a correction to SS epoch constants.'},
            'anchors':anchors,'native_day_traces':sample_rows,
            'worked_1860':{'mean_native_day':str(MEAN_NATIVE_DAY),'true_native_day':str(TRUE_NATIVE_DAY),
                           'mean_error_max_arcsec':max(abs(x['signed_error_arcsec']) for x in means),
                           'true_error_max_arcmin':max(abs(x['signed_error_arcmin']) for x in true),
                           'mean_positions':means,'true_positions':true,'printed_stage_comparison':stages,
                           'qualification':'Uncorrected Burgess SS worked calculations only; printed arithmetic is rounded and has discrepancies. No modern ephemeris or bija used.'},
            'qualification':'Source arithmetic and source trace agreement, not independent physical observation or proof of a birth date.'}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--witness',choices=tuple(TABLES),default='GRETIL_NUMBER_WORDS')
    p.add_argument('--native-day',action='append',default=[],help='Exact signed integer/decimal/fraction, repeatable')
    p.add_argument('--output',required=True)
    ns=p.parse_args()
    logging.basicConfig(level=logging.INFO,format='%(levelname)s %(name)s %(message)s')
    report=audit(ns.witness,ns.native_day)
    with open(ns.output,'w',encoding='utf-8') as f:json.dump(report,f,indent=2,allow_nan=False)
    if report['passed']!=report['checks']:raise SystemExit(1)

if __name__=='__main__':main()
