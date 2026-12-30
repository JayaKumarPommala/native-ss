"""W03: opt-in SS IV/V/VI eclipse composition on the unchanged R92 providers.

Contact times, position frame and frozen diameters retain their originating
source algorithm.  The IV.26 drawing scale is computed at the model middle
and explicitly shared by the entire VI construction. This is a declared
common-scale convention, not an inferred physical image or visibility.
"""
import math
from fractions import Fraction as F
from collections.abc import Mapping

from . import classical_parallax as cp
from . import ss_source_eclipse_rules as iv
from . import ss_source_parallax_rules as v
from . import ss_source_projection_rules as vi
from . import source_lunar_events as lun

QUALIFICATION = (
    "SS IV/V/VI source-qualified contact, latitude, deflection and common-scale "
    "drawing pipeline; unchanged native nominal rotation, geometric horizon, "
    "continuous source reconstructions; physical visibility/colour, grazing "
    "completeness and observed timing remain UNKNOWN"
)
THRESHOLD_VARIANTS = ('BURGESS', 'WILKINSON_COMMENTARY')
COLOUR_VARIANTS = ('SANSKRIT_RELEASE', 'WILKINSON_THREE_QUARTERS')


def _unknown(reason, **kw):
    return {'status': 'UNKNOWN', 'reason': reason, **kw}


def _q(x):
    return x if isinstance(x, F) else F(str(x))


def _compatible_observer(observer):
    return observer is not None and getattr(observer, 'model', None) in (
        'SS_NOMINAL', 'SS_NATIVE_PARALLAX')


def _choices(value, allowed, label):
    if value is None:
        return allowed
    if value not in allowed:
        raise ValueError('unknown ' + label)
    return (value,)


def _options(threshold_variant, colour_variant, hemisphere, collinear_fallback,
             obscuration_arcmin, sample_fractions):
    tv = _choices(threshold_variant, THRESHOLD_VARIANTS, 'threshold witness')
    cv = _choices(colour_variant, COLOUR_VARIANTS, 'colour witness')
    if hemisphere not in vi.HEMISPHERES:
        raise ValueError('explicit EASTERN or WESTERN viewing convention required')
    if type(collinear_fallback) is not bool:
        raise ValueError('boolean collinear_fallback required')
    obsc = tuple(obscuration_arcmin)
    samples = tuple(sample_fractions)
    if len(obsc) > 128 or len(samples) > 128:
        raise ValueError('at most 128 requests per optional stage series')
    if any(not math.isfinite(x) or x < 0 for x in obsc):
        raise ValueError('nonnegative finite raw obscuration required')
    if any(not math.isfinite(x) or not 0 <= x <= 1 for x in samples):
        raise ValueError('sample fractions must be in [0,1]')
    return tv, cv, obsc, samples


