"""Exercise every registered JSON operator, contract validation and archival parity."""
import argparse
from dataclasses import asdict, is_dataclass
import hashlib
import importlib
import importlib.util
import json
from pathlib import Path
import sys
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'optimized'))
from solver_v4 import run_request
from ss_recovered.api import ICRE, UNVE, ICRE_OPERATORS, UNVE_OPERATORS, _plain

def request(profile, operation, arguments):
    return dict(mode='source_procedure', profile=profile, operation=operation, arguments=arguments)

ICRE_CASES = {
    'verse_daily_motion': dict(body='SUN', ahargana=1800000),
    'local_rising_table': dict(equinoctial_shadow_angula=0),
    'local_ascendant': dict(equinoctial_shadow_angula=3,elapsed_prana_from_mesha_rise=1000),
    'meridian_lagna': dict(sun_longitude_deg=45,source_nata_prana=1000),
    'eclipse_projection': dict(eclipse_kind='LUNAR',eclipsed_diameter_angula=30,eclipsing_diameter_angula=44,source_valana_deg=10,source_latitude_angula=2,source_koti_angula=10),
    'heliacal_time_degrees': dict(source_sun_longitude_deg=45,corrected_planet_longitude_deg=35,source_horizon='EAST'),
    'armillary_day_circles': dict(ecliptic_longitudes_deg=[0,30,90,180,270]),
    'time_unit_chain': dict(prana=21600),
    'heliacal_days': dict(source_kalamsa_deg=5,required_kalamsa_deg=10,planet_true_motion_deg_day=2,sun_true_motion_deg_day=1,planet_sign_rising_prana=1670,sun_sign_rising_prana=1795),
    'lunar_horn_triangle': dict(equinoctial_shadow_angula=3,lunar_solar_declination_difference_sine=0.1,lunar_noon_hypotenuse_angula=13,source_lunar_deviation_sign=1),
    'shadow_circle_directions': dict(morning_tip_xy_angula=[-3,4],afternoon_tip_xy_angula=[3,4]),
    'declared_stellar_catalog': {},
    'observer_parallax': dict(sun_longitude_deg=0,ascendant_deg=0,meridian_ecliptic_deg=0,observer_latitude_deg=0,latitude_parallax_sign=1),
    'lanka_lagna': dict(elapsed_prana_from_mesha_rise=1670),
    'shadow_and_discs': dict(sun_true_motion=1,sun_mean_motion=1,moon_true_motion=13,moon_mean_motion=13),
    'gnomon_hypotenuse': dict(gnomon_angula=12,shadow_angula=5),
    'heliacal_visibility': dict(body='MARS',kala_degrees=20),
    'pata_source_predicate': dict(sun_longitude_deg=20,moon_longitude_deg=160,sun_declination_deg=10,moon_declination_deg=10,same_ayana=True),
    'traditional_star_dhruvaka': dict(nakshatra_index_zero_based=5,svabhoga_units=20),
    'source_orbit_dimension': dict(orbit_circumference_yojana=324000,earth_diameter_yojana=1600,earth_circumference_yojana=5026),
    'source_time_conversion': dict(nadi=60),
    'verse_true_daily_motion': dict(mean_motion_arcmin_day=60,mandocca_motion_arcmin_day=0,gata_sine=100,gamya_sine=200,manda_epicycle_degrees=12,manda_anomaly_degrees=135),
}
UNVE_CASES = {
    'solar_diameter':{}, 'lunar_diameter':{},
    'corrected_diameter':dict(mean_yojana=6500,true_rate=61,mean_rate=60),
    'solar_on_lunar_orbit':dict(corrected_sun_yojana=6500),
    'lunar_angular_diameter':dict(corrected_moon_yojana=480),
    'shadow_diameter':dict(corrected_sun_yojana=6500,moon_true_rate=13,moon_mean_rate=13),
    'nodal_phase':dict(sun_deg=10,moon_deg=190,node_deg=190,kind='lunar'),
    'lunar_latitude':dict(moon_deg=30,node_deg=5),
    'eclipse_magnitude':dict(eclipsed_arcmin=32,occulter_arcmin=80,latitude_arcmin=3),
    'half_durations':dict(eclipsed_arcmin=32,occulter_arcmin=80,latitude_arcmin=3,relative_arcmin_per_day=720),
    'valana':dict(observer_latitude_deg=20,hour_angle_deg=30,eclipsed_longitude_deg=45),
    'projection_scale':dict(daylight_duration=30,unnata=10,measures_arcmin=[32,80]),
    'projection_circles':dict(eclipsed_diameter_digits=30,eclipsing_diameter_digits=44),
    'contact_projection':dict(kind='lunar',stage='ingress',valana_digit=10,latitude_digits=5,eclipsed_diameter_digits=30,eclipsing_diameter_digits=44),
    'maximum_obscuration':dict(kind='lunar',valana_digit=10,latitude_digits=5,eclipsed_diameter_digits=30,eclipsing_diameter_digits=44),
    'projection':dict(kind='lunar',eclipsed_diameter_digits=30,eclipsing_diameter_digits=44,ingress=[5,5],middle=[10,3],egress=[15,5],collinear_fallback=True),
}
def evaluate(req):
    result = run_request(req)
    assert json.loads(json.dumps(result, allow_nan=False)) == result
    return result

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--recovered', type=Path)
    p.add_argument('--output',type=Path)
    args=p.parse_args()
    assert set(ICRE_CASES)==set(ICRE_OPERATORS)
    assert set(UNVE_CASES)==set(UNVE_OPERATORS)
    results={}
    for profile, cases in ((ICRE,ICRE_CASES),(UNVE,UNVE_CASES)):
        for operation, params in cases.items():
            try: results[profile+'/'+operation]=evaluate(request(profile,operation,params))['result']
            except Exception as e: raise RuntimeError(f'{profile}/{operation}') from e
    # Archive and source-contract facts, independent of dispatcher.
    assert results[UNVE+'/solar_diameter']==6500
    assert results[UNVE+'/lunar_diameter']==480
    assert results[UNVE+'/projection_circles']['valana_radius']==49
    assert results[ICRE+'/local_rising_table']['values']['total_sidereal_prana']==21600
    assert results[ICRE+'/observer_parallax']['values']['signed_lambana_ghatika']==0
    assert results[ICRE+'/gnomon_hypotenuse']['quantities']['hypotenuse_angula']==13
    rng=np.random.default_rng(20261225)
    days=[0.,-100000.,100000.,1880000.,*rng.uniform(-100000,2100000,252).tolist()]
    from ss_recovered import unve_native as vendor_u
    jd=[float(d+vendor_u.E) for d in days]
    for velocity in (False,True):
        ireq=request(ICRE,'state',dict(ahargana=days,with_velocity=velocity))
        ureq=request(UNVE,'state',dict(julian_day=jd,with_velocity=velocity))
        results[ICRE+f'/state/{velocity}']=evaluate(ireq)['result']
        results[UNVE+f'/state/{velocity}']=evaluate(ureq)['result']
    failures=[
        request('wrong','state',{}),
        request(ICRE,'state',dict(julian_day=[1.])),
        request(UNVE,'state',dict(julian_day=[1.],bodies=['Sun'])),
        request(ICRE,'state',dict(ahargana=[float('nan')])),
        request(ICRE,'state',dict(ahargana=[1.],bodies=['RAHU'])),
        request(ICRE,'__class__',{}),
        request(UNVE,'state',dict(julian_day=[1.],with_velocity='true')),
        request(ICRE,'state',dict(ahargana=[])),
        dict(request(ICRE,'state',dict(ahargana=[1.])), solver={'allow_constant_calibration':True}),
    ]
    for req in failures:
        try: evaluate(req)
        except (ValueError, KeyError, TypeError): pass
        else: raise AssertionError(req)
    source_checks=0
    if args.recovered:
        icre=args.recovered/'extracted/ICRE_SS_NATIVE_CHAPTER_CLOSURE_20261026/ICRE_SS_FROM_SCRATCH_V1_1'
        unve=args.recovered/'extracted/UNVE_CORE_R94'
        sys.path.insert(0,str(icre.resolve()))
        sys.path.insert(0,str(unve.resolve()))
        from icre_astro.surya_siddhanta import SuryaSiddhanta, BODIES
        from icre_jyotisha import load_profile
        original=SuryaSiddhanta(load_profile(), use_text_sine=True)
        spec=importlib.util.spec_from_file_location('archived_unve_native',unve/'ss_source/native.py')
        old_u=importlib.util.module_from_spec(spec);spec.loader.exec_module(old_u)
        for op,(module,func,inject) in ICRE_OPERATORS.items():
            fn=getattr(importlib.import_module('icre_astro.'+module),func)
            assert results[ICRE+'/'+op]==_plain(fn(*([original] if inject else []),**ICRE_CASES[op])),op
            source_checks+=1
        for op,(module,func) in UNVE_OPERATORS.items():
            fn=getattr(importlib.import_module(module),func)
            assert results[UNVE+'/'+op]==_plain(fn(**UNVE_CASES[op])),op
            source_checks+=1
        for velocity in (False,True):
            i=results[ICRE+f'/state/{velocity}']; u=results[UNVE+f'/state/{velocity}']
            for j,t in enumerate(days):
                for b in BODIES:
                    state=original.position(b,t,with_velocity=velocity).json()
                    if not velocity: state.update(true_motion_deg_day=None,motion=None)
                    assert i['states'][j][b]==state,(b,t)
                    source_checks+=1
            for b in old_u.P:
                state=u['states'][b]
                t=np.asarray(jd)
                a=old_u.position(t,b,True)
                assert np.array_equal(a,state['source_longitude_deg'])
                assert np.array_equal(a%360,state['normalized_longitude_deg'])
                source_checks+=len(jd)*2
                if velocity:
                    assert np.array_equal(old_u.speed(t,b,True),state['numerical_speed_deg_day'])
                    assert np.array_equal(old_u.traditional_speed(t,b,True),state['traditional_speed_deg_day'])
                    source_checks+=len(jd)*2
    summary={'operator_cases':len(ICRE_CASES)+len(UNVE_CASES),'state_dates_per_profile':len(days),
             'state_body_records':len(days)*12*2,'invalid_request_cases':len(failures),
             'independent_original_archive_comparisons':source_checks,
             'result_sha256':hashlib.sha256(json.dumps(results,sort_keys=True,allow_nan=False).encode()).hexdigest()}
    if args.output: args.output.write_text(json.dumps(summary,indent=2)+'\n')
    print(json.dumps(summary,indent=2))

if __name__=='__main__':main()
