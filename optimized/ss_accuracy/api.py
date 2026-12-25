"""Additive source-accuracy endpoint. Default V4 and OPT-04 routes are unchanged."""
from functools import lru_cache
from fractions import Fraction
from dataclasses import is_dataclass, asdict
from importlib import import_module
import math
import numpy as np
from . import exact, source_rules, epoch_rules, planet_rules, r94_workflows, context_rules
from . import ss_only
from ss_recovered.api import ICRE, UNVE, _icre

EXACT_PROFILE='SS_EXACT_ARITHMETIC_V1'
# Only source-scoped methods with explicit data inputs. No modern proxy or
# callback injection via JSON; preserve the original statuses and qualifications.
ICRE_METHODS = {
 'source_declination','retrograde_commutation','source_latitude','ascensional_difference',
 'trepidation_branches','illuminated_width','orbit_from_revolutions','star_catalogue_28',
 'conjunction_roots','eclipse_screens','source_motion','mean_period','day_count_identity',
 'earth_circumference','shadow_from_altitude','source_planetary_conjunction',
 'source_planet_separation','orbit_yojanas','pitr_day','altitude','degrees_to_sign',
 'rohini_numerical_bheda','calendar_angular_primitives',
}
ICRE_FUNCTIONS = {
 'native_moon_rise_set_iteration':('ss_native_chapter_closure',True),
 'native_pata_ayana_candidates':('ss_native_chapter_closure',True),
 'native_pata_midpoint_scan':('ss_native_workflows',True),
 'native_asterism_conjunction_step':('ss_native_end_to_end',False),
 'native_pata_duration':('ss_native_end_to_end',False),
 'native_drikkarma':('ss_native_end_to_end',False),
 'native_asterism_heliacal_limit':('ss_native_procedures',False),
 'latitude_from_equinoctial_shadow':('ss_native_corpus_rules',False),
 'eclipsed_linear_arcmin':('ss_native_corpus_rules',False),
 'time_for_eclipse_grasa':('ss_native_corpus_rules',False),
 'eclipse_perceptible':('ss_native_corpus_rules',False),
 'nati':('ss_native_corpus_rules',False),
 'lambana':('ss_native_corpus_rules',False),
}
# E11/E14 require caller-supplied latitude functions; P08/P12/P13 need a
# complete corrected R94 core and observer, not a mixture with V4 or ICRE.
R94_BLOCKED={'SS-E11','SS-E14','SS-P08','SS-P12','SS-P13'}

@lru_cache(maxsize=1)
def _partial():
    from ss_recovered.icre_astro.ss_partial_completion import SSPartialCompletions
    return SSPartialCompletions(_icre())

def r94_registry():
    from ss_recovered import ss_source_eclipse_rules as e, ss_source_projection_rules as x, ss_source_parallax_rules as p
    return {**e.SOURCE_RULES,**x.SOURCE_RULES,**p.SOURCE_RULES}

def _plain(x):
    if isinstance(x,Fraction):return {'numerator':x.numerator,'denominator':x.denominator}
    if isinstance(x,np.generic):return _plain(x.item())
    if isinstance(x,np.ndarray):return _plain(x.tolist())
    if is_dataclass(x):return _plain(asdict(x))
    if isinstance(x,dict):return {k:_plain(v) for k,v in x.items()}
    if isinstance(x,(tuple,list)):return [_plain(v) for v in x]
    if isinstance(x,float) and not math.isfinite(x):raise ValueError('nonfinite output')
    return x

def _finite_inputs(value):
    if isinstance(value,float) and not math.isfinite(value):raise ValueError('nonfinite input')
    if isinstance(value,dict):
        for v in value.values():_finite_inputs(v)
    elif isinstance(value,list):
        for v in value:_finite_inputs(v)

def run_accuracy_request(req):
    if set(req)!={'mode','profile','operation','arguments'} or req['mode']!='source_accuracy':
        raise ValueError('explicit source accuracy request required')
    profile,op,args=req['profile'],req['operation'],req['arguments']
    if not isinstance(profile,str) or not isinstance(op,str) or not isinstance(args,dict):
        raise ValueError('profile, operation and argument object required')
    _finite_inputs(args)
    if profile==ss_only.PROFILE and op in ss_only.OPERATORS:
        ret=ss_only.OPERATORS[op](**args)
    elif profile==EXACT_PROFILE and op in exact.OPERATORS:
        ret=exact.OPERATORS[op](**args)
    elif profile==source_rules.PROFILE and op in source_rules.OPERATORS:
        ret=source_rules.OPERATORS[op](**args)
    elif profile==epoch_rules.PROFILE and op in {**epoch_rules.OPERATORS,**planet_rules.OPERATORS,**r94_workflows.OPERATORS,**context_rules.OPERATORS}:
        ret={**epoch_rules.OPERATORS,**planet_rules.OPERATORS,**r94_workflows.OPERATORS,**context_rules.OPERATORS}[op](**args)
    elif profile==ICRE and op in ICRE_METHODS:
        ret=getattr(_partial(),op)(**args)
    elif profile==ICRE and op in ICRE_FUNCTIONS:
        module,inject=ICRE_FUNCTIONS[op]
        fn=getattr(import_module('ss_recovered.icre_astro.'+module),op)
        ret=fn(*([_icre()] if inject else []),**args)
    elif profile==UNVE and op in r94_registry() and op not in R94_BLOCKED:
        ret=r94_registry()[op](**args)
    elif profile==UNVE and op=='scalar_parallax':
        from ss_recovered.classical_parallax import scalar_parallax
        ret=scalar_parallax(**args)
    else:raise ValueError('operation unavailable or requires a declared native dependency')
    return {'status':'SOURCE_ACCURACY_RESULT','profile':profile,'operation':op,
            'qualification':'Source-profile computation; not independently certified observational accuracy.',
            'result':_plain(ret)}
