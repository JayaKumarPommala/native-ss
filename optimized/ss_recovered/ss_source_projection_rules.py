"""SS VI projection rules X01–X11. Explicit signed inputs in drawing digits.
Source witnesses, signs and historical variants: SS_SOURCE_PROJECTION_R92.md.
Geometric drawing only; no new motions, new epoch, or visibility prediction.
"""
import math

RAD=49.
TOL=1e-12
KINDS=('lunar','solar')
SIDES=('ingress','egress')
HEMISPHERES=('EASTERN','WESTERN')
QUAL='SS VI planar construction, declared drawing scale; not an apparent-sky prediction'


def _unknown(reason,**kw):return {'status':'UNKNOWN','reason':reason,**kw}
def _computed(**kw):return {'status':'COMPUTED',**kw}
def _kind(kind):
    if kind not in KINDS:raise ValueError('kind must be lunar or solar')
def _side(stage):
    if stage not in SIDES:raise ValueError('stage must be ingress or egress')
def _finite(*v):
    if not all(math.isfinite(x) for x in v):raise ValueError('finite values required')
def _point(p):
    if len(p)!=2:raise ValueError('planar point requires two coordinates')
    p=tuple(map(float,p));_finite(*p);return p
def _radii(a,b):
    _finite(a,b)
    if a<=0 or b<=0:raise ValueError('positive disk diameters required')
    return a/2,b/2
def _basis(v):
    _finite(v)
    if abs(v)>RAD:raise ValueError('valana sine must be in [-49,49] drawing digits')
    s=v/RAD;c=math.sqrt(max(0.,1-s*s))
    return (c,s),(-s,c)
def _mul(k,v):return k*v[0],k*v[1]
def _add(a,b):return a[0]+b[0],a[1]+b[1]
def _sub(a,b):return a[0]-b[0],a[1]-b[1]
def _dot(a,b):return a[0]*b[0]+a[1]*b[1]
def _cross(a,b):return a[0]*b[1]-a[1]*b[0]
def _norm(a):return math.hypot(*a)
def _close(a,b,scale):return abs(a-b)<=TOL*max(scale,1e-300)
def _direction(x):return 'EAST' if x>0 else 'WEST' if x<0 else 'ON_AXIS'


def circles(eclipsed_diameter_digits,eclipsing_diameter_digits):
    """X01 VI.2–3. All projection radii refer to the same drawing scale."""
    r,R=_radii(eclipsed_diameter_digits,eclipsing_diameter_digits)
    return _computed(origin=(0.,0.),valana_radius=RAD,aggregate_radius=r+R,eclipsed_radius=r,eclipsing_radius=R)


def contact_directions(kind,stage,valana_digit):
    """X02 VI.4–5. Positive x east, positive y north; valana is signed sine."""
    _kind(kind);_side(stage)
    e,_=_basis(valana_digit)
    side=(1 if kind=='lunar' else -1)*(1 if stage=='ingress' else -1)
    return _computed(stage=stage,axis_side=_direction(side),axis_sign=side,
                     signed_deflection_digit=side*valana_digit,outer_point=_mul(side*RAD,e))


def contact_projection(kind,stage,valana_digit,latitude_digits,eclipsed_diameter_digits,eclipsing_diameter_digits):
    """X03 VI.6–7: endpoint of perpendicular latitude sine is on samasa.
    Uses VI.8 latitude sign convention: solar proper, lunar reversed.
    """
    _finite(latitude_digits)
    direction=contact_directions(kind,stage,valana_digit)
    r,R=_radii(eclipsed_diameter_digits,eclipsing_diameter_digits)
    S=r+R;beta=latitude_digits*(1 if kind=='solar' else -1)
    if abs(beta)>S:return _unknown('latitude exceeds aggregate radius; no such contact')
    e,n=_basis(valana_digit)
    lon=direction['axis_sign']*math.sqrt(max(0.,(S-abs(beta))*(S+abs(beta))))
    foot=_mul(lon,e);center=_add(foot,_mul(beta,n))
    return _computed(stage=stage,direction=direction,signed_projected_latitude=beta,
                     signed_longitudinal_distance=lon,latitude_foot=foot,occulter_center=center,
                     eclipsed_limb_point=_mul(r/S,center),distance=S,
                     grazing=(abs(beta)==S),qualification=QUAL)


