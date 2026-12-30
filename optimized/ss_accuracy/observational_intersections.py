"""Source-rule intersections initialized from declared relative observations.

The input gives geocentric angular quantities in one common
ecliptic frame, not an observing site. The caller is responsible for their
provenance and conversion to that frame. The SS rates, disk constants and
maximum latitude remain unchanged. Inversion can fail when an observation
is outside the source rule or does not identify an orbital branch.
"""
import math
import logging
from fractions import Fraction

from scipy.optimize import brentq

from . import eclipse_intersections as intersections, exact, r94_workflows, diagnostics as diag
from ss_recovered import ss_source_eclipse_rules as iv
from ss_recovered.ss_geometry_disks import disks

PROFILE = 'SS_OBSERVED_INTERSECTIONS_V1'
LOG = logging.getLogger('ss.eclipse.observed_intersections')


def _wrap(x):
    return (x + 180) % 360 - 180


class _AnchoredCore(r94_workflows.Core):
    def __init__(self, witness, moon_offset, node_offset, *, manda_witness=None):
        super().__init__(witness, manda_witness=manda_witness)
        self.moon_offset = float(moon_offset)
        self.node_offset = float(node_offset)

    def reduced(self, t):
        phases = dict(super().reduced(t))
        phases['Moon'] = (phases['Moon'] + self.moon_offset) % 360
        phases['Rahu'] = (phases['Rahu'] + self.node_offset) % 360
        return phases

    def unwrapped_phase_local(self, t, ref):
        # Parent uses the unshifted linear phase plus corrected manda terms.
        return super().unwrapped_phase_local(t, ref) + self.moon_offset


def _initialize(anchor, witness, manda_witness=None):
    if manda_witness is not None and manda_witness not in exact.TABLES:
        raise ValueError('unknown manda jyā witness')
    required = {'jd_nominal_ut', 'moon_minus_sun_deg', 'moon_latitude_arcmin',
                'latitude_direction', 'source', 'input_kind'}
    if not isinstance(anchor, dict) or set(anchor) != required:
        raise ValueError('explicit observation time, relative elongation, latitude, direction and provenance required')
    if anchor['latitude_direction'] not in ('ASCENDING', 'DESCENDING'):
        raise ValueError('latitude_direction must identify the ascending or descending branch')
    if anchor['input_kind'] not in ('MEASURED', 'EPHEMERIS_REFERENCE', 'SYNTHETIC'):
        raise ValueError('input_kind must distinguish measurements, reference ephemerides and synthetic inputs')
    if not isinstance(anchor['source'], str) or not anchor['source'].strip():
        raise ValueError('nonempty observation source required')
    t = r94_workflows.rational(anchor['jd_nominal_ut'])
    if abs(t) > 10_000_000:
        raise ValueError('observation time outside supported nominal day window')
    try:
        if isinstance(anchor['moon_minus_sun_deg'], bool) or isinstance(anchor['moon_latitude_arcmin'], bool):
            raise ValueError('boolean is not an angular observation')
        phase = float(anchor['moon_minus_sun_deg'])
        beta = float(anchor['moon_latitude_arcmin'])
    except (ValueError, TypeError, OverflowError) as exc:
        raise ValueError('finite observation values required') from exc
    if not math.isfinite(phase) or not math.isfinite(beta) or abs(phase) > 180:
        raise ValueError('elongation must be in [-180,180] and values must be finite')
    if abs(beta) > 270:
        diag.event('eclipse.anchor.limit',logging.DEBUG,reason='latitude_exceeds_source_limit',latitude_arcmin=beta)
        LOG.debug('source latitude limit exceeded: latitude_arcmin=%.6f', beta)
        return dict(status='INCOMPATIBLE_OBSERVATION', reason='absolute latitude exceeds the SS 270 arcminute limit',
                    observed_latitude_arcmin=beta, allowed_maximum_arcmin=270)
    core = r94_workflows.Core(intersections.WITNESSES[witness], manda_witness=manda_witness)
    sun = core.corrected(t, 'Sun')['longitude_deg']
    moon_true = (sun + phase) % 360
    phases = core.reduced(t)
    apogee = phases['Moon.apsis']
    def residual(mean):
        return _wrap(mean + core.manda_correction(mean, apogee, 'Moon') - moon_true)
    mean_moon = brentq(residual, moon_true - 15, moon_true + 15, xtol=1e-11) % 360
    arc = float(exact.inverse_sine_jya(Fraction(str(beta))*exact.RADIUS/270,
                                       intersections.WITNESSES[witness])['principal_arc_degrees'])
    argument = arc if anchor['latitude_direction'] == 'ASCENDING' else 180 - arc
    node = (moon_true - argument) % 360
    moon_offset = _wrap(mean_moon - phases['Moon'])
    node_offset = _wrap(node - phases['Rahu'])
    LOG.debug('initialized source phases: jd=%s moon_offset_deg=%.9f node_offset_deg=%.9f',
              t, moon_offset, node_offset)
    diag.event('eclipse.anchor.initialized',logging.DEBUG,jd_nominal=str(t),input_kind=anchor['input_kind'],
               longitude_difference_deg=phase,latitude_arcmin=beta,branch=anchor['latitude_direction'],
               moon_mean_offset_deg=moon_offset,node_offset_deg=node_offset,witness=witness,
               manda_witness=manda_witness or 'CONTINUOUS_BASELINE')
    return dict(status='INITIALIZED', moon_mean_phase_offset_deg=moon_offset,
                lunar_node_phase_offset_deg=node_offset, source=anchor['source'],
                input_kind=anchor['input_kind'], anchor_jd_nominal_ut=t,
                input_moon_minus_sun_deg=phase, input_moon_latitude_arcmin=beta,
                source_sun_longitude_deg=sun, derived_moon_longitude_deg=moon_true,
                derived_lunar_node_deg=node, source_apogee_deg=apogee,
                latitude_branch=anchor['latitude_direction'],
                qualification='State initialization only; offsets are derived from input and are not SS revolution constants.')


