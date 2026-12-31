#!/usr/bin/env python3
"""Compare independent eclipse astrometry and contact records with fixed SS and Swiss."""
import argparse, datetime, json, logging, os
from fractions import Fraction as Q
from pathlib import Path
import swisseph as sw
from ss_accuracy import diagnostics as diag, r94_workflows as r
from ss_recovered import ss_source_eclipse_rules as rules
from ss_recovered import ss_eclipse_pipeline_r93 as pipe
ROOT=Path(__file__).resolve().parents[1]
W='UNVE_R94_DECLARED'
RECORDS={'U1':'05:09:15','U2':'06:26:05','U3':'07:31:35','U4':'08:47:50'}

def julian(date,time):
    y,m,d=map(int,date.split('-'));h,mi,sec=map(float,time.split(':'))
    return sw.julday(y,m,d,h+mi/60+sec/3600)

def iso(jd):
    return (datetime.datetime(2000,1,1,12)+datetime.timedelta(days=float(jd)-2451545)).isoformat(timespec='seconds')+'Z'

def coord(flags,jd):
    p,returned=sw.calc_ut(jd,sw.MOON,flags)
    if not returned&sw.FLG_SWIEPH:raise ValueError('Swiss backend fallback rejected')
    return {'ra_hours':p[0]/15,'declination_deg':p[1], 'distance_km':p[2]*sw.AUNIT_TO_KM,'returned_flags':returned}