def middle_directions(kind,valana_digit,latitude_digits):
    """X04 VI.8–9. Moon-latitude sign is reversed on lunar drawings.
    Deflection side is determined using its raw sign and raw lunar latitude.
    At zero latitude the center is fixed but the north/south base is indeterminate.
    """
    _kind(kind);_finite(latitude_digits);_,normal=_basis(valana_digit)
    beta=latitude_digits*(1 if kind=='solar' else -1)
    base=(1 if beta>0 else -1 if beta<0 else 0)
    point=_mul(base*RAD,normal) if base else None
    return _computed(signed_projected_latitude=beta,latitude_base='NORTH' if base>0 else 'SOUTH' if base<0 else 'UNDETERMINED',
                     deflection_side=_direction(point[0]) if point is not None else 'UNDETERMINED',
                     outer_point=point,normal=normal)


def _overlap(r,R,d):
    if d<0:raise ValueError('nonnegative center distance required')
    # Disk overlap area is a separately labeled continuous geometric measure,
    # not the source's linear magnitude.
    if d>=r+R:area=0.
    elif d<=abs(R-r):area=math.pi*min(r,R)**2
    else:
        # normalize to avoid cancellation/overflow across scales
        scale=max(r,R,d);a,b,c=r/scale,R/scale,d/scale
        ca=max(-1.,min(1.,(c*c+a*a-b*b)/(2*c*a)))
        cb=max(-1.,min(1.,(c*c+b*b-a*a)/(2*c*b)))
        term=max(0.,(-c+a+b)*(c+a-b)*(c-a+b)*(c+a+b))
        area=(a*a*math.acos(ca)+b*b*math.acos(cb)-.5*math.sqrt(term))*scale*scale
    raw=max(0.,r+R-d)
    return {'classification':'NONE' if d>=r+R else 'TOTAL' if R>=r+d else 'SMALLER_DISK_CONTAINED' if r>=R+d else 'PARTIAL',
            'source_linear_obscuration_digits':raw,'covered_diameter_digits':min(2*min(r,R),raw),
            'geometric_overlap_area_digits2':area,
            'geometric_overlap_area_fraction':min(1.,max(0.,area/(math.pi*r*r)))}


def maximum_obscuration(kind,valana_digit,latitude_digits,eclipsed_diameter_digits,eclipsing_diameter_digits):
    """X05 VI.10–11. The middle point of the provided coordinate construction.
    The caller supplies the already calculated middle, not a searched maximum.
    """
    r,R=_radii(eclipsed_diameter_digits,eclipsing_diameter_digits)
    direction=middle_directions(kind,valana_digit,latitude_digits)
    beta=direction['signed_projected_latitude'];center=_mul(beta,direction['normal']);d=abs(beta)
    return _computed(direction=direction,occulter_center=center,distance=d,
                     **_overlap(r,R,d),qualification=QUAL)


def reverse_hemisphere(point,hemisphere):
    """X06 VI.12. Change display viewpoint; WESTERN reverses both axes.
    The east-facing/west-facing distinction belongs to the drawing convention,
    not a change of measured astronomical position.
    """
    if hemisphere not in HEMISPHERES:raise ValueError('explicit EASTERN or WESTERN viewing hemisphere required')
    p=_point(point)
    return _computed(point=p if hemisphere=='EASTERN' else _mul(-1,p),hemisphere=hemisphere,
                     axes_reversed=hemisphere=='WESTERN')