def lunar_eclipse_anchor(first_contact_jd, middle_jd, moon_minus_sun_deg,
                         moon_diameter_arcmin, umbra_diameter_arcmin,
                         relative_speed_arcmin_day, *, latitude_hemisphere,
                         latitude_direction, source, input_kind,
                         witness='RANGANATHA_RECURRENCE', manda_witness=None):
    """Invert SS IV.12–13 with a supplied umbral contact and half-duration.

    Source-plane, constant-radius/relative-speed approximation. The supplied
    middle, relative longitude and latitude branch must describe a coherent
    event. This is not an inference of an observer location or uncertainty.
    """
    first = r94_workflows.rational(first_contact_jd)
    mid = r94_workflows.rational(middle_jd)
    if not 0 < mid-first <= 1:
        raise ValueError('first contact must precede middle by at most one day')
    values = (moon_diameter_arcmin, umbra_diameter_arcmin, relative_speed_arcmin_day)
    if any(isinstance(v, bool) for v in values):
        raise ValueError('positive finite eclipse measurements required')
    moon, umbra, speed = map(float, values)
    if not all(math.isfinite(v) and v > 0 for v in (moon, umbra, speed)):
        raise ValueError('positive finite eclipse measurements required')
    if latitude_hemisphere not in ('NORTH', 'SOUTH'):
        raise ValueError('lunar latitude hemisphere must be NORTH or SOUTH')
    half_sum = (moon + umbra) / 2
    longitudinal_distance = speed * float(mid-first)
    radicand = half_sum**2 - longitudinal_distance**2
    if radicand < 0:
        LOG.debug('incompatible eclipse contacts: radicand_arcmin_squared=%.9f', radicand)
        return dict(status='INCOMPATIBLE_CONTACTS', radicand_arcmin_squared=radicand,
                    reason='contact distance exceeds the supplied disk-radius sum')
    beta = math.sqrt(radicand) * (1 if latitude_hemisphere == 'NORTH' else -1)
    anchor = dict(jd_nominal_ut=str(mid), moon_minus_sun_deg=moon_minus_sun_deg,
                  moon_latitude_arcmin=beta, latitude_direction=latitude_direction,
                  source=source, input_kind=input_kind)
    # Reuse all provenance, branch and latitude-limit checks, without applying
    # the resulting state or modifying the source rates.
    if witness not in intersections.WITNESSES:
        raise ValueError('supported witness required')
    initialization = _initialize(anchor, witness, manda_witness)
    result = dict(status='DERIVED' if initialization['status'] == 'INITIALIZED' else initialization['status'],
                anchor=anchor, initialization_check=initialization,
                half_duration_days=mid-first, half_sum_arcmin=half_sum,
                longitudinal_distance_arcmin=longitudinal_distance,
                witness=witness,
                source_rule='SS IV.12–13 inverted',
                qualification='Derived from supplied inputs; contact timing, disk scale and branch uncertainty remain external.')
    if manda_witness is not None:
        result['manda_witness'] = manda_witness
    return result