def run(log):
    sw.set_ephe_path(os.environ.get('SS_SWISS_EPHE_PATH','/tmp/ss-swiss-eph'))
    with diag.json_log(log,detail=True):
        with diag.trace('eclipse.independent_readings',stage='observed_2019_astrometry_2025_contacts'):
            # Zuluaga et al. appendix A: fitted geocentric centre, J2000.
            j19=julian('2019-01-21','04:41:38.09')
            measured={'ra_hours':8.16674,'declination_deg':20.43615,'distance_km':357046}
            flags=sw.FLG_SWIEPH|sw.FLG_EQUATORIAL|sw.FLG_J2000|sw.FLG_NONUT
            swiss=coord(flags,j19); geometric=coord(flags|sw.FLG_TRUEPOS,j19)
            diff={'ra_coordinate_arcsec':(swiss['ra_hours']-measured['ra_hours'])*15*3600,
                  'declination_arcsec':(swiss['declination_deg']-measured['declination_deg'])*3600,
                  'distance_km':swiss['distance_km']-measured['distance_km']}
            astro={'source':'https://doi.org/10.1093/mnras/stz3531',
              'paper':'Zuluaga et al., MNRAS 492, 1432–1449 (2020), appendix A',
              'time_ut':'2019-01-21T04:41:38.09','time_provenance':'MIDAS flash timing; paper quotes approximately 04:41:37–38 UTC',
              'observed_derived_moon_centre_j2000':measured,'swiss_j2000_apparent':swiss,
              'swiss_j2000_true_position':geometric,'swiss_minus_observed_derived':diff,
              'qualification':'Astrometric fit uses multiple observer images and star catalog calibration, not a raw lunar centre reading; paper does not supply a full covariance or explicit coordinate uncertainty for this fit. Paper reports approximate 200 km distance precision generically, not a complete event-specific bound. Frame/apparent-place conventions require further reconciliation. Swiss is an external modeled reference; its residual is not a goodness-of-fit test.'}
            diag.event('eclipse.independent_readings.astrometry',logging.INFO,**astro)
            j25=julian('2025-03-14','07:00:00')
            sess=r.Session(Q(str(j25))-2,Q(str(j25))+2,W,manda_witness=W)
            output=pipe.source_eclipse_pipeline(sess,None,kind='lunar')
            events=output['source_streams']['lunar']['events']
            if len(events)!=1:raise ValueError('Expected one source lunar eclipse in 2025 window')
            ev=events[0];c=ev['contacts']; fl,t=sw.lun_eclipse_when(j25-2,sw.FLG_SWIEPH)
            if not fl&sw.ECL_TOTAL or abs(t[0]-j25)>1:raise ValueError('Swiss 2025 total event absent')
            rows=[]
            for name,key,index in [('U1','external_first',2),('U2','internal_first',4),('U3','internal_last',5),('U4','external_last',3)]:
                obs=julian('2025-03-14',RECORDS[name]); src=c.get(key)
                row={'contact':name,'reported_observed_ut':RECORDS[name], 'swiss_ut':iso(t[index]),
                  'swiss_minus_reported_seconds':(t[index]-obs)*86400,
                  'source_ut_like':iso(float(src)) if src is not None else None,
                  'source_minus_reported_minutes':(float(src)-obs)*1440 if src is not None else None}
                rows.append(row)
            # Observed U2/U3 midpoint is a sampling convention, not a measured opposition.
            midpoint=(julian('2025-03-14',RECORDS['U2'])+julian('2025-03-14',RECORDS['U3']))/2
            tt=Q(str(midpoint));core=r.Core(W,manda_witness=W);state=core.reduced(tt)
            sun=core.corrected(tt,'Sun')['longitude_deg'];moon=core.corrected(tt,'Moon')['longitude_deg']
            reference=[]
            for body in (sw.SUN,sw.MOON,sw.MEAN_NODE):
                value,flag=sw.calc_ut(midpoint,body,sw.FLG_SWIEPH|sw.FLG_NONUT)
                if not flag&sw.FLG_SWIEPH:raise ValueError('Swiss backend fallback rejected')
                reference.append(value)
            wrap=lambda v:(v+180)%360-180
            phase=wrap((moon-sun)-(reference[1][0]-reference[0][0]))
            axis=wrap((state['Rahu']-sun)-(reference[2][0]-reference[0][0]))
            arc=wrap((moon-state['Rahu'])-(reference[1][0]-reference[2][0]))
            if abs(wrap(phase-axis-arc))>1e-8:raise ArithmeticError('phase/node identity failed')
            trace={'sample_jd_ut':midpoint,'sample_basis':'midpoint of two reported visual contacts, not measured opposition',
                'source_minus_swiss_phase_deg':phase,'source_minus_swiss_node_minus_sun_deg':axis,
                'source_minus_swiss_moon_minus_mean_node_deg':arc,
                'source_beta_arcmin':rules.lunar_latitude_for_core(core,moon,state['Rahu']),
                'swiss_ecliptic_latitude_arcmin':reference[1][1]*60,
                'qualification':'SS and Swiss ecliptic planes and source physical clock are not authenticated as equivalent; reference node is mean, not observed.'}
            diag.event('eclipse.independent_readings.phase_pata',logging.INFO,**trace)
            observed={'source':'https://alpo-astronomy.org/content/Eclipse/Reports/2026-08-28/ALPO_Lunar_Eclipse_Report_Robert_H_Hays_Jr_2025-03-14.pdf',
              'observer':'Robert H. Hays Jr., Worth, Illinois','date':'2025-03-14',
              'method':'telescope checked; methodology blank on submitted form',
              'time_standard':'UT as reported; realization and clock calibration unstated',
              'uncertainty':'not given for reported U1–U4, visual shadow edge, or clock',
              'source_classification':ev['classification'],'source_events':ev,'midpoint_phase_pata_trace':trace,
              'swiss_reference_classification':'total','contacts':rows,
              'qualification':'Observed contact times transcribed and visually checked from page 1. These are visual measurements without stated uncertainty; comparisons assume nominal SS JD is UT-like and compatible global geometry. No independent confidence interval implied.'}
            diag.event('eclipse.independent_readings.contacts',logging.INFO,source_classification=ev['classification'],contacts=rows)
            return {'lunar_astrometry_2019':astro,'visual_contacts_2025':observed,
              'constants_changed':False,'baseline_changed':False,
              'limitations':['Two independent observing datasets correspond to different eclipses; neither alone measures lunar node epoch or rate.',
              'J2000 astrometric measurement uses reference stars for plate calibration; no Vedic star identification or Vedic-to-Swiss star comparison is performed.',
              'SS source-to-equatorial J2000 reference plane and physical nominal-JD clock remain unauthenticated.',
              '2025 reported U1–U4 uncertainties and detailed clock methodology are not stated; second precision is not uncertainty.',
              'Computed Swiss contacts are model references, while observed-geometry reductions themselves rely on measurement models.',
              'SS labels the eclipse partial at syzygy and returns NO_SEED for U2/U3; the solver explicitly does not exclude a global inner contact. Missing outputs are not zero timing errors.']}
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--log',required=True);p.add_argument('--output',required=True);a=p.parse_args()
    d=run(a.log);Path(a.output).write_text(json.dumps(d,indent=2,default=str)+'\n');print(json.dumps(d,indent=2,default=str))
