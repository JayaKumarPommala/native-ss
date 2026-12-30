"""SS IV.1–26 modular eclipse rules; separate from R91 native vector geometry.

Angles named *_arcmin are arcminutes and *_deg are degrees; 60 ghati (nadi)
per native day. Distances named *_yojana are traditional yojanas. The source
describes a planar contact construction, not modern eclipse visibility.
No epoch, ephemeris, planetary state generation, or fitted parameter here.
Sources and interpretations: SS_SOURCE_ECLIPSE_R92.md.
"""
import math
from fractions import Fraction

SUN_D=6500
MOON_D=480
EARTH_D=1600
YOJANA_PER_ARCMIN=15
SUN_REV=4320000
MOON_REV=57753336
QUALIFICATION='SS IV planar source rules; geometry supplied; no visibility or observational certification'

def _finite(*values):
    if not all(math.isfinite(v) for v in values):raise ValueError('finite numeric inputs required')
def _positive(*values):
    _finite(*values)
    if any(v<=0 for v in values):raise ValueError('positive numeric inputs required')
def _wrap(angle):return (angle+180)%360-180
def _sin(angle):
    angle=angle%360
    if angle%90==0:return (0.,1.,0.,-1.)[int(angle//90)]
    return math.sin(math.radians(angle if angle<=180 else angle-360))
def _asin(x):return math.degrees(math.asin(max(-1.,min(1.,x))))
def _kind(kind):
    if kind not in ('lunar','solar'):raise ValueError('lunar or solar eclipse required')
def _unknown(reason,**kw):return {'status':'UNKNOWN','reason':reason,**kw}

def solar_diameter():
    """E01, IV.1; traditional mean solar diameter in yojanas."""
    return SUN_D

def lunar_diameter():
    """E02, IV.1; traditional mean lunar diameter in yojanas."""
    return MOON_D

def corrected_diameter(mean_yojana,true_rate,mean_rate):
    """E03, IV.2; the two motions use identical angular/time units."""
    _positive(mean_yojana,true_rate,mean_rate)
    return mean_yojana*true_rate/mean_rate

def solar_on_lunar_orbit(corrected_sun_yojana,sun_revolutions=SUN_REV,moon_revolutions=MOON_REV,*,sun_orbit_yojana=None,moon_orbit_yojana=None):
    """E04, IV.2–3; two explicitly selectable equivalent source ratios.

    Return both diameter on the lunar orbital scale and angular arcminutes.
    """
    _positive(corrected_sun_yojana)
    if sun_orbit_yojana is None and moon_orbit_yojana is None:
        _positive(sun_revolutions,moon_revolutions)
        q=corrected_sun_yojana*sun_revolutions/moon_revolutions;variant='REVOLUTION_RATIO'
    elif sun_orbit_yojana is not None and moon_orbit_yojana is not None:
        _positive(sun_orbit_yojana,moon_orbit_yojana)
        q=corrected_sun_yojana*moon_orbit_yojana/sun_orbit_yojana;variant='ORBIT_RATIO'
    else:raise ValueError('both orbital circumferences required')
    return {'status':'COMPUTED','diameter_yojana':q,'diameter_arcmin':q/YOJANA_PER_ARCMIN,'variant':variant}

def lunar_angular_diameter(corrected_moon_yojana):
    """IV.3: lunar rectified diameter on its own orbit, to arcminutes."""
    _positive(corrected_moon_yojana)
    return corrected_moon_yojana/YOJANA_PER_ARCMIN

def shadow_diameter(corrected_sun_yojana,moon_true_rate,moon_mean_rate):
    """E05, IV.4–5; sūcī and mean lunar/sun diameter taper.

    The signed excess of corrected Sun over mean Earth is subtracted, as in
    the source's worked interpretation. Negative/zero umbra is not treated as
    a positive angular shadow; no penumbra formula is supplied by this rule.
    """
    _positive(corrected_sun_yojana,moon_true_rate,moon_mean_rate)
    suci=corrected_diameter(EARTH_D,moon_true_rate,moon_mean_rate)
    excess=(corrected_sun_yojana-EARTH_D)*MOON_D/SUN_D
    d=suci-excess
    return {'status':'COMPUTED' if d>0 else 'NO_POSITIVE_UMBRA',
            'suci_yojana':suci,'taper_yojana':excess,'diameter_yojana':d,
            'diameter_arcmin':d/YOJANA_PER_ARCMIN if d>0 else None}

def shadow_longitude(sun_deg):
    """E06, IV.6; shadow-axis longitude opposite Sun."""
    _finite(sun_deg)
    return (sun_deg+180)%360

def syzygy_positions(sun_deg,moon_deg,node_deg,elapsed_ghatika,sun_daily_deg,moon_daily_deg,node_retrograde_daily_deg):
    """IV.8; from an explicit preceding/following midnight or reference.

    Positive elapsed means forward; node motion input is the nonnegative
    retrograde magnitude, not signed velocity. This source linear step is
    independent of any nonlinear position-provider callback.
    """
    _finite(sun_deg,moon_deg,node_deg,elapsed_ghatika,node_retrograde_daily_deg)
    _positive(sun_daily_deg,moon_daily_deg)
    if node_retrograde_daily_deg<0:raise ValueError('nonnegative retrograde node magnitude required')
    dt=elapsed_ghatika/60
    return {'sun_deg':(sun_deg+sun_daily_deg*dt)%360,
            'moon_deg':(moon_deg+moon_daily_deg*dt)%360,
            'node_deg':(node_deg-node_retrograde_daily_deg*dt)%360}

def nodal_phase(sun_deg,moon_deg,node_deg,kind,*,node_limit_deg=None,phase_tol_deg=1e-5,elapsed_ghatika=0.,daily_motions_deg_day=None):
    """E07, IV.6–8; phase and nodal proximity screen, not an eclipse claim.

    IV.6 leaves 'near' quantitatively undefined: with no supplied threshold,
    nonzero node distances are UNKNOWN instead of applying an invented limit.
    Optional signed midnight propagation applies IV.8 before testing.
    """
    _kind(kind);_finite(sun_deg,moon_deg,node_deg,phase_tol_deg,elapsed_ghatika)
    if not 0<=phase_tol_deg<180:raise ValueError('invalid phase tolerance')
    if node_limit_deg is not None:
        _finite(node_limit_deg)
        if not 0<=node_limit_deg<=90:raise ValueError('nodal screening limit within 0..90 degrees')
    if daily_motions_deg_day is not None:
        v=syzygy_positions(sun_deg,moon_deg,node_deg,elapsed_ghatika,*daily_motions_deg_day)
        sun_deg,moon_deg,node_deg=(v[k] for k in ('sun_deg','moon_deg','node_deg'))
    elif elapsed_ghatika:return _unknown('IV.8 midnight propagation requires three daily motions')
    target=0 if kind=='solar' else 180;residual=_wrap(moon_deg-sun_deg-target);phase=abs(residual)<=phase_tol_deg
    dist=min(abs(_wrap(sun_deg-node_deg)),abs(_wrap(shadow_longitude(sun_deg)-node_deg)))
    proximity=(dist<=node_limit_deg) if node_limit_deg is not None else True if dist==0 else None
    possibility=False if not phase or proximity is False else proximity
    return {'status':'UNKNOWN' if possibility is None else 'COMPUTED',
            'phase_matches':phase,'phase_residual_deg':residual,'node_distance_deg':dist,
            'node_limit_deg':node_limit_deg,'node_proximity':proximity,'possible':possibility,
            'sun_deg':sun_deg%360,'moon_deg':moon_deg%360,'node_deg':node_deg%360,
            'qualification':'necessary screening only; no eclipse or viewer visibility assertion'}

def eclipse_cause(kind):
    """E08, IV.9; source-assigned eclipsed and obscuring bodies."""
    _kind(kind)
    return {'kind':kind,'eclipsed':'Sun' if kind=='solar' else 'Moon',
            'occulter':'Moon' if kind=='solar' else 'Earth umbra'}

def lunar_latitude_arcmin(moon_deg,node_deg,maximum_arcmin=270.,*,witness=None):
    """SS I.68–70 and II.57; an explicit witness selects tabular jyā.

    The legacy continuous reconstruction remains the default for existing
    continuous-profile callers. Witness names are those of exact.TABLES.
    """
    _finite(moon_deg,node_deg,maximum_arcmin)
    if maximum_arcmin<0:raise ValueError('nonnegative latitude scale required')
    if witness is not None:
        from ss_accuracy import exact
        return float(exact.sine_sample(moon_deg-node_deg,witness)['jya'])*maximum_arcmin/exact.RADIUS
    return maximum_arcmin*_sin(moon_deg-node_deg)

def lunar_latitude_for_core(core,moon_deg,node_deg):
    """Use the selected witness, or the received table for a jyā profile."""
    witness=getattr(core,'latitude_witness',None)
    if witness is None and getattr(getattr(core,'engine',None),'profile',None)=='SS_RECEIVED_JYA':
        witness='V4_DECLARED'
    return lunar_latitude_arcmin(moon_deg,node_deg,witness=witness)

def linear_motion_latitude(moon_deg,node_deg,moon_daily_deg,node_retrograde_daily_deg,maximum_arcmin=270.,*,witness=None):
    """IV.14–15: fixed syzygy motions; optional explicit jyā latitude witness.

    Omission of witness preserves the original continuous-latitude behavior.
    """
    _positive(moon_daily_deg);_finite(node_retrograde_daily_deg)
    if node_retrograde_daily_deg<0:raise ValueError('nonnegative node retrograde magnitude required')
    lunar_latitude_arcmin(moon_deg,node_deg,maximum_arcmin,witness=witness)
    return lambda offset_ghatika:lunar_latitude_arcmin(
        moon_deg+moon_daily_deg*offset_ghatika/60,
        node_deg-node_retrograde_daily_deg*offset_ghatika/60,maximum_arcmin,witness=witness)

def magnitude(eclipsed_arcmin,occulter_arcmin,latitude_arcmin):
    """E09, IV.10–11; linear obscuration, not an area fraction.

    Raw source extent may exceed the covered diameter. Preserve it and
    also report a clamped linear overlap. Coincidence and tangency are
    explicit geometry boundary interpretations.
    """
    _positive(eclipsed_arcmin,occulter_arcmin);_finite(latitude_arcmin)
    outer=(eclipsed_arcmin+occulter_arcmin)/2;inner=abs(occulter_arcmin-eclipsed_arcmin)/2
    beta=abs(latitude_arcmin);raw=outer-beta
    boundary=None
    if beta>outer:cls='none'
    elif beta==outer:cls='tangent';boundary='EXTERNAL'
    elif beta<=inner and occulter_arcmin>=eclipsed_arcmin:
        cls='total'
        if beta==inner:boundary='COINCIDENT' if inner==0 else 'INTERNAL'
    elif beta<=inner:
        # SS IV.11 calls this partial; ring containment is a descriptive
        # geometry subtype, not a new source classification.
        cls='partial'
        if beta==inner:boundary='INTERNAL'
    else:cls='partial'
    return {'status':'COMPUTED','classification':cls,'boundary':boundary,
            'source_obscuration_arcmin':raw,
            'clamped_obscuration_arcmin':max(0.,min(raw,eclipsed_arcmin,occulter_arcmin)),
            'inner_containment':'eclipsed_within_occulter' if cls=='total' else 'occulter_within_eclipsed' if beta<=inner and occulter_arcmin<eclipsed_arcmin else None,
            'qualification':'linear source extent, not visible or area magnitude'}

def _half(radius,beta,relative):
    d=(radius-abs(beta))*(radius+abs(beta))
    if d<0:return {'status':'NO_SEED','half_ghatika':None}
    return {'status':'TANGENT' if d==0 else 'COMPUTED','half_ghatika':math.sqrt(d)*60/relative}

def half_durations(eclipsed_arcmin,occulter_arcmin,latitude_arcmin,relative_arcmin_per_day):
    """E10, IV.12–13; simultaneous external/internal planar seed estimates."""
    _positive(eclipsed_arcmin,occulter_arcmin,relative_arcmin_per_day);_finite(latitude_arcmin)
    external=_half((eclipsed_arcmin+occulter_arcmin)/2,latitude_arcmin,relative_arcmin_per_day)
    internal=_half(abs(eclipsed_arcmin-occulter_arcmin)/2,latitude_arcmin,relative_arcmin_per_day)
    return {'status':'COMPUTED','external':external,'internal':internal,
            'internal_kind':'total' if occulter_arcmin>=eclipsed_arcmin else 'containment_only',
            'qualification':'no seed is not a global exclusion'}

def _refine(radius,relative,latitude_at,side,*,tolerance_ghatika,max_iterations,ratio=1.):
    try:
        beta=latitude_at(0.)
        if beta is None or not math.isfinite(beta):return _unknown('latitude unavailable at syzygy')
        h0=_half(radius,beta,relative)
        if h0['half_ghatika'] is None:return {'status':'NO_SEED','reason':'negative radicand at syzygy; no global exclusion'}
        x=side*h0['half_ghatika']*ratio
        for i in range(1,max_iterations+1):
            beta=latitude_at(x)
            if beta is None or not math.isfinite(beta):return _unknown('latitude unavailable during iteration',iterations=i)
            h=_half(radius,beta,relative)
            if h['half_ghatika'] is None:return _unknown('iteration left real contact domain',iterations=i)
            nxt=side*h['half_ghatika']*ratio
            if abs(nxt-x)<=tolerance_ghatika:
                beta2=latitude_at(nxt)
                if beta2 is None or not math.isfinite(beta2):return _unknown('latitude unavailable at proposed contact',iterations=i)
                check=_half(radius,beta2,relative)
                if check['half_ghatika'] is not None:
                    residual=abs(nxt-side*check['half_ghatika']*ratio)
                    if residual<=tolerance_ghatika:return {'status':'TANGENT' if check['half_ghatika']==0 else 'COMPUTED',
                        'half_ghatika':abs(nxt),'offset_ghatika':nxt,'latitude_arcmin':beta2,
                        'iterations':i,'residual_ghatika':residual}
            x=nxt
        return _unknown('fixed-point iteration did not converge',iterations=max_iterations)
    except (ArithmeticError,ValueError) as exc:return _unknown('latitude/iteration domain error: '+str(exc))

def _iteration_control(tolerance_ghatika,max_iterations):
    _positive(tolerance_ghatika)
    if type(max_iterations) is not int or not 1<=max_iterations<=10000:
        raise ValueError('bounded positive iteration limit required')

def refine_durations(eclipsed_arcmin,occulter_arcmin,relative_arcmin_per_day,latitude_at_offset_ghatika,*,tolerance_ghatika=1e-7,max_iterations=96):
    """E11, IV.14–15: four separate anchored fixed-point iterations.

    Latitude callback must accept signed ghati offset from syzygy; may be
    the source linear lunar/node propagation adapter or an explicit supplied
    latitude provider. Solar apparent duration corrections require SS V;
    this routine alone computes the IV latitude-refined durations.
    """
    _positive(eclipsed_arcmin,occulter_arcmin,relative_arcmin_per_day)
    _iteration_control(tolerance_ghatika,max_iterations)
    if latitude_at_offset_ghatika is None:return _unknown('latitude callback required')
    f=lambda radius,side:_refine(radius,relative_arcmin_per_day,latitude_at_offset_ghatika,side,
                                  tolerance_ghatika=tolerance_ghatika,max_iterations=max_iterations)
    outer=(eclipsed_arcmin+occulter_arcmin)/2;inner=abs(eclipsed_arcmin-occulter_arcmin)/2
    v={name:f(radius,side) for name,radius,side in (
        ('external_first',outer,-1),('external_last',outer,1),
        ('internal_first',inner,-1),('internal_last',inner,1))}
    status='COMPUTED' if all(v[k]['status'] in ('COMPUTED','TANGENT') for k in ('external_first','external_last')) and all(x['status']!='UNKNOWN' for x in v.values()) else 'PARTIAL'
    return {'status':status,**v,'internal_kind':'total' if occulter_arcmin>=eclipsed_arcmin else 'containment_only',
            'qualification':'IV latitude-refined durations; no global eclipse exclusion or solar visibility'}

def contact_times(mid_jd,durations):
    """E12, IV.16–17: convert source ghatis to same declared day coordinate."""
    _finite(mid_jd);mid=Fraction(str(mid_jd))
    def when(key):
        d=durations.get(key,{})
        return mid+Fraction(str(d['offset_ghatika']))/60 if d.get('status') in ('COMPUTED','TANGENT') else None
    z={name:when(name) for name in ('external_first','external_last','internal_first','internal_last')}
    a,b,c,d=(z[k] for k in ('external_first','external_last','internal_first','internal_last'))
    if a is not None and b is not None and not a<=mid<=b:return _unknown('contact ordering invalid',middle_jd=mid)
    if c is not None and d is not None and not (a is not None and b is not None and a<=c<=mid<=d<=b):
        return _unknown('internal contact ordering invalid',middle_jd=mid)
    return {'status':'COMPUTED' if a is not None and b is not None and durations.get('status')=='COMPUTED' else 'PARTIAL',
            'middle_jd':mid,**z,'internal_kind':durations.get('internal_kind')}

def _solar_ratio(mean_half_ghatika,apparent_half_ghatika):
    if mean_half_ghatika is None and apparent_half_ghatika is None:return 1.
    if mean_half_ghatika is None or apparent_half_ghatika is None:raise ValueError('both mean and apparent solar half durations required')
    _positive(mean_half_ghatika,apparent_half_ghatika)
    return mean_half_ghatika/apparent_half_ghatika

def obscuration_at_offset(eclipsed_arcmin,occulter_arcmin,latitude_arcmin,relative_arcmin_per_day,offset_ghatika,*,mean_half_ghatika=None,apparent_half_ghatika=None):
    """E13, IV.18–21; signed offset from mid, in ghatis.

    An elapsed interval measured from first or last contact is first
    converted by subtracting it from the corresponding half duration.
    For solar, the explicitly supplied side-specific mean/apparent ratio
    implements IV.19; no implicit solar corrections.
    """
    _positive(eclipsed_arcmin,occulter_arcmin,relative_arcmin_per_day);_finite(latitude_arcmin,offset_ghatika)
    ratio=_solar_ratio(mean_half_ghatika,apparent_half_ghatika)
    koti=abs(offset_ghatika)*relative_arcmin_per_day/60*ratio
    separation=math.hypot(koti,latitude_arcmin)
    return {'koti_arcmin':koti,'separation_arcmin':separation,'offset_ghatika':offset_ghatika,
            'solar_mean_over_apparent':ratio,**magnitude(eclipsed_arcmin,occulter_arcmin,separation)}

def obscuration_times(eclipsed_arcmin,occulter_arcmin,source_obscuration_arcmin,relative_arcmin_per_day,latitude_at_offset_ghatika,*,before_mean_half_ghatika=None,before_apparent_half_ghatika=None,after_mean_half_ghatika=None,after_apparent_half_ghatika=None,tolerance_ghatika=1e-7,max_iterations=96):
    """E14, IV.22–23; inverse of raw source extent (not clipped plateau).

    Solar inverse ratio is apparent/mean, separately per side, if supplied.
    """
    _positive(eclipsed_arcmin,occulter_arcmin,relative_arcmin_per_day);_finite(source_obscuration_arcmin)
    _iteration_control(tolerance_ghatika,max_iterations)
    outer=(eclipsed_arcmin+occulter_arcmin)/2
    if not 0<=source_obscuration_arcmin<=outer:raise ValueError('requested raw obscuration outside [0,half sum]')
    if latitude_at_offset_ghatika is None:return _unknown('latitude callback required')
    before=_solar_ratio(before_mean_half_ghatika,before_apparent_half_ghatika);after=_solar_ratio(after_mean_half_ghatika,after_apparent_half_ghatika)
    f=lambda side,ratio:_refine(outer-source_obscuration_arcmin,relative_arcmin_per_day,latitude_at_offset_ghatika,side,
                                  tolerance_ghatika=tolerance_ghatika,max_iterations=max_iterations,ratio=1/ratio)
    a,b=f(-1,before),f(1,after)
    return {'status':'COMPUTED' if all(v['status'] in ('COMPUTED','TANGENT') for v in (a,b)) else 'PARTIAL',
            'first':a,'last':b,'source_obscuration_arcmin':source_obscuration_arcmin}

def valana(observer_latitude_deg,hour_angle_deg,eclipsed_longitude_deg,obliquity_deg=24.):
    """E15, IV.24–25; signed hour angle west-positive; north-positive valana.

    Use the text's approximate component sines (radius normalization,
    neglecting denominators of cos(declination) in exact geometry).
    Southern latitude sign reversal is a signed geometric extension.
    """
    _finite(observer_latitude_deg,hour_angle_deg,eclipsed_longitude_deg,obliquity_deg)
    if not -90<=observer_latitude_deg<=90 or not 0<=obliquity_deg<90:raise ValueError('invalid geometry')
    aksa=_asin(-_sin(hour_angle_deg)*_sin(observer_latitude_deg))
    ayana=_asin(_sin(obliquity_deg)*_sin(eclipsed_longitude_deg+90))
    total=aksa+ayana
    # Text convention 3438/70 (approximately 49); VI circle independently 49.
    return {'status':'COMPUTED','aksa_deg':aksa,'ayana_deg':ayana,'sphuta_deg':total,
            'valana_signed_angula':3438*_sin(total)/70,
            'ideal_radius49_signed_angula':49*_sin(total),
            'direction':'north' if total>0 else 'south' if total<0 else 'zero',
            'qualification':'source approximate component sines; eclipsed longitude must be in caller-declared declination frame'}

def projection_scale(daylight_duration,unnata,measures_arcmin):
    """E16, IV.26: traditional variable drawing scale; units of both times match.

    daylight_duration is the eclipsed body's day length, not a fixed 24h
    civil day. unnata is time-altitude from nearest horizon, 0..half-day.
    Projection units are angula, not angular digits or physical arcminutes.
    """
    _positive(daylight_duration);_finite(unnata)
    half=daylight_duration/2
    if not 0<=unnata<=half:raise ValueError('unnata outside eclipsed-body daylight half duration')
    v=list(measures_arcmin);_finite(*v)
    scale=3+unnata/half
    return {'status':'COMPUTED','arcmin_per_angula':scale,'measures_angula':tuple(x/scale for x in v),
            'qualification':'traditional horizon-dependent projection scale; not measured apparent physical enlargement'}

SOURCE_RULES=dict(zip((f'SS-E{i:02}' for i in range(1,17)),(
    solar_diameter,lunar_diameter,corrected_diameter,solar_on_lunar_orbit,
    shadow_diameter,shadow_longitude,nodal_phase,eclipse_cause,magnitude,
    half_durations,refine_durations,contact_times,obscuration_at_offset,
    obscuration_times,valana,projection_scale)))