def day_context_from_angles(longitude_deg, latitude_deg, observer_latitude_deg,
                            lst_deg, obliquity_deg=24.):
    """Instantaneous equatorial frame, hour angle and time-altitude in ghatis.

    Freeze body declination for the source day arc (not a searched rise/set).
    Corrected lunar ecliptic latitude is supplied by the existing SS model.
    Polar, circumpolar, and below-horizon IV.26 scale cases remain unsupported.
    """
    iv._finite(longitude_deg, latitude_deg, observer_latitude_deg, lst_deg,
               obliquity_deg)
    if not (-90 <= latitude_deg <= 90 and
            -90 <= observer_latitude_deg <= 90 and 0 <= obliquity_deg < 90):
        raise ValueError('invalid spherical frame angles')
    l, b, p, e = map(math.radians, (longitude_deg, latitude_deg,
                                    observer_latitude_deg, obliquity_deg))
    x = math.cos(b)*math.cos(l)
    y = math.cos(b)*math.sin(l)*math.cos(e)-math.sin(b)*math.sin(e)
    z = math.cos(b)*math.sin(l)*math.sin(e)+math.sin(b)*math.cos(e)
    if math.hypot(x,y) < 1e-14:
        return _unknown('right ascension undefined at equatorial pole')
    ra = math.degrees(math.atan2(y, x)) % 360
    dec = math.atan2(z, math.hypot(x,y))
    H = cp._wrap(lst_deg-ra)
    sine_h = math.sin(p)*math.sin(dec)+math.cos(p)*math.cos(dec)*cp._cos(H)
    h = cp._asin(sine_h)
    base = {
        'right_ascension_deg': ra, 'declination_deg': math.degrees(dec),
        'hour_angle_deg': H, 'altitude_deg': h,
        'center_geometric_horizon': ('ON_HORIZON' if abs(h)<=1e-10
                                      else 'ABOVE' if h>0 else 'BELOW'),
        'actual_visibility_status':'UNKNOWN',
        'frame': 'SS nominal sidereal orientation; frozen declination day arc',
    }
    denominator = math.cos(p)*math.cos(dec)
    if abs(denominator) < 1e-14:
        return _unknown('polar day-circle degeneracy', **base)
    ratio = -math.sin(p)*math.sin(dec)/denominator
    if abs(ratio) >= 1:
        return _unknown('circumpolar or tangent day-circle lacks two distinct horizons', **base)
    H0 = math.degrees(math.acos(ratio))
    D = H0/3
    U = (H0-abs(H))/6
    if U < -1e-10:
        return _unknown('IV.26 time-altitude below geometric horizon',
                        **base, daylight_ghatika=D, unnata_ghatika=U)
    U = min(D/2, max(0., U))
    return {'status':'COMPUTED', **base, 'daylight_ghatika':D,
            'unnata_ghatika':U, 'semidiurnal_arc_deg':H0}


def _state(core, event, jd, observer):
    kind = event['kind']
    t = _q(jd)
    moon = core.corrected(t, 'Moon')['longitude_deg']
    node = core.corrected(t, 'Rahu')['longitude_deg']
    true_beta = iv.lunar_latitude_for_core(core,moon,node)
    body = 'Sun' if kind=='solar' else 'Moon'
    lon = (core.corrected(t,body)['longitude_deg']+core.ayana(t))%360
    result = {'jd':t, 'eclipsed_body':body,
              'eclipsed_tropical_longitude_deg':lon,
              'true_lunar_latitude_arcmin':true_beta}
    if kind=='solar':
        parallax = cp.parallax(core,t,observer,variant=event['variant'],
                               latitude_rule=event['latitude_rule'])
        if parallax['status']!='COMPUTED':
            return _unknown('V parallax unavailable at stage',**result,parallax=parallax)
        beta = parallax['apparent_latitude_deg']*60
        result['parallax']=parallax
    else:
        beta = true_beta
    result['projection_latitude_arcmin']=beta
    if not _compatible_observer(observer):
        return _unknown('explicit SS observer required for IV.24–26 orientation',**result)
    lst = (core.reduced(t)['Sun']+core.ayana(t)+360*float(t%1)+observer.longitude)%360
    day = day_context_from_angles(lon, true_beta/60 if kind=='lunar' else 0.,
                                 observer.latitude,lst)
    result['day_context']=day
    if 'hour_angle_deg' not in day:
        return _unknown('IV.24–25 hour angle unavailable', **result)
    valana = iv.valana(observer.latitude,day['hour_angle_deg'],lon)
    # E15 literal division by 70 and VI's fixed radius 49 are both retained.
    # The source rounded 3438/70 to 49; normalize the angle to the VI circle.
    return {'status':'COMPUTED',**result,'valana':valana,
            'projection_valana_digit':valana['ideal_radius49_signed_angula']}


