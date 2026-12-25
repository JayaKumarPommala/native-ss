"""SS-ACCURACY-06: source-constrained constructions and exact local pāta roots.
All inputs are declared; older profiles and native baseline are unchanged.
A missing observation, textual branch or withheld mechanism is not invented.
"""
from fractions import Fraction as Q
from . import ss_only as s, ss_v5 as v5, exact as e
from .ss_only import q,jy,arc,R,tag,unknown
PROFILE='SS_SOURCE_RULES_V6'

def armillary_construction(radius_angula,latitude_deg,witness,*,additional_declinations=None):
    r,lat=map(q,(radius_angula,latitude_deg))
    if r<=0 or abs(lat)>90:raise ValueError('positive scale and valid latitude required')
    extra=additional_declinations or {}
    if set(extra)-{'SAPTARSI','BRAHMA','AGASTYA'}:raise ValueError('named source circles only')
    eps=arc(Q(1397),witness)
    def ring(d):
        d=q(d)
        if abs(d)>90:return unknown('declination outside sphere')
        j=jy(d,witness)
        return dict(declination_deg=d,signed_axis_offset_angula=r*j/R,
                    radius_angula=v5.radical(r*r*(1-(j/R)**2)))
    signs=[dict(longitude_deg=l,**ring(arc(1397*jy(l,witness)/R,witness))) for l in range(0,360,30)]
    catalogue=v5.star_catalogue()
    stars=[]
    for a in catalogue['junction_stars']+[a for a in catalogue['other_stars'] if a['name']=='AGASTYA']:
        # VIII polar latitude added algebraically to the declination at
        # polar longitude; do not interpret as modern ecliptic latitude.
        d=arc(1397*jy(a['polar_longitude_deg'],witness)/R,witness)+a['polar_latitude_deg']
        stars.append(dict(name=a['name'],**ring(d)))
    other={name:ring(extra[name]) if name in extra else unknown('supply source declination') for name in ('SAPTARSI','BRAHMA')}
    if 'AGASTYA' in extra:other['AGASTYA']=ring(extra['AGASTYA'])
    return tag('SS.13.3 SS.13.4 SS.13.5 SS.13.6 SS.13.7 SS.13.8 SS.13.9 SS.13.10 SS.13.11 SS.13.12 SS.13.13 SS.13.14 SS.13.15',
        scale_radius_angula=r,source_nominal_great_circle_circumference_angula=360,source_nominal_half_circumference_angula=180,
        source_great_circle_divisions=360,earth_material='WOOD',axis='CENTRAL_EQUAL_PROJECTION_BOTH_ENDS',
        support_rings=['VERTICAL','TRANSVERSE'],equator=ring(0),
        ecliptic_tilt_deg=eps,local_horizon_equatorial_plane_tilt_deg=90-abs(lat),
        north_pole_altitude_deg=lat,zodiac_day_circles=signs,junction_star_circles=stars,other_circles=other,
        planetary_circle_rule='SUPPLIED_DECLINATION_USE_DAY_CIRCLE',withheld_self_motion='UNKNOWN',
        qualification='Rational jyā positions and enclosed radii by Raṅganātha XIII.9; scaled diagram, not mechanical blueprint.')

def clock_register(sink_count,*,clear_sun=None,shadow_observation=None):
    z=v5.clocks(sink_count,clear_sun=clear_sun)
    z.update(instruments=['WATER_BOWL','GNOMON','STAFF','ARC','WHEEL','SHADOW_DEVICE','SAND','AUTOMATA','SELF_MOVING_SPHERE'],
             elapsed_nadi=q(sink_count),elapsed_ahoratra=q(sink_count)/60,
             elapsed_prana=q(sink_count)*360,
             shadow_observation_status='NOT_SUPPLIED' if shadow_observation is None else 'SUPPLIED_NO_UNIQUE_TIME',
             secret_motion='UNKNOWN',per_sink_volume='UNKNOWN',orifice_diameter='UNKNOWN')
    if shadow_observation is not None and clear_sun is True:
        if not isinstance(shadow_observation,dict):raise ValueError('declared III.37–39 shadow geometry required')
        z['shadow_time']=s.OPERATORS['hour_angle_from_shadow'](**shadow_observation)
        z['shadow_observation_status']='SOURCE_HOUR_ANGLE_COMPUTED'
    elif shadow_observation is not None:
        z['shadow_observation_status']='CLEAR_DAY_NOT_ESTABLISHED'
    return z

