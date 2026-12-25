"""SS-ACCURACY-07 — source-specified motion taxonomy, instrument models.

The expanded Raṅganātha print commentary and Kamalākara Sauravāsanā
explicitly resolve several omissions in V6. Mechanical tolerances and
source silence are not replaced by modern physical assumptions.
"""
from fractions import Fraction as Q
from . import ss_only as s, ss_v5 as v5, ss_v6 as v6, exact as e
from .ss_only import q,jy,arc,R,tag,unknown
PROFILE='SS_SOURCE_RULES_V7'

def motion_classification(motion_arcmin_day,mean_motion_arcmin_day,*,motion_trend_arcmin_day2=None,
                          at_direction_change=None):
    """Kamalākara on II.12–14: signed motion and its trend, not cutoffs.
    Negative v: compare magnitude |v| trend, not signed acceleration.
    More/less than mean v and rising/falling distinguish four direct states.
    Zero true motion at a directional transition is vikalā.
    Exact extrema without a stated tie rule retain adjacent candidates.
    """
    v,m=map(q,(motion_arcmin_day,mean_motion_arcmin_day))
    if m<=0 or (at_direction_change is not None and type(at_direction_change) is not bool):raise ValueError('positive mean and explicit optional transition required')
    d=None if motion_trend_arcmin_day2 is None else q(motion_trend_arcmin_day2)
    if at_direction_change is True and v!=0:raise ValueError('direction-change station requires zero signed motion')
    label=None;options=[]
    if v==0:
        if at_direction_change is True or (at_direction_change is None and d is not None and d!=0):label='VIKALĀ'
        else:options=['VIKALĀ']
    elif v==m:label='SAMĀ'
    elif v<0:
        options=['VAKRĀ','ATIVAKRĀ']
        if d:label=options[0] if d>0 else options[1]
    elif 0<v<m:
        options=['MANDATARĀ','MANDĀ']
        if d:label=options[0] if d<0 else options[1]
    elif v>m:
        options=['ŚĪGHRĀ','ŚĪGHRATARĀ']
        if d:label=options[0] if d<0 else options[1]
    return tag('SS.2.12 SS.2.13 SS.2.14',reading='KAMALAKARA_SAURAVASANA',
        true_motion_arcmin_day=v,mean_motion_arcmin_day=m,ratio_to_mean=v/m,
        signed_motion_trend_arcmin_day2=d,retrograde_magnitude_trend_arcmin_day2=-d if v<0 and d is not None else None,
        direction='RETROGRADE' if v<0 else 'DIRECT' if v>0 else 'STATIONARY',
        source_class=label,source_alias='ATIŚĪGHRĀ' if label=='ŚĪGHRATARĀ' else None,
        status='CLASSIFIED' if label else 'SOURCE_BOUNDARY_UNSPECIFIED' if d==0 or v==0 else 'TREND_REQUIRED',
        candidates=[label] if label else options,
        qualification='Kamalākara explicitly distinguishes increasing/decreasing true motion and mean equality; zero motion requires station context, extrema tie not given.')

def motion_from_samples(previous_motion_arcmin_day,current_motion_arcmin_day,next_motion_arcmin_day,
                        mean_motion_arcmin_day,*,previous_interval_days,next_interval_days):
    """Declared finite-difference trend for a native daily-bhukti sequence.
    Only monotonic neighboring increments establish trend. Opposite signs
    or one flat sample leave the exact instantaneous class unassigned.
    """
    a,v,b,m,h,k=map(q,(previous_motion_arcmin_day,current_motion_arcmin_day,next_motion_arcmin_day,
                       mean_motion_arcmin_day,previous_interval_days,next_interval_days))
    if min(h,k)<=0:raise ValueError('positive intervals required')
    left=(v-a)/h;right=(b-v)/k
    monotonic=left*right>0
    trend=(h*right+k*left)/(h+k) if monotonic else Q(0) if left==right==0 else None
    z=motion_classification(v,m,motion_trend_arcmin_day2=trend,
                            at_direction_change=(a*b<0) if v==0 else None)
    z.update(previous_secant=left,next_secant=right,trend_estimator='DECLARED_MONOTONIC_SAMPLE_SECANTS',
             instantaneous_derivative_certified=False)
    return z