def observed_eclipse_intersections(start, end, axis, *, anchor,
                                   witness='RANGANATHA_RECURRENCE', kind='BOTH', manda_witness=None):
    """Initialize relative phases at an observation and propagate fixed SS rates."""
    if axis != r94_workflows.AXIS:
        raise ValueError('explicit R94_NOMINAL_JD axis required')
    if witness not in intersections.WITNESSES or kind not in ('SOLAR', 'LUNAR', 'BOTH'):
        raise ValueError('supported witness and kind required')
    initialization = _initialize(anchor, witness, manda_witness)
    if initialization['status'] != 'INITIALIZED':
        return dict(status='INCOMPATIBLE_OBSERVATION', initialization=initialization, events=[])
    session = r94_workflows.Session(start, end, intersections.WITNESSES[witness], manda_witness=manda_witness)
    session.core = _AnchoredCore(intersections.WITNESSES[witness],
                                 initialization['moon_mean_phase_offset_deg'],
                                 initialization['lunar_node_phase_offset_deg'], manda_witness=manda_witness)
    events = []
    for typ in (('SOLAR', 'LUNAR') if kind == 'BOTH' else (kind,)):
        phases = session.events('NEW_MOON' if typ == 'SOLAR' else 'FULL_MOON')
        if phases['status'] != 'COMPUTED':
            return dict(status='UNKNOWN', initialization=initialization, reason=phases.get('reason'), events=[])
        events.extend(intersections._instant(session.core, ev, typ, witness) for ev in phases['events'])
    events.sort(key=lambda row: row['jd_nominal_ut'], reverse=session.start > session.end)
    when = initialization['anchor_jd_nominal_ut']
    relation = ('BEFORE_OR_AT_WINDOW_START' if when <= session.lo else
                'AFTER_OR_AT_WINDOW_END' if when >= session.hi else 'INSIDE_WINDOW')
    result = dict(status='COMPUTED', axis=axis, witness=witness, initialization=initialization,
                anchor_window_relation=relation,
                events=events, qualification='Initialized from declared relative inputs; no observer site or rate change. Holdout validation is separate.')
    if manda_witness is not None:
        result['manda_witness'] = manda_witness
    return result


def lunar_shadow_series(instants, axis, *, anchor=None, witness='RANGANATHA_RECURRENCE', manda_witness=None):
    """Planar Earth-shadow/Moon intersections at explicitly supplied instants.

    Evaluates the SS IV source model at each given instant, using both
    longitude offset from opposition and lunar latitude. Does not assert
    optical visibility, contact timing, a measurement or a specific site.
    """
    if axis != r94_workflows.AXIS or witness not in intersections.WITNESSES:
        raise ValueError('explicit R94 axis and supported witness required')
    if not isinstance(instants, list) or not 1 <= len(instants) <= 10000:
        raise ValueError('one to 10000 explicit nominal instants required')
    times = [r94_workflows.rational(value) for value in instants]
    if any(abs(t)>10_000_000 for t in times):
        raise ValueError('instant outside supported nominal day window')
    initialization = None
    if anchor is None:
        core = r94_workflows.Core(intersections.WITNESSES[witness], manda_witness=manda_witness)
    else:
        initialization = _initialize(anchor, witness, manda_witness)
        if initialization['status'] != 'INITIALIZED':
            return dict(status='INCOMPATIBLE_OBSERVATION', initialization=initialization, instants=[])
        core = _AnchoredCore(intersections.WITNESSES[witness],
                             initialization['moon_mean_phase_offset_deg'],
                             initialization['lunar_node_phase_offset_deg'], manda_witness=manda_witness)
    rows = []
    for t in times:
        sun = core.corrected(t, 'Sun')['longitude_deg']
        moon = core.corrected(t, 'Moon')['longitude_deg']
        node = core.corrected(t, 'Rahu')['longitude_deg']
        dx = _wrap(moon-sun-180)*60
        beta = iv.lunar_latitude_for_core(core, moon, node)
        separation = math.hypot(dx, beta)
        vs, vm = core.speed(t, 'Sun'), core.speed(t, 'Moon')
        if not 0 < vs < vm:
            raise ValueError('positive direct source motions required')
        d = disks(vs/float(r94_workflows.RATES['Sun']), vm/float(r94_workflows.RATES['Moon']))
        moon_diameter, umbra_diameter = d['moon_deg']*60, d['umbra_deg']*60
        state = intersections._lunar_classification(separation, moon_diameter, umbra_diameter)
        rows.append(dict(jd_nominal_ut=t, longitude_offset_arcmin=dx, lunar_latitude_arcmin=beta,
                         planar_center_separation_arcmin=separation,
                         lunar_diameter_arcmin=moon_diameter, umbra_diameter_arcmin=umbra_diameter,
                         intersection_status=state.removesuffix('_AT_OPPOSITION')))
    result = dict(status='COMPUTED', axis=axis, witness=witness, initialization=initialization,
                instants=rows, qualification='Geocentric planar SS approximation. No observer location, local visibility or measured-input claim.')
    if manda_witness is not None:
        result['manda_witness'] = manda_witness
    return result