def historical_threshold(kind,covered_diameter_arcmin,eclipsed_diameter_arcmin,*,variant):
    """X07 VI.13. Explicit historical textual thresholds, not modern visibility.
    BURGESS and WILKINSON_COMMENTARY disagree for Moon at one twelfth.
    No visibility above/below the quoted threshold is silently asserted.
    """
    _kind(kind);_finite(covered_diameter_arcmin,eclipsed_diameter_arcmin)
    if eclipsed_diameter_arcmin<=0 or not 0<=covered_diameter_arcmin<=eclipsed_diameter_arcmin:raise ValueError('covered diameter must be between zero and the disk diameter')
    if variant not in ('BURGESS','WILKINSON_COMMENTARY'):raise ValueError('explicit historical threshold variant required')
    a,d=covered_diameter_arcmin,eclipsed_diameter_arcmin
    threshold=d/12 if kind=='lunar' else 3.
    relation='AT' if _close(a,threshold,max(a,threshold)) else 'BELOW' if a<threshold else 'ABOVE'
    label=None
    if a==0:label='NO_OBSCURATION'
    elif kind=='solar' and relation in ('AT','BELOW'):label='SOURCE_NOT_OBSERVABLE_AT_OR_BELOW_THRESHOLD'
    elif kind=='lunar' and variant=='BURGESS' and relation=='AT':label='SOURCE_OBSERVABLE_AT_THRESHOLD'
    elif kind=='lunar' and variant=='WILKINSON_COMMENTARY' and relation in ('AT','BELOW'):label='SOURCE_NOT_OBSERVABLE_AT_OR_BELOW_THRESHOLD'
    return {'status':'COMPUTED' if label is not None else 'UNKNOWN','historical_label':label,
            'variant':variant,'kind':kind,'threshold_arcmin':threshold,'threshold_relation':relation,
            'actual_visibility_status':'UNKNOWN','qualification':'Historical rule only; not atmospheric, location, or detector visibility'}


def path(ingress,middle,egress,*,collinear_fallback=False):
    """X08 VI.14–16. Perpendicular-bisector / matsya circumcircle through three points.
    Degenerate points UNKNOWN. Optional line segment is an explicitly nonliteral extension.
    """
    a,b,c=map(_point,(ingress,middle,egress))
    u,v=_sub(b,a),_sub(c,a);scale=max(_norm(u),_norm(v),_norm(_sub(c,b)))
    if scale==0 or min(_norm(u),_norm(v),_norm(_sub(c,b)))<=TOL*scale:return _unknown('coincident or numerically coincident three-point path')
    u0,v0=_mul(1/scale,u),_mul(1/scale,v);det=_cross(u0,v0)
    if abs(det)<=TOL:
        # Straight-line interpolation accepted only when direction is ordered
        # and caller opts in. Not certified as original VI.14–16.
        s=_dot(u0,v0)/_dot(v0,v0)
        if collinear_fallback and det==0 and 0<s<1:
            return _computed(path_type='LINE_FALLBACK_NONLITERAL',ingress=a,middle=b,egress=c,middle_parameter=s,
                             qualification='Explicit collinear straight-line extension; not literal matsya circle')
        return _unknown('collinear or ill-conditioned circumcircle; source construction has no unique finite center')
    uu,vv=_dot(u0,u0),_dot(v0,v0)
    off=((uu*v0[1]-vv*u0[1])/(2*det),(u0[0]*vv-v0[0]*uu)/(2*det))
    center=_add(a,_mul(scale,off));radius=_norm(_sub(a,center))
    angles=tuple(math.atan2(p[1]-center[1],p[0]-center[0]) for p in (a,b,c))
    ccw_mid=(angles[1]-angles[0])%math.tau;ccw_end=(angles[2]-angles[0])%math.tau
    orientation=1 if ccw_mid<ccw_end else -1
    span=(orientation*(angles[2]-angles[0]))%math.tau
    mid=(orientation*(angles[1]-angles[0]))%math.tau
    if not 0<mid<span:return _unknown('three-point arc ordering unresolved')
    return _computed(path_type='CIRCLE_ARC',center=center,radius=radius,orientation=orientation,
                     start_angle_rad=angles[0],span_rad=span,middle_parameter=mid/span,
                     ingress=a,middle=b,egress=c,qualification=QUAL)