def paramesvara_motion_context(motion_arcmin_day,*,longitude_unwrapped_deg=None,
                               prior_retrograde_start_deg=None,prior_retrograde_end_deg=None):
    """Parameśvara II.13 recognizes eastward motion through the earlier
    retrograde arc (anuvakrā) in the non-ṛju grouping. Do not conflate
    this reading with Kamalākara's ativakrā acceleration predicate.
    """
    v=q(motion_arcmin_day)
    supplied=[longitude_unwrapped_deg,prior_retrograde_start_deg,prior_retrograde_end_deg]
    if any(x is None for x in supplied):
        if any(x is not None for x in supplied):raise ValueError('supply all three unwrapped arc positions')
        return tag('SS.2.12 SS.2.13',reading='PARAMESVARA',status='ARC_CONTEXT_REQUIRED',
                   anuvakra=None,vikala='SMALL_RETROGRADE_OR_LOW_MOTION_AT_TRANSITION',numerical_cutoff=None)
    x,a,b=map(q,supplied)
    if b>=a or a-b>360:raise ValueError('prior retrograde arc must decrease unwrapped longitude')
    z=v>0 and b<x<a
    return tag('SS.2.12 SS.2.13',reading='PARAMESVARA',status='CLASSIFIED_CONTEXT' if z else 'OTHER_OR_BOUNDARY',
        anuvakra=z,at_arc_boundary=x in (a,b),vikala='SMALL_RETROGRADE_OR_LOW_MOTION_AT_TRANSITION',numerical_cutoff=None,
        qualification='Prior retrograde arc and present eastward motion explicitly supplied; no invented mandā threshold.')

def kapalaka_calibration(sink_count,*,day_basis='RANGANATHA_NAKSATRA',elapsed_nadi_fraction=0):
    """XIII.23 Raṅganātha print recipe: 10-pala copper, 6-aṅgula
    height, mouth twice height; 60-pala water, 4-aṅgula gold pin
    of 3⅓ māṣa. The verse itself states 60 immersions per ahorātra.
    No SI metrology, fluid-flow model, or inferred hole diameter.
    """
    n=e.integer(sink_count,'sink count');f=q(elapsed_nadi_fraction)
    if n<0 or not 0<=f<1:raise ValueError('nonnegative whole sinks and fraction in [0,1) required')
    if day_basis not in ('RANGANATHA_NAKSATRA','RECEIVED_AHORATRA_UNSPECIFIED'):raise ValueError('explicit textual day basis required')
    t=Q(n)+f
    ratio=Q(e.CIVIL,e.SIDEREAL) if day_basis=='RANGANATHA_NAKSATRA' else None
    return tag('SS.13.23',source='RANGANATHA_HALL_PRINT',day_basis=day_basis,
        vessel=dict(material='COPPER',mass_pala=10,height_angula=6,mouth_diameter_angula=12,
                    shape='LOWER_HALF_OF_JAR',capacity_water_mass_pala=60,bottom_opening=True),
        calibration_pin=dict(material='GOLD',length_angula=4,mass_masa=Q(10,3)),
        fill_mass_to_vessel_mass_ratio=6,sinks_per_declared_ahoratra=60,
        complete_sinks=n,declared_fraction_of_current_interval=f,
        elapsed_nadi=t,elapsed_prana=360*t,elapsed_declared_day=t/60,
        elapsed_mean_civil_days=None if ratio is None else ratio*t/60,
        calibration_target_per_sink_declared_day=Q(1,60),orifice_diameter_angula=None,
        flow_rate_physical=None,qualification='Fraction supplied rather than inferred from water level. Raṅganātha explicitly states nākṣatrāhorātra; do not substitute civil seconds.')

