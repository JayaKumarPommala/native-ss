#!/usr/bin/env python3
"""NASA catalogue U1/U4 inverse and later-event SS holdout; no ephemeris.

The NASA inputs are calculated predictions, not measured observations. The
midpoint/opposition and constant-speed assumptions are explicit. All four
latitude hemisphere and branch solutions remain in the output.
"""
import argparse
import importlib.util
import json
import logging
import math
from datetime import datetime
from fractions import Fraction
from pathlib import Path
from scipy.optimize import minimize_scalar
from ss_accuracy import observational_intersections as obs, r94_workflows as r
from ss_recovered.ss_geometry_disks import disks

LOG=logging.getLogger('ss.audit.nasa_inverse')
PATH=Path(__file__).resolve().parent/'ss-nasa-eclipses-2026.py'
spec=importlib.util.spec_from_file_location('ss_nasa_catalog_2026',PATH)
nasa=importlib.util.module_from_spec(spec);spec.loader.exec_module(nasa)
FIXTURES=json.loads(nasa.FIXTURES.read_text(encoding='utf8'))


def source_geometry(mid,witness):
    core=r.Core('UNVE_R94_DECLARED',manda_witness=witness)
    vs=core.speed(mid,'Sun');vm=core.speed(mid,'Moon')
    if not 0<vs<vm:raise ValueError('source motions must be positive and ordered')
    d=disks(vs/float(r.RATES['Sun']),vm/float(r.RATES['Moon']))
    return dict(moon_diameter_arcmin=d['moon_deg']*60,
                umbra_diameter_arcmin=d['umbra_deg']*60,
                relative_speed_arcmin_day=(vm-vs)*60)


def minimum_totality_clearance(core,root):
    """Sample ±4h and refine the best interior bracket, not a global proof."""
    center=float(root)
    def margin(offset):
        p=nasa.point(core,Fraction(str(center+offset)),'LUNAR')
        inner=(p['source_umbra_diameter_arcmin']-p['source_moon_diameter_arcmin'])/2
        return p['source_center_separation_arcmin']-inner
    grid=[i/288 for i in range(-48,49)]
    values=[margin(x) for x in grid];k=min(range(len(grid)),key=values.__getitem__)
    if k in (0,len(grid)-1):
        return dict(status='WINDOW_BOUNDARY',clearance_arcmin=values[k])
    optimum=minimize_scalar(margin,bounds=(grid[k-1],grid[k+1]),method='bounded',options={'xatol':1e-9})
    if not optimum.success:raise RuntimeError('totality clearance minimization failed')
    return dict(status='SAMPLED_LOCAL_MINIMUM',clearance_arcmin=optimum.fun,utc_nominal=nasa.iso(center+optimum.x),
                sample_interval_minutes=5,window_hours=8)


def contact_inverse(entry,witness):
    contacts=entry['nasa_umbral_contacts_ut']
    start=nasa.julian(contacts['U1']);end=nasa.julian(contacts['U4']);mid=(start+end)/2
    g=source_geometry(mid,witness);outer=(g['moon_diameter_arcmin']+g['umbra_diameter_arcmin'])/2
    inner=(g['umbra_diameter_arcmin']-g['moon_diameter_arcmin'])/2
    chord=g['relative_speed_arcmin_day']*float(mid-start)
    radicand=outer**2-chord**2
    if radicand<0:raise ValueError('NASA interval incompatible with this constant-speed source construction')
    beta=math.sqrt(radicand)
    total=inner>=0 and beta<=inner
    # Inversion uses only the U1/U4 times, not the NASA catalog classification
    # or U2/U3, so the latter remain comparison outputs, not initialization.
    inner_half=(math.sqrt(max(0,inner**2-beta**2))/g['relative_speed_arcmin_day']*1440) if total else None
    return start,end,mid,dict(id=entry['id'],nasa_outer_midpoint_ut=nasa.iso(mid),
        nasa_outer_duration_minutes=float(end-start)*1440,
        source_geometry=g,outer_radius_arcmin=outer,inner_radius_arcmin=inner,
        derived_absolute_latitude_arcmin=beta,constant_speed_approx_stage='TOTAL' if total else 'PARTIAL',
        constant_speed_approx_total_half_duration_minutes=inner_half,
        caveat='NASA predicted U1/U4 plus source size/speed; midpoint=opposition and linear path are assumptions. Hemisphere and nodal branch are unresolved.')


