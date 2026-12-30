#!/usr/bin/env python3
"""Compare SS geometry to NASA's documented shadow and phase conventions.

NASA reference arithmetic is evaluated separately and NEVER substituted into
SS constants, state, observers or the model. The continuous-manda comparison
is an existing numerical control, not a replacement SS formulation.
"""
import argparse
import importlib.util
import json
import logging
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('phase_trace',ROOT/'benchmarks/ss-nasa-phase-node-trace-2026.py')
phase=importlib.util.module_from_spec(spec);spec.loader.exec_module(phase)
node=phase.node
LOG=logging.getLogger('ss.audit.nasa_shadow_convention')


def nasa_reference_shadow(pm,sun_semidiameter,sun_parallax):
    """Reference only: NASA formula uses 1.01 Pm, atmosphere plus flattening."""
    if min(pm,sun_semidiameter,sun_parallax)<=0:raise ValueError('positive NASA reference angles required')
    spherical=pm-sun_semidiameter+sun_parallax
    effective=(1.01*pm)-sun_semidiameter+sun_parallax
    return {'spherical_no_enlargement_arcmin':spherical,
            'danjon_effective_arcmin':effective,
            'net_effective_enlargement_arcmin':effective-spherical}


def anchored_core(manda_witness):
    event=node.EVENTS['march'];state=node.reference_state(event)
    anchor={'jd_nominal_ut':str(node.nasa.julian(event['at'])),
            'moon_minus_sun_deg':state['elongation_deg'],
            'moon_latitude_arcmin':state['relative_latitude_arcmin'],
            'latitude_direction':state['node_branch'],
            'source':'NASA March predicted geocentric geometry; SS-plane approximation',
            'input_kind':'EPHEMERIS_REFERENCE'}
    initial=node.obs._initialize(anchor,'RANGANATHA_RECURRENCE',manda_witness=manda_witness)
    if initial['status']!='INITIALIZED':raise RuntimeError(str(initial))
    return node.obs._AnchoredCore('UNVE_R94_DECLARED',initial['moon_mean_phase_offset_deg'],
             initial['lunar_node_phase_offset_deg'],manda_witness=manda_witness)


def root_at(core,reference,kind):
    t=node.nasa.julian(reference)
    session=phase.r.Session(str(t-1),str(t+1),'UNVE_R94_DECLARED',manda_witness=core.manda_witness);session.core=core
    events=session.events(kind)['events']
    if len(events)!=1:raise RuntimeError('expected one phase near '+reference)
    return events[0]['jd']


def interpolation_compare(fixture):
    # Initialize both existing numerical paths at the same NASA reference
    # state; derive state offsets independently, never change source constants.
    smooth=anchored_core(None);jya=anchored_core('UNVE_R94_DECLARED');rows=[]
    for when,kind in fixture['phase_events']:
        t=node.nasa.julian(when);a=root_at(smooth,when,kind);b=root_at(jya,when,kind)
        row={'nasa_predicted_utc_minute':when+'Z','kind':kind,
             'continuous_source_nominal_ut':node.nasa.iso(a),'jya_source_nominal_ut':node.nasa.iso(b),
             'continuous_minus_nasa_minutes':float(a-t)*1440,'jya_minus_nasa_minutes':float(b-t)*1440,
             'jya_minus_continuous_minutes':float(b-a)*1440}
        LOG.info('phase %s kind=%s jya-minus-continuous=%+.4f min jya-minus-NASA=%+.3f min',when,kind,row['jya_minus_continuous_minutes'],row['jya_minus_nasa_minutes'])
        rows.append(row)
    return rows


