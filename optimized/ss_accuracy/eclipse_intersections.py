"""Observer-free SS eclipse intersection and inverse diagnostics.

Uses the existing R94 phase model, SS I.68/II.57 lunar latitude, IV disk
rules and V.10 maximum relative parallax. Longitudes and latitudes are
the source's planar angular construction. A solar envelope is a necessary
instantaneous bound, not a proof of an intersection with Earth.
"""
import logging
import math
from fractions import Fraction
from scipy.optimize import minimize_scalar

from . import exact, r94_workflows, diagnostics as diag
from ss_recovered import ss_source_eclipse_rules as iv
from ss_recovered.ss_geometry_disks import disks

PROFILE = 'SS_ECLIPSE_INTERSECTIONS_V1'
LOG = logging.getLogger('ss.eclipse.intersections')
WITNESSES = {'GRETIL_NUMBER_WORDS': 'V4_DECLARED',
             'RANGANATHA_RECURRENCE': 'UNVE_R94_DECLARED'}


def _lunar_classification(latitude, moon_diameter, shadow_diameter):
    if not all(math.isfinite(x) for x in (latitude, moon_diameter, shadow_diameter)):
        raise ValueError('finite lunar intersection values required')
    if moon_diameter <= 0 or shadow_diameter <= 0:
        return 'NO_POSITIVE_UMBRA'
    b = abs(latitude)
    outer = (moon_diameter + shadow_diameter) / 2
    inner = abs(shadow_diameter - moon_diameter) / 2
    if b > outer:
        return 'NO_UMBRAL_OVERLAP_AT_OPPOSITION'
    if b == outer:
        return 'EXTERNAL_TANGENCY_AT_OPPOSITION'
    if shadow_diameter >= moon_diameter and b <= inner:
        return 'TOTAL_UMBRAL_OVERLAP_AT_OPPOSITION'
    return 'PARTIAL_OR_CONTAINED_OVERLAP_AT_OPPOSITION'


def _minimum_planar_separation(core, center, kind):
    """Sample a six-hour source-plane window, then refine its best bracket."""
    target = 0 if kind == 'SOLAR' else 180
    def components(offset):
        at = center + Fraction(str(offset))
        sun = core.corrected(at, 'Sun')['longitude_deg']
        moon = core.corrected(at, 'Moon')['longitude_deg']
        node = core.corrected(at, 'Rahu')['longitude_deg']
        dx = ((moon - sun - target + 180) % 360 - 180) * 60
        dy = iv.lunar_latitude_for_core(core, moon, node)
        return dx, dy
    def separation(offset):
        return math.hypot(*components(offset))
    grid = [i / 48 for i in range(-6, 7)]
    values = [separation(x) for x in grid]
    k = min(range(len(grid)), key=values.__getitem__)
    if k in (0, len(grid)-1):
        return dict(status='WINDOW_BOUNDARY', search_half_window_hours=3)
    best = minimize_scalar(separation, bounds=(grid[k-1], grid[k+1]),
                           method='bounded', options={'xatol': 1e-9})
    if not best.success:
        return dict(status='NUMERICAL_SEARCH_FAILED', search_half_window_hours=3)
    dx, dy = components(best.x)
    return dict(status='SAMPLED_LOCAL_MINIMUM', jd_nominal_ut=center + Fraction(str(best.x)),
                offset_minutes=best.x*1440, longitude_offset_arcmin=dx,
                latitude_offset_arcmin=dy, separation_arcmin=math.hypot(dx, dy),
                search_half_window_hours=3, sample_interval_minutes=30,
                qualification='Planar IV construction; sampled local minimum only, not global or visible contact.')