def _inputs(event):
    kind = event['kind']
    if kind=='lunar':
        c = event['contacts']
        a, b = event['moon_diameter_arcmin'], event['shadow']['diameter_arcmin']
        times = (c.get('external_first'),event['syzygy'],c.get('external_last'))
        relative = event['relative_arcmin_per_day']
        beta = event['middle_latitude_arcmin']
        pairs = ((None,None),(None,None))
        inner = tuple(c.get(k) for k in ('internal_first','internal_last'))
        is_total = c.get('internal_kind')=='total' and all(t is not None for t in inner)
    else:
        c = event['middle_conditions']
        a, b = c['sun_radius_deg']*120,c['moon_radius_deg']*120
        t0,t1=event['contacts'].get('external',(None,None))
        times = (t0,event['apparent_conjunction_jd'],t1)
        relative = c['relative_rate_deg_day']*60
        beta = c['apparent_latitude_deg']*60
        detail = event.get('details',{}).get('external',[])
        if len(detail)!=2 or any(d.get('status')!='COMPUTED' for d in detail):
            return _unknown('SS V.14–17 side-specific half durations unavailable')
        pairs = tuple((d['latitude_stage']['half_days']*60,
                       d['adjustment']['corrected_half_days']*60) for d in detail)
        inner = tuple(event['contacts'].get('total',(None,None)))
        is_total = all(t is not None for t in inner)
    if any(t is None for t in times):
        return _unknown('complete source external contacts required')
    times = tuple(map(_q,times))
    if not times[0]<times[1]<times[2]:
        return _unknown('grazing, coincident or unordered stage times')
    if min(a,b,relative)<=0 or not all(map(math.isfinite,(a,b,relative,beta))):
        return _unknown('invalid source disk, rate or latitude')
    return {'status':'COMPUTED','times':times,'diameters':(a,b),
            'relative':relative,'middle_beta':beta,'ratios':pairs,
            'time_total_applicable':is_total,'time_internal_contacts':inner}


def _history(kind,magnitude,a,tv,cv,stage):
    covered = magnitude['clamped_obscuration_arcmin']
    return {
        'visibility_thresholds': {k:vi.historical_threshold(kind,covered,a,variant=k)
                                  for k in tv},
        'colour_rules':{k:vi.historical_colour(kind,covered/a,variant=k,stage=stage)
                        for k in cv},
        'actual_visibility_status':'UNKNOWN','actual_colour_status':'UNKNOWN'}


