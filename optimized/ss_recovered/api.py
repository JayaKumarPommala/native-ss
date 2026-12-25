"""Explicit recovered source profiles, isolated from the inverse/trajectory kernel.

Native time and output conventions are intentionally not translated between
profiles. The API dispatches directly in-process; there is no IPC or JSON round
trip between operators. Only the outer CLI serializes the response.
"""
from dataclasses import asdict, is_dataclass
import math
import numpy as np

UNVE = 'UNVE_CORE_R94'
MAX_DATES = 100_000


def _plain(value):
    if is_dataclass(value):
        return _plain(asdict(value))
    if isinstance(value, np.ndarray):
        return _plain(value.tolist())
    if isinstance(value, np.generic):
        return _plain(value.item())
    if isinstance(value, dict):
        return {k: _plain(v) for k, v in value.items()}
    if isinstance(value, (tuple, list)):
        return [_plain(v) for v in value]
    if isinstance(value, float) and not math.isfinite(value):
        raise ValueError('nonfinite source result')
    return value


def _finite_tree(value):
    if isinstance(value, float) and not math.isfinite(value):
        raise ValueError('nonfinite source input')
    if isinstance(value, dict):
        for v in value.values():
            _finite_tree(v)
    elif isinstance(value, (list, tuple)):
        for v in value:
            _finite_tree(v)


def _dates(args, key):
    if set(args) - {key, 'bodies', 'with_velocity'}:
        raise ValueError('unknown state argument')
    dates = args[key]
    if not isinstance(dates, list) or not 1 <= len(dates) <= MAX_DATES:
        raise ValueError('provide 1..100000 native dates as a list')
    if any(isinstance(v, bool) or not isinstance(v, (float, int)) for v in dates):
        raise ValueError('numeric native dates required')
    bodies = args.get('bodies')
    if bodies is not None and (not isinstance(bodies, list) or not bodies or
                               not all(isinstance(b, str) for b in bodies) or len(set(bodies)) != len(bodies)):
        raise ValueError('unique body names required')
    velocity = args.get('with_velocity', False)
    if not isinstance(velocity, bool):
        raise ValueError('with_velocity must be boolean')
    return dates, bodies, velocity


def _unve_state(args):
    from . import unve_native as u
    dates, bodies, velocity = _dates(args, 'julian_day')
    bodies = list(u.P) if bodies is None else bodies
    if not set(bodies) <= set(u.P):
        raise ValueError('R94 standalone native.py supports five named tara-grahas only')
    t = np.asarray(dates, dtype=float)
    states = {}
    for b in bodies:
        # Preserve the archived unwrapped return and expose normalized longitude explicitly.
        lon = u.position(t, b, table=True)
        states[b] = {'source_longitude_deg': lon, 'normalized_longitude_deg': lon % 360}
        if velocity:
            states[b]['numerical_speed_deg_day'] = u.speed(t, b, table=True)
            states[b]['traditional_speed_deg_day'] = u.traditional_speed(t, b, table=True)
    return {'time_basis': 'R94 native.py Julian day convention; epoch E='+str(u.E),
            'frame': 'archived source longitude', 'sine': 'R94 tabular witness',
            'julian_day': dates, 'states': states}


# Deliberate allow-list: no dynamic arbitrary function calls. Operations requiring
# Python callbacks or mixed modern/source data are not exposed through JSON.
UNVE_OPERATORS = {
    'solar_diameter': ('ss_source_eclipse_rules', 'solar_diameter'),
    'lunar_diameter': ('ss_source_eclipse_rules', 'lunar_diameter'),
    'corrected_diameter': ('ss_source_eclipse_rules', 'corrected_diameter'),
    'solar_on_lunar_orbit': ('ss_source_eclipse_rules', 'solar_on_lunar_orbit'),
    'lunar_angular_diameter': ('ss_source_eclipse_rules', 'lunar_angular_diameter'),
    'shadow_diameter': ('ss_source_eclipse_rules', 'shadow_diameter'),
    'nodal_phase': ('ss_source_eclipse_rules', 'nodal_phase'),
    'lunar_latitude': ('ss_source_eclipse_rules', 'lunar_latitude_arcmin'),
    'eclipse_magnitude': ('ss_source_eclipse_rules', 'magnitude'),
    'half_durations': ('ss_source_eclipse_rules', 'half_durations'),
    'valana': ('ss_source_eclipse_rules', 'valana'),
    'projection_scale': ('ss_source_eclipse_rules', 'projection_scale'),
    'projection_circles': ('ss_source_projection_rules', 'circles'),
    'contact_projection': ('ss_source_projection_rules', 'contact_projection'),
    'maximum_obscuration': ('ss_source_projection_rules', 'maximum_obscuration'),
    'projection': ('ss_source_projection_rules', 'projection'),
}


def run_source_request(req):
    from importlib import import_module
    if set(req) != {'mode', 'profile', 'operation', 'arguments'}:
        raise ValueError('source request requires exactly mode, profile, operation, arguments')
    if req['mode'] != 'source_procedure':
        raise ValueError('invalid source mode')
    profile, operation, args = req['profile'], req['operation'], req['arguments']
    if profile != UNVE or not isinstance(operation, str) or not isinstance(args, dict):
        raise ValueError('explicit supported profile, operation and argument object required')
    _finite_tree(args)
    if operation == 'state':
        result = _unve_state(args)
    elif profile == UNVE and operation in UNVE_OPERATORS:
        module, func = UNVE_OPERATORS[operation]
        result = getattr(import_module('.' + module, __package__), func)(**args)
    else:
        raise ValueError('operation not exposed by selected source profile')
    return {'status': 'SOURCE_PROFILE_RESULT', 'profile': profile, 'operation': operation,
            'qualification': 'Archived source arithmetic; not modern observational certification or the V4 inverse model.',
            'result': _plain(result)}