def _instant(core, event, kind, witness):
    t = event['jd']
    sun = core.corrected(t, 'Sun')['longitude_deg']
    moon = core.corrected(t, 'Moon')['longitude_deg']
    node = core.corrected(t, 'Rahu')['longitude_deg']
    latitude = iv.lunar_latitude_for_core(core, moon, node)
    sun_rate, moon_rate = (core.speed(t, b) for b in ('Sun', 'Moon'))
    if not 0 < sun_rate < moon_rate:
        raise ValueError('positive lunar and solar source motions required')
    d = disks(sun_rate / float(r94_workflows.RATES['Sun']),
              moon_rate / float(r94_workflows.RATES['Moon']))
    sun_disk = d['sun_deg'] * 60
    moon_disk = d['moon_deg'] * 60
    lunar_shadow = d['umbra_deg'] * 60
    target = 0 if kind == 'SOLAR' else 180
    phase_residual = (moon - sun - target + 180) % 360 - 180
    record = dict(kind=kind, jd_nominal_ut=t, witness=witness,
                  sun_longitude_deg=sun, moon_longitude_deg=moon,
                  lunar_node_deg=node, lunar_apogee_deg=core.corrected(t, 'Moon')['apsis_deg'],
                  phase_residual_deg=phase_residual,
                  lunar_latitude_arcmin=latitude,
                  minimum_center_separation=_minimum_planar_separation(core,t,kind),
                  node_argument_deg=(moon - node + 180) % 360 - 180,
                  solar_diameter_arcmin=sun_disk, lunar_diameter_arcmin=moon_disk,
                  observer_location_used=False)
    if kind == 'SOLAR':
        outer = (sun_disk + moon_disk) / 2
        maximum_parallax = float((r94_workflows.RATES['Moon'] - r94_workflows.RATES['Sun']) * 60 / 15)
        limit = outer + maximum_parallax
        argument = (moon-node) % 180
        nodal_distance = min(argument, 180-argument)
        if limit < 270:
            jya = Fraction(str(limit))*exact.RADIUS/270
            critical = float(exact.inverse_sine_jya(jya, WITNESSES[witness])['principal_arc_degrees'])
            increase = max(0., critical-nodal_distance)
        else:
            critical = None
            increase = None
        record.update(center_disk_clearance_arcmin=abs(latitude)-outer,
                      maximum_relative_parallax_arcmin=maximum_parallax,
                      possible_earth_envelope_clearance_arcmin=abs(latitude)-limit,
                      envelope_status=('EXCLUDED_AT_CONJUNCTION_BOUND' if abs(latitude)>limit
                                       else 'NOT_EXCLUDED_AT_CONJUNCTION_BOUND'),
                      minimum_node_distance_for_bound_deg=critical,
                      node_distance_increase_to_bound_deg=increase,
                      qualification='Instantaneous source-rule upper bound only; not global shadow intersection or visibility.')
    else:
        status = _lunar_classification(latitude, moon_disk, lunar_shadow)
        record.update(umbra_diameter_arcmin=lunar_shadow,
                      umbral_outer_clearance_arcmin=abs(latitude)-(moon_disk+lunar_shadow)/2,
                      intersection_status=status,
                      qualification='Earth-centered planar umbral overlap at longitude opposition; not contact or visibility certification.')
    diag.event('eclipse.intersection',logging.DEBUG,kind=kind,jd_nominal=str(t),witness=witness,
               sun_true_deg=sun,moon_true_deg=moon,lunar_node_deg=node,
               lunar_latitude_arcmin=latitude,phase_residual_deg=phase_residual,
               sun_rate_deg_day=sun_rate,moon_rate_deg_day=moon_rate,
               solar_diameter_arcmin=sun_disk,lunar_diameter_arcmin=moon_disk,
               umbra_diameter_arcmin=lunar_shadow,
               result=record.get('intersection_status',record.get('envelope_status')),
               minimum_status=record['minimum_center_separation']['status'])
    LOG.debug('intersection kind=%s jd=%s beta_arcmin=%.6f phase_residual_deg=%.12g',
              kind, t, latitude, phase_residual)
    return record


def eclipse_intersections(start, end, axis, *, witness='RANGANATHA_RECURRENCE', kind='BOTH', manda_witness=None):
    """Bracket source syzygies and report location-free angular intersections."""
    if axis != r94_workflows.AXIS:
        raise ValueError('explicit R94_NOMINAL_JD axis required')
    if witness not in WITNESSES or kind not in ('SOLAR', 'LUNAR', 'BOTH'):
        raise ValueError('supported witness and kind required')
    session = r94_workflows.Session(start, end, WITNESSES[witness], manda_witness=manda_witness)
    events = []
    kinds = ('SOLAR', 'LUNAR') if kind == 'BOTH' else (kind,)
    for typ in kinds:
        phase = session.events('NEW_MOON' if typ == 'SOLAR' else 'FULL_MOON')
        if phase['status'] != 'COMPUTED':
            return dict(status='UNKNOWN', reason=phase.get('reason'), events=[])
        events.extend(_instant(session.core, ev, typ, witness) for ev in phase['events'])
    events.sort(key=lambda row: row['jd_nominal_ut'], reverse=session.start > session.end)
    result = dict(status='COMPUTED', axis=axis, witness=witness, events=events,
                qualification='R94 continuous luminary positions with selected lunar jyā. No observer, fit or visibility claim.')
    if manda_witness is not None:
        result['manda_witness'] = manda_witness
        result['qualification'] = 'Selected tabular luminary manda and lunar jyā; no observer, fit or visibility claim.'
    return result
