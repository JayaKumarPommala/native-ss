#!/usr/bin/env python3
"""Audit SS 2026 phase root stages against Swiss without changing constants.

Swiss is a computed reference. R94's source axis remains nominal, not a
historically certified UT scale. No star identities or sites are used.
"""
import argparse
import json
import logging
from datetime import datetime, timedelta
from fractions import Fraction
from scipy.optimize import brentq
import swisseph as swe
from ss_accuracy import r94_workflows as r

LOG=logging.getLogger('ss.audit.phase_2026')

def wrap(x):return (x+180)%360-180

def stamp(j):
    y,m,d,h=swe.revjul(j)
    return (datetime(y,m,d)+timedelta(hours=h)).isoformat(timespec='seconds')+'Z'


def body(j,kind,flags,tt=False):
    result,used=(swe.calc(j,kind,flags) if tt else swe.calc_ut(j,kind,flags))
    if not used&swe.FLG_SWIEPH:
        LOG.error('Swiss backend fallback: body=%s jd=%.8f',kind,j)
        raise RuntimeError('Swiss ephemeris files required; fallback rejected')
    return result


def run(table,flags):
    session=r.Session('2461041.5','2461406.5',manda_witness=table)
    core=session.core;out=[]
    for kind in ('NEW_MOON','FULL_MOON'):
        target=0 if kind=='NEW_MOON' else 180
        for ev in session.events(kind)['events']:
            t=ev['jd'];j=float(t);p=core.reduced(t)
            sun=core.corrected(t,'Sun');moon=core.corrected(t,'Moon')
            mean=wrap(p['Moon']-p['Sun']-target)
            direct=wrap(moon['longitude_deg']-sun['longitude_deg']-target)
            def ref(x,tt=False):
                a=body(x,swe.SUN,flags,tt);b=body(x,swe.MOON,flags,tt)
                return wrap(b[0]-a[0]-target)
            def ss_direct(x):
                z=Fraction(str(x));a=core.corrected(z,'Sun')['longitude_deg'];b=core.corrected(z,'Moon')['longitude_deg']
                return wrap(b-a-target)
            q=brentq(ref,j-1,j+1,xtol=1e-9)
            tt=brentq(lambda x:ref(x,True),j-1,j+1,xtol=1e-9)
            control=brentq(ss_direct,j-.25,j+.25,xtol=1e-9)
            delta=(j-q)*1440
            LOG.debug('kind=%s jd=%.9f ss_swiss_minutes=%+.6f ss_control_seconds=%+.6f',kind,j,delta,(control-j)*86400)
            out.append(dict(kind=kind,ss_nominal_utc=stamp(j),swiss_ut=stamp(q),
                ss_minus_swiss_minutes=delta,elapsed_kali_civil_days=float(t-r.EPOCH),
                source_mean_sun_deg=p['Sun'],source_mean_moon_deg=p['Moon'],
                source_sun_apsis_deg=p['Sun.apsis'],source_moon_apsis_deg=p['Moon.apsis'],
                source_sun_manda_deg=sun['manda_deg'],source_moon_manda_deg=moon['manda_deg'],
                source_mean_phase_residual_deg=mean,source_true_phase_residual_arcsec=direct*3600,
                source_phase_identity_residual_arcsec=wrap(mean+moon['manda_deg']-sun['manda_deg']-direct)*3600,
                direct_longitude_root_minus_stream_seconds=(control-j)*86400,
                swiss_phase_at_ss_root_arcmin=ref(j)*60,
                swiss_tt_minus_ut_seconds=(tt-q)*86400,
                source_relative_speed_deg_day=core.speed(t,'Moon')-core.speed(t,'Sun')))
    out.sort(key=lambda x:x['ss_nominal_utc']);return out


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--ephe-path',required=True);parser.add_argument('--debug',action='store_true');args=parser.parse_args()
    logging.basicConfig(level=logging.DEBUG if args.debug else logging.WARNING)
    swe.set_ephe_path(args.ephe_path);flags=swe.FLG_SWIEPH|swe.FLG_TRUEPOS|swe.FLG_NONUT
    print(json.dumps(dict(status='DIAGNOSTIC_NOT_CERTIFICATION',
        provenance='Swiss true geocentric ecliptic positions, Swiss backend; same phase roots, no nutation. SS axis nominal.',
        qualification='Direct-root comparison is an implementation control, not independent historical validation. TT-UT is Swiss model, not a correction to SS.',
        runs={'continuous_baseline':run(None,flags),'tabular_manda':run('UNVE_R94_DECLARED',flags)}),indent=2))

if __name__=='__main__':main()