def colour_rule(kind,covered_fraction,stage,*,reading):
    z=v5.eclipse_colour(kind,covered_fraction,stage,reading=reading)
    z.update(source_extent_fraction=q(covered_fraction),
             boundary_note='No explicit equality at one half; copper on egress subject to selected reading.',
             physical_prediction=False)
    return z

def gnomon_construction(first_shadow_xy,second_shadow_xy,signed_gap_arcmin,daylight_ghatika,unnata_ghatika):
    def xy(a):
        if not isinstance(a,list) or len(a)!=2:raise ValueError('east,north shadow vector required')
        return list(map(q,a))
    a,b=map(xy,(first_shadow_xy,second_shadow_xy))
    gap=v5.projection_digits(daylight_ghatika,unnata_ghatika,[signed_gap_arcmin])['measures_angula'][0]
    # Inputs are the ordinary shadow on a 12-aṅgula staff, reversed
    # for a bodyward mirror; 5 hasta staff with 1 buried, 24 digits/hasta.
    h=Q(4*24)
    rods=[]
    for base,shadow in [([Q(0),Q(0)],a),([Q(0),gap],b)]:
        tip=[base[i]+shadow[i]*h/12 for i in range(2)]
        rods.append(dict(base_xy=base,top_xyz=base+[h],shadow_tip_xyz=tip+[Q(0)],
                     ray_length=v5.radical(h*h+sum((tip[i]-base[i])**2 for i in range(2)))))
    return tag('SS.7.15 SS.7.16 SS.7.17',mirror_xy=[[-x for x in a],[-x for x in b]],
        staff_total_angula=120,staff_buried_angula=24,staff_exposed_angula=h,
        signed_north_gap_angula=gap,rods=rods,common_observer_exact=rods[0]['shadow_tip_xyz']==rods[1]['shadow_tip_xyz'],
        qualification='VII.15–17 demonstrator, source drawing scale; distinct shadow tips are not silently merged.')

def heliacal_class(body,sun_motion_arcmin_day,body_motion_arcmin_day,horizon,*,reading):
    vs,v=map(q,(sun_motion_arcmin_day,body_motion_arcmin_day))
    if vs<=0 or horizon not in ('EAST','WEST') or reading not in ('RECEIVED_NAMED_BRANCH','RANGANATHA_RELATIVE_SPEED'):
        raise ValueError('positive solar bhukti and named reading/horizon required')
    if body not in ('MOON','MERCURY','VENUS','MARS','JUPITER','SATURN'):raise ValueError('source planets only')
    if v==vs:return unknown('equal motions: no secular approach in this model')
    fast=v>vs
    if body=='MOON' and not fast or body in ('MARS','JUPITER','SATURN') and fast:return unknown('outside named motion class')
    intermediate=body in ('MERCURY','VENUS') and 0<=v<vs
    if intermediate and reading=='RECEIVED_NAMED_BRANCH':return unknown('IX.2 names retrograde, not slow direct')
    limit=None if intermediate else (14 if fast else 12) if body=='MERCURY' else (10 if fast else 8) if body=='VENUS' else s.LIMITS[body]
    return tag('SS.9.2 SS.9.3 SS.9.4 SS.9.6 SS.9.7 SS.9.8',reading=reading,
        relative_motion_arcmin_day=v-vs,motion_class='FASTER' if fast else 'SLOWER',
        event=('RISING' if fast else 'SETTING') if horizon=='WEST' else ('SETTING' if fast else 'RISING'),
        threshold_time_degrees=limit,threshold_status='UNSPECIFIED_FOR_SLOW_DIRECT' if intermediate else 'NAMED_SOURCE_BRANCH',
        actual_visibility='UNKNOWN')

def motion_taxonomy(motion_arcmin_day,mean_motion_arcmin_day):
    v,m=map(q,(motion_arcmin_day,mean_motion_arcmin_day))
    if m<=0:raise ValueError('positive reference mean required')
    z=s.motion_classes(v)
    z.update(exact_ratio=v/m,relative_to_mean='BELOW' if v<m else 'ABOVE' if v>m else 'EQUAL',
        stationary=v==0,numeric_subclass='UNKNOWN',
        qualification='II.12–14 eight names and motion directions; no authenticated exact subclass cutoffs.')
    return z