def project_event(core,event,observer=None,*,threshold_variant=None,colour_variant=None,
                  hemisphere='EASTERN',collinear_fallback=False,
                  obscuration_arcmin=(),sample_fractions=(),
                  tolerance_ghatika=1e-7,max_iterations=96):
    """Compose one R92 source event; leave the originating contact output intact.

    Optional obscuration_arcmin requests are raw linear source magnitudes, not
    overlap areas. sample_fractions are fractions of first→last contact time.
    Output paths are geometric drawings; they are never a visual observation
    or a reclassification of a computed or unresolved source contact.
    """
    tv,cv,obsc,samples = _options(threshold_variant,colour_variant,hemisphere,
                                  collinear_fallback,obscuration_arcmin,sample_fractions)
    iv._iteration_control(tolerance_ghatika,max_iterations)
    if not isinstance(event, Mapping) or event.get('kind') not in ('solar','lunar'):
        raise ValueError('source solar or lunar event required')
    kind=event['kind']
    result = {'kind':kind,'syzygy':event.get('syzygy'),'source_event':event,
              'qualification':QUALIFICATION,'actual_visibility_status':'UNKNOWN',
              'actual_colour_status':'UNKNOWN'}
    if core is None or getattr(getattr(core,'engine',None),'profile',None) not in v.PROFILES:
        return _unknown('corrected SS core required',**result)
    try:
        d = _inputs(event)
    except (KeyError,TypeError,ValueError,ArithmeticError) as exc:
        return _unknown('invalid/incomplete source event: '+str(exc),**result)
    if d['status']!='COMPUTED':
        return _unknown(d['reason'],**result)
    t0,tm,t1=d['times']
    a,b=d['diameters']
    result.update(source_contact_jd={'ingress':t0,'middle':tm,'egress':t1},
                  eclipsed_diameter_arcmin=a,eclipsing_diameter_arcmin=b,
                  relative_arcmin_per_day=d['relative'],source_time_internal_contacts=
                  {'applicable':d['time_total_applicable'],'times':d['time_internal_contacts']},
                  middle_magnitude=iv.magnitude(a,b,d['middle_beta']))
    result['historical_middle']=_history(kind,result['middle_magnitude'],a,tv,cv,'middle')
    if not _compatible_observer(observer):
        return _unknown('explicit SS observer required for source projection',**result)

    cache={}
    def state(t):
        if t not in cache:cache[t]=_state(core,event,t,observer)
        return cache[t]
    stages={k:state(t) for k,t in zip(('ingress','middle','egress'),d['times'])}
    result['stages']=stages
    if any(s['status']!='COMPUTED' for s in stages.values()):
        return _unknown('stage latitude or valana unavailable',**result)
    midpoint=stages['middle']['day_context']
    if midpoint['status']!='COMPUTED':
        return _unknown('IV.26 common middle drawing scale unavailable',**result)
    beta = tuple(stages[k]['projection_latitude_arcmin'] for k in ('ingress','middle','egress'))
    scale=iv.projection_scale(midpoint['daylight_ghatika'],midpoint['unnata_ghatika'],(a,b,*beta))
    scale.update(reference_stage='middle',reference_jd=tm,common_scale=True,
                 convention='single IV.26 middle day arc scale for all VI points')
    result['projection_scale']=scale
    ad,bd,*latitudes=scale['measures_angula']
    factor=scale['arcmin_per_angula']
    pairs={k:(stages[k]['projection_valana_digit'],z) for k,z in
           zip(('ingress','middle','egress'),latitudes)}
    for k,z in zip(('ingress','middle','egress'),latitudes):
        stages[k]['projection_latitude_digits']=z
    projection=vi.projection(kind,ad,bd,**pairs,hemisphere=hemisphere,
                             collinear_fallback=collinear_fallback)
    result['projection']=projection
    # Distinguish the geometric VI path's inner contact result from time
    # contacts. Neither one is promoted into the other.
    result['internal_contact_consistency']={
        'time_total_applicable':d['time_total_applicable'],
        'drawing_total_contacts':projection['internal_contacts'].get('classification')=='TOTAL_DARKNESS_CONTACTS',
        'drawing_inner_status':projection['internal_contacts']['status'],
        'qualification':'separate time and path constructions; no inferred temporal contact from diagram'}
    if kind=='solar':
        result['latitude_stage_vs_final_contact']={
           k:{'latitude_iteration_arcmin':x['latitude_stage']['apparent_latitude_deg']*60,
              'final_contact_arcmin':stages[k]['projection_latitude_arcmin'],
              'delta_arcmin':stages[k]['projection_latitude_arcmin']-
                            x['latitude_stage']['apparent_latitude_deg']*60}
           for k,x in zip(('ingress','egress'),event['details']['external'])}
    result['source_geometry_discrepancy']={
        'middle_stage_minus_contact_middle_latitude_arcmin':
        stages['middle']['projection_latitude_arcmin']-d['middle_beta'],
        'qualification':'computed numerical discrepancy only; no forcing of contact geometry'}

    def lat_at(h):
        t=tm+_q(h)/60
        if not t0<=t<=t1:return None
        s=state(t)
        return s.get('projection_latitude_arcmin') if s['status']=='COMPUTED' else None

    def raw_at(t):
        offset=float(t-tm)*60
        side=0 if t<=tm else 1
        s=state(t)
        if s['status']!='COMPUTED':return s
        mean,apparent=d['ratios'][side]
        return iv.obscuration_at_offset(a,b,s['projection_latitude_arcmin'],
            d['relative'],offset,mean_half_ghatika=mean,apparent_half_ghatika=apparent)

    def drawing_at(raw,side):
        if not 0<=raw<=(a+b)/2:
            return _unknown('raw IV magnitude outside VI stick-length domain')
        return vi.specified_stage(projection['path'],side,raw/factor,ad,bd)

    # Evaluate IV.18–21 on the computed three anchors, plus optional explicit
    # samples. Endpoint residuals may be nonzero due to the uncoupled V stages.
    stage_obscuration={k:raw_at(t) for k,t in zip(('ingress','middle','egress'),d['times'])}
    result['stage_obscuration']=stage_obscuration
    result['historical_stages']={k:_history(kind,z,a,tv,cv,k) for k,z in stage_obscuration.items()
                                 if z['status']=='COMPUTED'}
    result['source_geometry_discrepancy']['external_anchor_raw_obscuration_arcmin']={
        k:stage_obscuration[k].get('source_obscuration_arcmin') for k in ('ingress','egress')}
    sample_out=[]
    for x in samples:
        t=t0+(t1-t0)*_q(x)
        our=raw_at(t); side='ingress' if t<=tm else 'egress'
        entry={'fraction':x,'jd':t,'raw_obscuration':our}
        if our['status']=='COMPUTED':
            entry['drawing']=drawing_at(our['source_obscuration_arcmin'],side)
            entry['historical']=_history(kind,our,a,tv,cv,'middle' if t==tm else side)
        else:entry['drawing']=_unknown('obscuration unavailable')
        sample_out.append(entry)
    result['samples']=sample_out
    inverse=[]
    before,after=d['ratios']
    for amount in obsc:
        entry={'raw_obscuration_arcmin':amount}
        if amount>(a+b)/2:
            entry['status']='UNKNOWN';entry['reason']='requested raw magnitude exceeds half-sum'
        else:
            times=iv.obscuration_times(a,b,amount,d['relative'],lat_at,
                  before_mean_half_ghatika=before[0],before_apparent_half_ghatika=before[1],
                  after_mean_half_ghatika=after[0],after_apparent_half_ghatika=after[1],
                  tolerance_ghatika=tolerance_ghatika,max_iterations=max_iterations)
            entry['times']=times
            entry['jd']={k:tm+_q(z['offset_ghatika'])/60 if z.get('status') in
                         ('COMPUTED','TANGENT') else None
                         for k,z in ((k,times[k]) for k in ('first','last'))}
            entry['drawing']={k:drawing_at(amount,k) for k in ('ingress','egress')}
            entry['status']='COMPUTED' if times['status']=='COMPUTED' and all(
                z['status']=='COMPUTED' for z in entry['drawing'].values()) else 'PARTIAL'
        inverse.append(entry)
    result['requested_obscuration']=inverse

    # Unresolved optional requests and internally inconsistent time/path
    # classifications cannot silently yield a complete drawing.
    warning=[]
    if event.get('status')!='COMPUTED':warning.append('source contact result is partial')
    if projection['status']!='COMPUTED':warning.append('VI three-point path unavailable')
    if d['time_total_applicable'] and not result['internal_contact_consistency']['drawing_total_contacts']:
        warning.append('time totality lacks resolved VI inner points')
    if not d['time_total_applicable'] and result['internal_contact_consistency']['drawing_total_contacts']:
        warning.append('VI inner points do not establish missing source time totality')
    if any(z['drawing']['status']!='COMPUTED' for z in sample_out):
        warning.append('requested sample drawing unresolved')
    if any(z['status']!='COMPUTED' for z in inverse):
        warning.append('requested magnitude time/path unresolved')
    # No historical-label claim is required for an otherwise valid drawing;
    # rules intentionally return UNKNOWN outside the actual textual assertion.
    return {'status':'PARTIAL' if warning else 'COMPUTED',**result,'warnings':warning}