def clock_instrument_model(sink_count,*,clear_sun=None,shadow_observation=None,
                           elapsed_nadi_fraction=0,day_basis='RANGANATHA_NAKSATRA',
                           peacock_release_count=None):
    """XIII.19–24 complete source count/geometry and calibration register.
    The commentator describes sixty threaded clay markers released one
    per ghaṭikā, plus sand-device alternative. No mechanism guessed.
    """
    z=v6.clock_register(sink_count,clear_sun=clear_sun,shadow_observation=shadow_observation)
    water=kapalaka_calibration(sink_count,day_basis=day_basis,elapsed_nadi_fraction=elapsed_nadi_fraction)
    pc=None
    if peacock_release_count is not None:
        n=e.integer(peacock_release_count,'peacock marker count')
        if not 0<=n<=60:raise ValueError('one cycle contains 60 markers')
        pc=dict(released=n,remaining=60-n,elapsed_nadi=n,cycle_fraction=Q(n,60))
    z.update(water_bowl=water,elapsed_nadi=water['elapsed_nadi'],elapsed_prana=water['elapsed_prana'],
        elapsed_ahoratra=water['elapsed_declared_day'],elapsed_day_night=water['elapsed_declared_day'],day_basis=day_basis,
        peacock_marker_total=60,peacock_release_interval_nadi=1,peacock_marker_state=pc,
        peacock_marker_material='CLAY',sand_calibration='NOT_SPECIFIED',
        vessel_calibration='RANGANATHA_HALL_PRINT_DIMENSIONS',physical_device_accuracy='NOT_CERTIFIED',secret_motion='NOT_RECONSTRUCTED')
    return z

