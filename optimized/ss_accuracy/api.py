"""Additive source-accuracy endpoint. Default V4 and OPT-04 routes are unchanged."""
from fractions import Fraction
from dataclasses import is_dataclass, asdict
import math
import logging
from . import diagnostics as diag
import numpy as np
from . import exact, source_rules, epoch_rules, planet_rules, r94_workflows, context_rules
from . import ss_only, ss_v5, ss_v6, ss_v7, ss_v8, ss_v9, resolution, resolution17, resolution18, resolution20
from . import eclipse_intersections
from . import observational_intersections, observation_holdout, observation_frame_v2, measured_epoch
from . import lunar_off_syzygy
from ss_recovered.api import UNVE

EXACT_PROFILE='SS_EXACT_ARITHMETIC_V1'
# Only source-scoped methods with explicit data inputs. No modern proxy or
# callback injection via JSON; preserve the original statuses and qualifications.
# E11/E14 require caller-supplied latitude functions; P08/P12/P13 need a
# complete corrected R94 core and observer, not a mixture with V4.
R94_BLOCKED={'SS-E11','SS-E14','SS-P08','SS-P12','SS-P13'}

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
    if not diag.LOG.isEnabledFor(logging.INFO):
        return _dispatch(req)
    with diag.trace('request',stage='validation') as info:
        return _dispatch(req,info)

def _dispatch(req,info=None):
    if set(req)!={'mode','profile','operation','arguments'} or req['mode']!='source_accuracy':
        raise ValueError('explicit source accuracy request required')
    profile,op,args=req['profile'],req['operation'],req['arguments']
    if not isinstance(profile,str) or not isinstance(op,str) or not isinstance(args,dict):
        raise ValueError('profile, operation and argument object required')
    if info is not None:
        info.update(profile=profile[:80],operation=op[:80])
    _finite_inputs(args)
    if info is not None:
        info['stage']='dispatch'
    if profile == lunar_off_syzygy.PROFILE and op == 'lunar_off_syzygy_window':
        ret = lunar_off_syzygy.lunar_off_syzygy_window(**args)
    elif profile == measured_epoch.PROFILE and op == 'predict_from_measured_epoch':
        ret = measured_epoch.predict_from_measured_epoch(**args)
    elif profile == observation_frame_v2.PROFILE and op == 'predict_lunar_holdouts':
        ret = observation_frame_v2.predict_lunar_holdouts(**args)
    elif profile == observation_holdout.PROFILE and op == 'infer_branch_from_signed_crossing':
        ret = observation_holdout.infer_branch_from_signed_crossing(**args)
    elif profile == observation_holdout.PROFILE and op == 'predict_lunar_holdouts':
        ret = observation_holdout.predict_lunar_holdouts(**args)
    elif profile == observational_intersections.PROFILE and op == 'observed_eclipse_intersections':
        ret = observational_intersections.observed_eclipse_intersections(**args)
    elif profile == observational_intersections.PROFILE and op == 'lunar_eclipse_anchor':
        ret = observational_intersections.lunar_eclipse_anchor(**args)
    elif profile == observational_intersections.PROFILE and op == 'lunar_shadow_series':
        ret = observational_intersections.lunar_shadow_series(**args)
    elif profile == eclipse_intersections.PROFILE and op == 'eclipse_intersections':
        ret = eclipse_intersections.eclipse_intersections(**args)
    elif profile == "SS_PATA_INVERSE_V1" and op == "recover_pata":
        from .pata_inverse import recover_pata
        ret = recover_pata(**args)
    elif profile==resolution20.PROFILE and op in resolution20.OPERATORS:
        ret=resolution20.OPERATORS[op](**args)
    elif profile==resolution18.PROFILE and op in resolution18.OPERATORS:
        ret=resolution18.OPERATORS[op](**args)
    elif profile==resolution17.PROFILE and op in resolution17.OPERATORS:
        ret=resolution17.OPERATORS[op](**args)
    elif profile==resolution.PROFILE and op in resolution.OPERATORS:
        ret=resolution.OPERATORS[op](**args)
    elif profile==ss_v9.PROFILE and op in ss_v9.OPERATORS:
        ret=ss_v9.OPERATORS[op](**args)
    elif profile==ss_v8.PROFILE and op in ss_v8.OPERATORS:
        ret=ss_v8.OPERATORS[op](**args)
    elif profile==ss_v7.PROFILE and op in ss_v7.OPERATORS:
        ret=ss_v7.OPERATORS[op](**args)
    elif profile==ss_v6.PROFILE and op in ss_v6.OPERATORS:
        ret=ss_v6.OPERATORS[op](**args)
    elif profile==ss_v5.PROFILE and op in ss_v5.OPERATORS:
        ret=ss_v5.OPERATORS[op](**args)
    elif profile==ss_only.PROFILE and op in ss_only.OPERATORS:
        ret=ss_only.OPERATORS[op](**args)
    elif profile==EXACT_PROFILE and op in exact.OPERATORS:
        ret=exact.OPERATORS[op](**args)
    elif profile==source_rules.PROFILE and op in source_rules.OPERATORS:
        ret=source_rules.OPERATORS[op](**args)
    elif profile==epoch_rules.PROFILE and op in {**epoch_rules.OPERATORS,**planet_rules.OPERATORS,**r94_workflows.OPERATORS,**context_rules.OPERATORS}:
        ret={**epoch_rules.OPERATORS,**planet_rules.OPERATORS,**r94_workflows.OPERATORS,**context_rules.OPERATORS}[op](**args)
    elif profile==UNVE and op in r94_registry() and op not in R94_BLOCKED:
        ret=r94_registry()[op](**args)
    elif profile==UNVE and op=='scalar_parallax':
        from ss_recovered.classical_parallax import scalar_parallax
        ret=scalar_parallax(**args)
    else:raise ValueError('operation unavailable or requires a declared native dependency')
    if info is not None:
        info['stage']='serialization'
        if isinstance(ret,dict) and isinstance(ret.get('status'),str):
            info['result_status']=ret['status'][:80]
        if op not in ('engine_execute','chapter_execute','chapter_manifest'):
            info['markers']=list(diag.limit_paths(ret,ss_v9.LIMITS))
    envelope={'status':'SOURCE_ACCURACY_RESULT','profile':profile,'operation':op,
              'qualification':'Source-profile computation; not independently certified observational accuracy.',
              'result':_plain(ret)}
    if (profile==observation_holdout.PROFILE and op=='predict_lunar_holdouts') or (profile==observational_intersections.PROFILE and op in ('observed_eclipse_intersections','lunar_eclipse_anchor','lunar_shadow_series')):
        envelope['reference_frame_guard']='NOT_CHECKED_LEGACY_PROFILE_USE_SS_OBSERVATION_HOLDOUT_V2'
    return envelope