def _path_intersections(p,d):
    """Intersections of finite path with origin-centered circle radius d.
    Returns (parameter,point) candidates or None for infinitely many.
    """
    if p['path_type']=='LINE_FALLBACK_NONLITERAL':
        a,b=p['ingress'],p['egress'];v=_sub(b,a);scale=max(_norm(a),_norm(b),d);a0,v0=_mul(1/scale,a),_mul(1/scale,v)
        A=_dot(v0,v0);B=2*_dot(a0,v0);C=_dot(a0,a0)-(d/scale)**2;disc=B*B-4*A*C
        if disc< -TOL:return []
        root=math.sqrt(max(0.,disc));ts=sorted(((-B-root)/(2*A),(-B+root)/(2*A)))
        ts=[t for j,t in enumerate(ts) if j==0 or abs(t-ts[j-1])>TOL]
        return [(min(1.,max(0.,t)),_add(a,_mul(min(1.,max(0.,t)),v))) for t in ts if -TOL<=t<=1+TOL]
    center,R=p['center'],p['radius'];D=_norm(center);scale=max(D,R,d)
    if D<=TOL*scale:return None if _close(d,R,scale) else []
    if d>D+R+TOL*scale or d<abs(D-R)-TOL*scale:return []
    # Origin-centered circle distance d and path circle centered at C.
    D0,R0,d0=D/scale,R/scale,d/scale
    along=(d0*d0+D0*D0-R0*R0)/(2*D0)
    h2=d0*d0-along*along
    if h2< -TOL:return []
    h=math.sqrt(max(0.,h2))*scale;unit=_mul(1/D,center)
    foot=_mul(along*scale,unit);perp=(-unit[1],unit[0])
    pts=[_add(foot,_mul(h,perp))]
    if h>TOL*scale:pts.append(_add(foot,_mul(-h,perp)))
    out=[]
    for q in pts:
        ang=math.atan2(q[1]-center[1],q[0]-center[0]);progress=(p['orientation']*(ang-p['start_angle_rad']))%math.tau
        if math.tau-progress<TOL:progress=0.
        if progress<=p['span_rad']+TOL:out.append((min(1.,max(0.,progress/p['span_rad'])),q))
    return out


def _point_at_distance(p,d,stage):
    _side(stage)
    if p is None or p.get('status')!='COMPUTED':return _unknown('computed eclipse path required')
    c=_path_intersections(p,d)
    if c is None:return _unknown('distance does not determine a unique point on concentric path')
    mid=p['middle_parameter'];c=[(t,q) for t,q in c if (t<=mid+TOL if stage=='ingress' else t>=mid-TOL)]
    if len(c)!=1:return _unknown('requested path branch has no unique intersection',candidate_count=len(c))
    return _computed(path_parameter=c[0][0],occulter_center=c[0][1],distance=d,stage=stage)


def specified_stage(p,stage,obscuration_digits,eclipsed_diameter_digits,eclipsing_diameter_digits):
    """X09 VI.17–19. Stick length = half-sum minus calculated linear obscuration.
    Do not substitute a visible area fraction or an already capped totality magnitude.
    """
    r,R=_radii(eclipsed_diameter_digits,eclipsing_diameter_digits);_finite(obscuration_digits)
    if not 0<=obscuration_digits<=r+R:raise ValueError('linear source obscuration outside projection bounds')
    d=r+R-obscuration_digits;z=_point_at_distance(p,d,stage)
    return z if z['status']!='COMPUTED' else {**z,**_overlap(r,R,d), 'qualification':QUAL}


def internal_contacts(p,eclipsed_diameter_digits,eclipsing_diameter_digits):
    """X10 VI.20–22. Total darkness requires larger eclipsing disk.
    Smaller-disk containment is not silently relabeled as source totality.
    """
    r,R=_radii(eclipsed_diameter_digits,eclipsing_diameter_digits)
    if R<r:return _computed(classification='NOT_TOTAL_POSSIBLE',immersion=None,emergence=None)
    if R==r:return _unknown('equal radii give no unique inner tangency direction')
    d=R-r;result={}
    for stage,key in (('ingress','immersion'),('egress','emergence')):
        z=_point_at_distance(p,d,stage)
        if z['status']!='COMPUTED':return _unknown('inner-contact point unresolved',failed_stage=stage,detail=z)
        result[key]={**z,'eclipsed_limb_point':_mul(-r/d,z['occulter_center'])}
    return _computed(classification='TOTAL_DARKNESS_CONTACTS',**result,qualification=QUAL)