def run(entries,witness):
    march=next(x for x in entries if x['id']=='2026-03-03-lunar')
    august=next(x for x in entries if x['id']=='2026-08-28-lunar')
    first,last,mid,inv=contact_inverse(march,witness)
    _,_,aug_mid,aug_inv=contact_inverse(august,witness)
    g=inv['source_geometry'];cases=[]
    aug_time=nasa.julian(august['nasa_greatest_ut'])
    for hemisphere in ('NORTH','SOUTH'):
        for direction in ('ASCENDING','DESCENDING'):
            derived=obs.lunar_eclipse_anchor(str(first),str(mid),180,
                g['moon_diameter_arcmin'],g['umbra_diameter_arcmin'],g['relative_speed_arcmin_day'],
                latitude_hemisphere=hemisphere,latitude_direction=direction,
                source='NASA catalog predicted March U1/U4, midpoint/opposition approximation',
                input_kind='EPHEMERIS_REFERENCE',manda_witness=witness)
            if derived['status']!='DERIVED':raise RuntimeError('reference state incompatible with source rule')
            init=derived['initialization_check']
            core=obs._AnchoredCore('UNVE_R94_DECLARED',init['moon_mean_phase_offset_deg'],
                                   init['lunar_node_phase_offset_deg'],manda_witness=witness)
            def evaluate_window(at):
                session=r.Session(str(at-1),str(at+1),'UNVE_R94_DECLARED',manda_witness=witness)
                session.core=core
                event=session.events('FULL_MOON')['events']
                if len(event)!=1:raise RuntimeError('unexpected full moon root count')
                root=event[0]['jd']
                return dict(source_opposition_nominal_ut=nasa.iso(root),contacts=nasa.lunar_contacts(core,root),
                            totality_clearance=minimum_totality_clearance(core,root))
            march_window=evaluate_window(mid);august_window=evaluate_window(aug_mid)
            at_august=nasa.point(core,aug_time,'LUNAR')
            cases.append(dict(hemisphere=hemisphere,latitude_direction=direction,
                initialization_state_offsets_deg=dict(moon_mean=init['moon_mean_phase_offset_deg'],node=init['lunar_node_phase_offset_deg']),
                march_calibration_replay=march_window,august_reference_holdout=august_window,
                august_source_at_nasa_greatest=at_august))
            LOG.debug('witness=%s hemisphere=%s branch=%s August=%s inner_contacts=%d',witness or 'continuous',hemisphere,direction,at_august['source_planar_stage'],len(august_window['contacts']['inner_totality']))
    return dict(manda_witness=witness or 'CONTINUOUS_BASELINE',march_u1_u4_inversion=inv,
                august_u1_u4_posthoc_diagnostic=aug_inv,all_branch_solutions=cases)


def main():
    p=argparse.ArgumentParser();p.add_argument('--debug',action='store_true');args=p.parse_args()
    logging.basicConfig(level=logging.DEBUG if args.debug else logging.WARNING)
    print(json.dumps(dict(status='REFERENCE_INITIALIZATION_NOT_CERTIFICATION',
        nasa_reference=FIXTURES['source'],input_provenance='NASA calculated catalog predictions; not measured observations',
        limitations='Four branches retained. March timing used for initialization, so March is not an independent validation; August is a later catalog holdout. No observer locations, fitted SS constants, or external ephemeris.',
        runs=[run(FIXTURES['events'],None),run(FIXTURES['events'],'UNVE_R94_DECLARED')]),indent=2))
if __name__=='__main__':main()