def perceptibility_rule(kind,covered_arcmin,diameter_arcmin,*,reading,horizon_context):
    if horizon_context not in ('ORDINARY','SUNRISE_OR_SUNSET'):raise ValueError('explicit horizon context required')
    z=v5.historical_perceptibility(kind,covered_arcmin,diameter_arcmin,reading=reading)
    if reading=='RANGANATHA' and horizon_context=='SUNRISE_OR_SUNSET' and z['relation']=='AT':
        z['source_assertion']='VISIBLE_AT_THRESHOLD'
    z.update(horizon_context=horizon_context,physical_prediction=False)
    return z

def rohini_cart_rule(longitude_deg,latitude_deg,*,reading):
    z=v5.rohini(longitude_deg,latitude_deg,reading=reading)
    z.update(rohini_catalogue_polar_latitude_deg=-5,south_threshold_deg=-2,
        commentary_southern_bound_applies=reading=='RANGANATHA_POINT')
    return z

def star_identification(name,candidates,*,reading='RECEIVED_SANSKRIT'):
    if reading not in ('RECEIVED_SANSKRIT','RANGANATHA'):raise ValueError('reading required')
    catalogue=v5.star_catalogue()
    desc={x['name']:x['junction_star_description'] for x in catalogue['junction_stars']}
    if name not in desc:raise ValueError('junction star group required')
    rule=desc[name]
    if rule=='REMAINING_GROUP_TEXT_ONLY':
        if reading=='RANGANATHA':return unknown('commentary excerpt does not explicitly assign Śatabhiṣaj')
        rule='LARGEST'
    if not isinstance(candidates,list) or not candidates or any(not isinstance(c.get('id'),str) for c in candidates):
        raise ValueError('candidate list with identifiers required')
    if len({c['id'] for c in candidates})!=len(candidates):raise ValueError('unique IDs required')
    field,mode={'NORTHMOST':('north_deg',max),'SOUTHMOST':('north_deg',min),
        'WESTMOST':('east_deg',min),'EASTMOST':('east_deg',max),'LARGEST':('diameter_arcmin',max),
        'MIDDLE':('is_middle',None),'SECOND_WEST_FROM_NORTHWEST':('westward_order_from_northwest',None)}[rule]
    if any(field not in c for c in candidates):return unknown('declared candidate geometry required',rule=rule,field=field)
    if mode:
        vals=[q(c[field]) for c in candidates]
        if field=='diameter_arcmin' and min(vals)<=0:raise ValueError('positive diameter required')
        target=mode(vals)
        choices=[c['id'] for c,v in zip(candidates,vals) if v==target]
    else:
        choices=[c['id'] for c in candidates if (c[field] is True if field=='is_middle' else q(c[field])==2)]
    return tag('SS.8.16 SS.8.17 SS.8.18 SS.8.19',reading=reading,rule=rule,
        status='SELECTED_FROM_DECLARED_CANDIDATES' if len(choices)==1 else 'UNKNOWN',
        candidate_ids=choices,modern_identification='UNKNOWN')

def star_visibility_rule(name,time_degrees,*,reading,observer_at_commentary_aksamana=None):
    k=q(time_degrees)
    if k<0 or name not in s.STAR_LIMITS or reading not in ('RECEIVED_SANSKRIT','RANGANATHA'):
        raise ValueError('named source star, nonnegative kālāṃśa and reading required')
    lim=s.STAR_LIMITS[name];exception=name in s.NEVER_LOST
    contextual=exception and (reading=='RECEIVED_SANSKRIT' or observer_at_commentary_aksamana is True)
    return tag('SS.9.12 SS.9.13 SS.9.14 SS.9.15 SS.9.17 SS.9.18',threshold_time_degrees=lim,
        threshold_class='ABOVE' if k>lim else 'BELOW' if k<lim else 'AT',
        never_lost_text=exception,never_lost_rule='APPLIES_IN_DECLARED_READING' if contextual else 'CONTEXT_UNESTABLISHED' if exception else 'NOT_LISTED',
        commentary_context_literal='aṣṭākṣamāyām',actual_visibility='UNKNOWN')