def run():
    fixture=json.loads(phase.FIXTURE.read_text(encoding='utf8'))
    core=anchored_core('UNVE_R94_DECLARED');t=node.nasa.julian(node.EVENTS['march']['at'])
    p=node.nasa.point(core,t,'LUNAR')
    ss_umbra=p['source_umbra_diameter_arcmin']/2;ss_moon=p['source_moon_diameter_arcmin']/2
    # NASA's 2009 prediction chart, angular units converted from printed DMS.
    pm=57+18.7/60;sd=16+8/60;sp=8.9/60;printed_umbra=.6983*60;printed_moon=15+37/60
    ref=nasa_reference_shadow(pm,sd,sp);enlarge=ref['net_effective_enlargement_arcmin']
    approx_unenlarged=printed_umbra-enlarge
    ss_inner=ss_umbra-ss_moon;nasa_inner=printed_umbra-printed_moon
    components={'nasa_convention_net_vs_unit_parallax_arcmin':enlarge,
      'reference_unenlarged_approx_minus_ss_umbra_arcmin':approx_unenlarged-ss_umbra,
      'ss_moon_minus_nasa_moon_radius_arcmin':ss_moon-printed_moon}
    beta=abs(p['source_lunar_latitude_arcmin']);speed=(core.speed(t,'Moon')-core.speed(t,'Sun'))*60
    def duration(shadow,moon):return phase.contact.chord_duration(beta,shadow-moon,speed)
    chords={'all_ss':duration(ss_umbra,ss_moon),
            'nasa_moon_ss_shadow':duration(ss_umbra,printed_moon),
            'nasa_moon_approx_unenlarged_nasa_shadow':duration(approx_unenlarged,printed_moon),
            'nasa_moon_nasa_published_shadow':duration(printed_umbra,printed_moon)}
    rows=interpolation_compare(fixture)
    shadow={'nasa_figure_inputs_arcmin':{'moon_horizontal_parallax':pm,'sun_semidiameter':sd,'sun_horizontal_parallax':sp,'printed_umbra_radius':printed_umbra,'printed_moon_radius':printed_moon},
      'nasa_reference_formula':ref,'nasa_formula_minus_printed_umbra_arcmin':ref['danjon_effective_arcmin']-printed_umbra,
      'ss_source_umbra_radius_arcmin':ss_umbra,'ss_source_moon_radius_arcmin':ss_moon,
      'ss_inner_threshold_arcmin':ss_inner,'nasa_inner_threshold_arcmin':nasa_inner,
      'nasa_minus_ss_inner_threshold_arcmin':nasa_inner-ss_inner,'arithmetic_components_arcmin':components,
      'fixed_chord_sensitivity_minutes':chords,
      'qualification':'NASA 1.01 combines an empirical atmospheric enlargement with an oblateness term; unit-parallax reference is a comparison convention, not an SS correction. Printed/rounded input differences limit precision.'}
    LOG.info('March threshold NASA-minus-SS=%+.6f arcmin; reference enlargement=%+.6f; remainder=%+.6f; moon term=%+.6f',nasa_inner-ss_inner,enlarge,components['reference_unenlarged_approx_minus_ss_umbra_arcmin'],components['ss_moon_minus_nasa_moon_radius_arcmin'])
    return {'status':'REFERENCE_CONVENTION_IDENTIFIED_REMAINING_ERRORS_OPEN',
      'qualification':'NASA predictions, not observations; March reference-initialized SS state. No source constants, baseline, observer or external ephemeris changed.',
      'references':['https://eclipse.gsfc.nasa.gov/LEcat5/shadow.html','https://eclipse.gsfc.nasa.gov/LEplot/LEplot2001/LE2026Mar03T.pdf','https://vishvasa.github.io/jyotiSham/observation/history/hindu/sUrya-siddhAntaH/sarva-prastutiH/04/'],
      'march_shadow_threshold':shadow,'phase_numerical_control':rows,
      'limitations':['NASA atmospheric and oblateness effects are combined in the 1.01 coefficient; they are not separately measured by this comparison.',
        'The 2009 NASA figure is a prediction; rounded input values and the published radius are not an independent observational data set.',
        'Fixed-chord arithmetic changes reference inputs only for sensitivity; it is not a recalculation of the SS engine.',
        'Continuous and selected jyā manda paths differ numerically but share the same source parameters; agreement does not exclude other textual or physical differences.',
        'Frame and time conventions and the March NASA-state initialization remain limitations.']}

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--debug',action='store_true');args=p.parse_args()
    logging.basicConfig(level=logging.INFO if args.debug else logging.WARNING)
    print(json.dumps(run(),indent=2))