def historical_colour(kind,covered_fraction,*,variant,stage=None):
    """X11 VI.23. Historical lunar colour labels; not physical color prediction.
    WILKINSON_THREE_QUARTERS differs from release-sensitive Sanskrit/Burgess reading.
    """
    _kind(kind);_finite(covered_fraction)
    if not 0<=covered_fraction<=1:raise ValueError('covered linear fraction must be between 0 and 1')
    if variant not in ('SANSKRIT_RELEASE','WILKINSON_THREE_QUARTERS'):raise ValueError('explicit colour variant required')
    if stage not in (None,'ingress','middle','egress'):raise ValueError('invalid phase')
    if kind!='lunar' or covered_fraction==0:label=None
    elif covered_fraction==1:label='TAWNY'
    elif variant=='SANSKRIT_RELEASE' and stage=='egress':label='DARK_COPPER'
    elif variant=='SANSKRIT_RELEASE' and stage is None:label=None
    elif variant=='WILKINSON_THREE_QUARTERS' and covered_fraction>.75:label='DUSKY_COPPER'
    elif covered_fraction>.5:label='BLACK'
    elif covered_fraction<.5:label='SMOKY'
    else:label=None
    return {'status':'COMPUTED' if label is not None else 'UNKNOWN','historical_colour':label,
            'actual_colour_status':'UNKNOWN','variant':variant,'stage':stage,
            'qualification':'Historical lunar classification, not predicted spectrum or atmospheric colour'}


def projection(kind,eclipsed_diameter_digits,eclipsing_diameter_digits,*,ingress,middle,egress,hemisphere='EASTERN',collinear_fallback=False):
    """Compose X01–06/X08/X10 from explicitly supplied stage valana and latitude.
    Underlying geometry remains east-facing coordinates. Optional display_rotation
    declares the viewpoint transform, supplied separately by X06.
    """
    _kind(kind)
    if hemisphere not in HEMISPHERES:raise ValueError('invalid viewing hemisphere')
    a,b=eclipsed_diameter_digits,eclipsing_diameter_digits
    circ=circles(a,b)
    x=contact_projection(kind,'ingress',*ingress,a,b)
    y=maximum_obscuration(kind,*middle,a,b)
    z=contact_projection(kind,'egress',*egress,a,b)
    p=path(*(v['occulter_center'] for v in (x,y,z)),collinear_fallback=collinear_fallback) if all(v['status']=='COMPUTED' for v in (x,y,z)) else _unknown('stage coordinates missing')
    internal=internal_contacts(p,a,b) if p['status']=='COMPUTED' else _unknown('path unavailable')
    return {'status':'COMPUTED' if p['status']=='COMPUTED' else 'PARTIAL','circles':circ,
            'ingress':x,'middle':y,'egress':z,'path':p,'internal_contacts':internal,
            'display_hemisphere':hemisphere,'display_rotation_deg':180 if hemisphere=='WESTERN' else 0,
            'display_centers':{k:reverse_hemisphere(v['occulter_center'],hemisphere)['point'] if v['status']=='COMPUTED' else None for k,v in zip(('ingress','middle','egress'),(x,y,z))},
            'qualification':QUAL,'actual_visibility_status':'UNKNOWN'}


SOURCE_RULES={
    'SS-X01':circles,'SS-X02':contact_directions,'SS-X03':contact_projection,
    'SS-X04':middle_directions,'SS-X05':maximum_obscuration,'SS-X06':reverse_hemisphere,
    'SS-X07':historical_threshold,'SS-X08':path,'SS-X09':specified_stage,
    'SS-X10':internal_contacts,'SS-X11':historical_colour,
}