def source_eclipse_pipeline(session, observer=None, *,kind='both',
        variant='MERIDIAN_TEXT',latitude_rule='MEAN_MOTION',
        threshold_variant=None,colour_variant=None,
        hemisphere='EASTERN',collinear_fallback=False,tolerance_seconds=.001,
        tolerance_ghatika=1e-7,max_iterations=96,window_days=1.,
        obscuration_arcmin=(),sample_fractions=(),lunar_motion_mode='DERIVATIVE',
        lunar_latitude_mode='RECOMPUTED'):
    """Bounded SS-source contact and projection stream with no new ephemeris."""
    if kind not in ('solar','lunar','both'):
        raise ValueError('kind must be solar, lunar or both')
    if lunar_motion_mode not in ('DERIVATIVE','SS_II_47_49') or lunar_latitude_mode not in ('RECOMPUTED','SS_IV_FIXED_MOTION'):
        raise ValueError('unsupported lunar source motion or latitude mode')
    if kind=='solar' and (lunar_motion_mode!='DERIVATIVE' or lunar_latitude_mode!='RECOMPUTED'):
        raise ValueError('lunar source modes require a lunar calculation')
    _,_,obsc,samples=_options(threshold_variant,colour_variant,hemisphere,
                             collinear_fallback,obscuration_arcmin,sample_fractions)
    iv._iteration_control(tolerance_ghatika,max_iterations)
    if kind in ('solar','both'):
        v._options(tolerance_seconds,max_iterations,window_days)
        cp._options(variant,latitude_rule)
    if kind in ('lunar','both'):
        if not math.isfinite(window_days) or not 0<window_days<=2:
            raise ValueError('source contact window must be positive and at most two days')
    if session.e.profile not in v.PROFILES:
        return _unknown('corrected SS profile required',events=[],unresolved=[],
                        qualification=QUALIFICATION)
    streams={}
    if kind in ('lunar','both'):
        streams['lunar']=lun.source_lunar_eclipses(session,tolerance_ghatika=tolerance_ghatika,
                max_iterations=max_iterations,window_days=window_days,
                motion_mode=lunar_motion_mode,latitude_mode=lunar_latitude_mode)
    if kind in ('solar','both'):
        streams['solar']=v.source_solar_eclipses(session,observer,
                variant=variant,latitude_rule=latitude_rule,tolerance_seconds=tolerance_seconds,
                max_iterations=max_iterations,window_days=window_days)
    core=session.e.native_core()
    events=[];unresolved=[]
    for name,series in streams.items():
        if series['status']!='COMPUTED':
            unresolved.append({'kind':name,'stage':'source_contacts','status':series['status'],
                               'detail':series.get('unresolved',series.get('reason'))})
        for event in series.get('events',()):
            p=project_event(core,event,observer,threshold_variant=threshold_variant,
                   colour_variant=colour_variant,hemisphere=hemisphere,collinear_fallback=collinear_fallback,
                   obscuration_arcmin=obsc,sample_fractions=samples,
                   tolerance_ghatika=tolerance_ghatika,max_iterations=max_iterations)
            events.append(p)
            if p['status']!='COMPUTED':
                unresolved.append({'kind':name,'stage':'source_projection','syzygy':p['syzygy'],
                                  'status':p['status'],'detail':p.get('reason',p.get('warnings'))})
    events.sort(key=lambda x:x['syzygy'],reverse=session.start>session.end)
    status=('PARTIAL' if events or any(s['status']!='UNKNOWN' for s in streams.values()) else 'UNKNOWN') if unresolved else 'COMPUTED'
    return {'status':status,'kind':kind,'events':events,'source_streams':streams,
            'unresolved':unresolved,'qualification':QUALIFICATION,
            'actual_visibility_status':'UNKNOWN','actual_colour_status':'UNKNOWN'}