def armillary_assembly(latitude_deg,witness,*,radius_angula='573/10',earth_radius_angula=None,
                       axis_projection_angula=None,other_star_declinations=None,
                       planetary_nodes=None,elapsed_naksatra_nadi=0,drive='WATER_CURRENT'):
    """XIII.3–18: assembly of declared rings and rate of the demonstrator.
    Scale derives from 360 aṅgula circumference and R=3438 at 60 arcmin
    per aṅgula. Source radius is not a physical modern π estimate.
    Water-drive and mercury alternative are historic source descriptions,
    not a fabrication procedure or self-powered/perpetual-motion claim.
    """
    r,lat,t=map(q,(radius_angula,latitude_deg,elapsed_naksatra_nadi))
    if r<=0 or abs(lat)>90 or t<0 or drive not in ('WATER_CURRENT','TUNGABIJA_TEXTUAL_ALTERNATIVE','MANUAL'):
        raise ValueError('valid scale, latitude, time and named source drive required')
    if earth_radius_angula is not None:
        er=q(earth_radius_angula)
        if not 0<er<r:raise ValueError('earth radius must be smaller than star sphere')
    else:er=None
    p=None if axis_projection_angula is None else q(axis_projection_angula)
    if p is not None and p<=0:raise ValueError('positive equal projections required')
    def ring(d):
        d=q(d)
        if abs(d)>90:raise ValueError('declination outside sphere')
        h=r*jy(d,witness)/R
        return dict(declination_deg=d,axis_offset_angula=h,radius_angula=v5.radical(r*r-h*h))
    # Draw each distinct declination circle once, attach all corresponding
    # sign-boundary labels to it; four groups of three retain source order.
    groups=[];unique={}
    for l in range(30,361,30):
        d=arc(1397*jy(l,witness)/R,witness)
        unique.setdefault(d,[]).append(l%360)
        groups.append(dict(longitude_deg=l%360,declination_deg=d))
    parallels=[dict(**ring(d),zodiac_boundary_longitudes_deg=lon) for d,lon in sorted(unique.items())]
    catalogue=v5.star_catalogue();stars={}
    for a in catalogue['junction_stars']+catalogue['other_stars']:
        d=arc(1397*jy(a['polar_longitude_deg'],witness)/R,witness)+a['polar_latitude_deg']
        stars[a['name']]=ring(d) if abs(d)<=90 else unknown('catalogue additive declination outside sphere')
    extra=other_star_declinations or {}
    allowed={'BRAHMA'}|{f'SAPTARSI_{i}' for i in range(1,8)}
    if set(extra)-allowed:raise ValueError('only named source additional circles')
    supplemental={n:ring(extra[n]) if n in extra else unknown('declination not provided by SS locus') for n in sorted(allowed)}
    bodies=('MOON','MERCURY','VENUS','MARS','JUPITER','SATURN')
    pn=planetary_nodes or {}
    if set(pn)-set(bodies):raise ValueError('six non-solar named source planets only')
    paths={}
    for body in bodies:
        if body not in pn:
            paths[body]=unknown('supply corrected node and inclination for drawn path');continue
        if set(pn[body])!={'node_deg','inclination_deg'}:raise ValueError('source node and inclination required')
        node,inc=map(q,(pn[body]['node_deg'],pn[body]['inclination_deg']))
        if not 0<=inc<=90:raise ValueError('inclination outside domain')
        paths[body]=dict(ascending_node_deg=node%360,descending_node_deg=(node+180)%360,
                         path_inclination_deg=inc,ring_radius_angula=r,
                         north_limit_ecliptic_longitude_deg=(node+90)%360,south_limit_ecliptic_longitude_deg=(node+270)%360)
    # Source circle clock: one westward rotation per 60 sidereal nāḍī.
    return tag('SS.13.3 SS.13.4 SS.13.5 SS.13.6 SS.13.7 SS.13.8 SS.13.9 SS.13.10 SS.13.11 SS.13.12 SS.13.13 SS.13.14 SS.13.15 SS.13.16 SS.13.17 SS.13.18',
        reading='RANGANATHA_HALL_PRINT',scale_radius_angula=r,source_nominal_radius_angula=Q(573,10),
        scale_circumference_angula=r*21600/R,earth_material='WOOD',earth_radius_angula=er,
        meru_axis=dict(equal_end_projections_beyond_star_sphere_angula=p,total_length_angula=2*r+2*p if p is not None else None,
                       earth_central_hole='LOOSE_FIT',north_axis_altitude_deg=lat),
        support_rings=[dict(kind='VERTICAL_SUPPORT',radius_angula=r,notch='NOT_SPECIFIED'),
                       dict(kind='TRANSVERSE_SUPPORT',radius_angula=r,notch='HALF_CUT')],
        equator=ring(0),ecliptic=dict(tilt_deg=arc(Q(1397),witness),radius_angula=r,sign_marks=groups),
        horizon=dict(fixed=True,uncovered_by_cloth=True,latitude_deg=lat,plane_tilt_deg=90-abs(lat)),
        unique_zodiac_parallel_circles=parallels,star_day_circles=stars,extra_star_day_circles=supplemental,
        planetary_paths=paths,ring_material='BAMBOO_SLATS',cloth_cover=True,
        drive=dict(source_choice=drive,westward_rotation_deg=(-6*t)%360,target_naksatra_nadi_per_turn=60,
                   target_rotation_deg_per_nadi=6,hydraulic_or_other_mechanical_calibration='NOT_SPECIFIED',
                   physically_self_sustaining='NOT_CLAIMED'),
        qualification='Declination-circle geometry, axis and sight horizon, node placement, rotation target and source assembly. Unspecified dimensions and individual missing stellar data remain declared inputs.')

OPERATORS={**v6.OPERATORS,**{f.__name__:f for f in (motion_classification,motion_from_samples,paramesvara_motion_context,
                                                    kapalaka_calibration,clock_instrument_model,armillary_assembly)}}