def yuddha_geometry(latitude_gap_arcmin,first_diameter_arcmin,second_diameter_arcmin,*,reading,
                    rays_mingle=None,one_small=None,both_large=None):
    d,a,b=map(q,(latitude_gap_arcmin,first_diameter_arcmin,second_diameter_arcmin))
    d=abs(d)
    if min(a,b)<=0 or reading not in ('RECEIVED_STRICT','RANGANATHA_INCLUSIVE'):raise ValueError('positive diameters and named reading required')
    if any(x is not None and type(x) is not bool for x in (rays_mingle,one_small,both_large)):
        raise ValueError('explicit observations as true, false or null required')
    r=(a+b)/2;labels=[]
    if d==r:labels.append('ULLEKHA')
    if d<r:labels.append('BHEDA')
    if rays_mingle is True:labels.append('AMSUMARDA')
    if d<60 or d==60 and reading=='RANGANATHA_INCLUSIVE':labels.append('APASAVYA')
    if d>60:labels.append('SAMAGAMA')
    return tag('SS.7.18 SS.7.19 SS.7.20 SS.7.21 SS.7.22 SS.7.23 SS.7.24',reading=reading,
        latitude_gap_arcmin=d,half_sum_arcmin=r,source_candidates=labels,
        apasavya_manifest='APASAVYA' in labels and one_small is True if one_small is not None else None,
        samagama_manifest='SAMAGAMA' in labels and both_large is True if both_large is not None else None,
        ray_condition=rays_mingle,winner='UNKNOWN',qualification='Conditional geometric and observed predicates; no exclusive priority or inferred photometry.')

def _crossings(a,v,lo,hi,spacing):
    if not v:return set()
    x,y=sorted((a+v*lo,a+v*hi))
    if (y-x)/spacing>100000:raise ValueError('source knot budget exceeded')
    return {(n*spacing-a)/v for n in range(int(x//spacing),int(y//spacing)+1) if lo<(n*spacing-a)/v<hi}

def _pata_state(t,S,M,N,vs,vm,vn,w):
    sl,ml,nl=S+vs*t,M+vm*t,N+vn*t
    ds=arc(1397*jy(sl,w)/R,w);dm=arc(1397*jy(ml,w)/R,w)+Q(270,60)*jy(ml-nl,w)/R
    return sl,ml,nl,ds,dm

def _ayana(x):
    x%=360
    return None if x in (90,270) else 'NORTHWARD' if x<90 or x>270 else 'SOUTHWARD'

def _pata_label(p,branch_window,secondary_window):
    sl,ml,_,ds,dm=p
    a,b=_ayana(sl),_ayana(ml)
    off=[abs(s.wrap(sl+ml)),abs(s.wrap(sl+ml-180))]
    if a is None or b is None or off[0]==off[1]:return 'BOUNDARY_UNRESOLVED'
    i=int(a!=b)
    if off[i]>branch_window or off[i]>off[1-i]:return 'OUTSIDE_DECLARED_BRANCH'
    # Two declination sign branches, retain secondary equatorial roots.
    if (ds*dm<0 and i==1 or ds*dm>0 and i==0) and max(abs(ds),abs(dm))>secondary_window:
        return 'OUTSIDE_SECONDARY_WINDOW'
    return 'VYATIPATA' if i else 'VAIDHRITI'

def pata_linear(start_offset_day,end_offset_day,sun_deg,moon_deg,node_deg,sun_motion_arcmin_day,moon_motion_arcmin_day,node_motion_arcmin_day,witness,*,branch_window_deg,secondary_equator_window_deg):
    """Enumerate every isolated equality in the declared affine bhukti model.
    Split at all jyā and inverse-jyā knots; declinations exactly affine on
    each open cell. A flat equality is explicitly an interval, not one root.
    """
    lo,hi,S,M,N,vs,vm,vn,bw,ew=map(q,(start_offset_day,end_offset_day,sun_deg,moon_deg,node_deg,sun_motion_arcmin_day,moon_motion_arcmin_day,node_motion_arcmin_day,branch_window_deg,secondary_equator_window_deg))
    if not 0<hi-lo<=366 or not 0<vs<vm or vn>0 or not 0<bw<=90 or not 0<ew<=90:
        raise ValueError('bounded interval, signed source bhuktis, declared windows required')
    vs,vm,vn=vs/60,vm/60,vn/60
    S,M,N=S%360,M%360,N%360
    knots={lo,hi}
    for a,v in [(S,vs),(M,vm),(M-N,vm-vn)]:knots|=_crossings(a,v,lo,hi,Q(15,4))
    table=e.TABLES[s.wkey(witness)]
    levels=sorted({Q(sign*i) for i in table if i<=1397 for sign in (-1,1)})
    base=sorted(knots)
    for a,b in zip(base,base[1:]):
        for x,v in [(S,vs),(M,vm)]:
            y,z=1397*jy(x+v*a,witness)/R,1397*jy(x+v*b,witness)/R
            if y!=z:
                for level in levels:
                    if min(y,z)<level<max(y,z):knots.add(a+(b-a)*(level-y)/(z-y))
    times=sorted(knots)
    def state(t):return _pata_state(t,S,M,N,vs,vm,vn,witness)
    states={t:state(t) for t in times}
    roots={};flat=[]
    for a,b in zip(times,times[1:]):
        P,U=states[a],states[b]
        mid=state((a+b)/2)
        assert all(2*mid[i]==P[i]+U[i] for i in (3,4))
        for sign in (1,-1):
            y,z=P[3]-sign*P[4],U[3]-sign*U[4]
            if y==z==0:flat.append(dict(start=a,end=b,branch=sign));continue
            for t in ([a] if a>lo and y==0 else [])+([b] if z==0 else [])+([a+(b-a)*(-y)/(z-y)] if y*z<0 else []):
                roots.setdefault(t,set()).add(sign)
    events=[]
    for t,branches in sorted(roots.items()):
        p=state(t);assert abs(p[3])==abs(p[4])
        events.append(dict(offset_day=t,branches=sorted(branches),sun_declination_deg=p[3],moon_declination_deg=p[4],
            kind=_pata_label(p,bw,ew),residual_deg=abs(p[3])-abs(p[4]),
            adjacent_flat_equality=any(x['start']<=t<=x['end'] for x in flat)))
    return tag('SS.11.1 SS.11.2 SS.11.6 SS.11.7 SS.11.8 SS.11.9 SS.11.10 SS.11.11 SS.11.12 SS.11.13 SS.11.14 SS.11.15 SS.11.19',
        events=events,flat_equality_intervals=flat,partition_cells=len(times)-1,interval_ownership='(start,end]',
        qualification='Exact exhaustive roots of fixed-bhukti tabular model only; source ayana screens are declared; no all-epoch nonlinear certification.')

def pata_iterate(sun_deg,moon_deg,node_deg,sun_motion_arcmin_day,moon_motion_arcmin_day,node_motion_arcmin_day,witness,*,arc_fraction='1/2',tolerance_deg='1/100000000',max_iterations=64):
    """XI.6–11 literal repeated arc adjustment, from a supplied nominal seed."""
    S,M,N,vs,vm,vn,f,tol=map(q,(sun_deg,moon_deg,node_deg,sun_motion_arcmin_day,moon_motion_arcmin_day,node_motion_arcmin_day,arc_fraction,tolerance_deg))
    if not 0<vs<vm or vn>0 or f not in (Q(1),Q(1,2)) or not 0<tol<=Q(1,100) or type(max_iterations)!=int or not 1<=max_iterations<=100:
        raise ValueError('source motions, half/full correction and bounded tolerance required')
    if (S+M)%180:return unknown('nominal seed must sum to half/full circle')
    vs,vm,vn=vs/60,vm/60,vn/60
    def equivalent(d):
        x=abs(jy(d,witness))*R/1397
        if x<=R:return arc(x,witness)
        if x<=2*R:return 180-arc(2*R-x,witness)
        return None
    t=Q(0);trace=[]
    for i in range(max_iterations):
        p=_pata_state(t,S,M,N,vs,vm,vn,witness);d,m=p[3:]
        residual=abs(d)-abs(m)
        trace.append(dict(offset_day=t,residual_deg=residual))
        if abs(residual)<=tol:return tag('SS.11.6 SS.11.7 SS.11.8 SS.11.9 SS.11.10 SS.11.11',status='CONVERGED',trace=trace,offset_day=t,residual_deg=residual)
        a,b=equivalent(d),equivalent(m)
        if a is None or b is None:break
        quadrant=p[1]%180
        if quadrant in (0,90) or m==0:break
        direction=(1 if quadrant<90 else -1)
        if m*jy(p[1],witness)<0:direction=-direction
        dt=f*(a-b)*direction/vm
        if not dt:break
        # Declared bounded rational rounding keeps runaway denominator growth
        # visible in the tolerance, not in the exact root solver.
        t=Q(round((t+dt)*10**24),10**24)
        if abs(t)>30:break
    return unknown('source arc iteration not converged or ambiguous quadrant',trace=trace)

OPERATORS={**v5.OPERATORS,**{f.__name__:f for f in (armillary_construction,clock_register,colour_rule,gnomon_construction,
    heliacal_class,motion_taxonomy,perceptibility_rule,rohini_cart_rule,star_identification,star_visibility_rule,yuddha_geometry,pata_linear,pata_iterate)}}
