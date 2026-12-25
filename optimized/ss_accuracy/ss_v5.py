"""SS-ACCURACY-05: explicit source reading variants, exact geometric seeds,
bounded rational eclipse refinements, and textual construction rules.
Native ahargana only in the tabular eclipse procedure; no fitted constants.
"""
from fractions import Fraction as Q
from math import isqrt
from . import ss_only as s, exact as e
from .ss_only import q,jy,arc,R,tag,unknown
PROFILE='SS_SOURCE_RULES_V5'

def radical(x):
    """Rational enclosure with absolute width <= 10^-60, also exact for squares."""
    x=q(x)
    if x<0:raise ValueError('negative radicand')
    a,b=isqrt(x.numerator),isqrt(x.denominator)
    if a*a==x.numerator and b*b==x.denominator:
        lo=hi=Q(a,b)
    else:
        scale=10**60
        n=isqrt(x.numerator*scale**2//x.denominator)
        lo,hi=Q(n,scale),Q(n+1,scale)
    assert lo*lo<=x<=hi*hi
    return dict(radicand=x,lower=lo,upper=hi,exact=lo==hi)

def eclipse_magnitude(eclipsed_arcmin,occulter_arcmin,latitude_arcmin):
    a,b,y=map(q,(eclipsed_arcmin,occulter_arcmin,latitude_arcmin))
    if min(a,b)<=0:raise ValueError('positive disc diameters required')
    outer,inner=(a+b)/2,abs(a-b)/2;d=abs(y);raw=outer-d
    cls='NONE' if d>outer else 'TANGENT' if d==outer else 'TOTAL' if b>=a and d<=inner else 'PARTIAL'
    return tag('SS.4.10 SS.4.11',classification=cls,outer_radius_arcmin=outer,inner_radius_arcmin=inner,
               source_obscuration_arcmin=raw,covered_arcmin=max(Q(0),min(raw,a,b)),
               inner_containment=d<=inner,qualification='Linear extent, not area fraction or visibility.')

def eclipse_half_duration(eclipsed_arcmin,occulter_arcmin,latitude_arcmin,relative_motion_arcmin_day):
    z=eclipse_magnitude(eclipsed_arcmin,occulter_arcmin,latitude_arcmin)
    y,v=map(q,(latitude_arcmin,relative_motion_arcmin_day))
    if v<=0:raise ValueError('positive relative bhukti required')
    def half(r):
        rad=r*r-y*y
        return {'status':'NO_SEED','radicand_arcmin_squared':rad} if rad<0 else {'status':'TANGENT' if rad==0 else 'COMPUTED','half_ghatika':radical(rad*(60/v)**2)}
    return tag('SS.4.12 SS.4.13',external=half(z['outer_radius_arcmin']),internal=half(z['inner_radius_arcmin']))

def eclipse_at_offset(eclipsed_arcmin,occulter_arcmin,latitude_arcmin,relative_motion_arcmin_day,offset_ghatika,*,mean_over_apparent=1):
    z=eclipse_magnitude(eclipsed_arcmin,occulter_arcmin,latitude_arcmin)
    a,b,y,v,t,k=map(q,(eclipsed_arcmin,occulter_arcmin,latitude_arcmin,relative_motion_arcmin_day,offset_ghatika,mean_over_apparent))
    if min(v,k)<=0:raise ValueError('positive motion and ratio required')
    koti=abs(t)*v*k/60;d=radical(koti*koti+y*y);outer=z['outer_radius_arcmin']
    return tag('SS.4.18 SS.4.19 SS.4.20 SS.4.21',koti_arcmin=koti,separation_arcmin=d,
               source_extent_lower=outer-d['upper'],source_extent_upper=outer-d['lower'],
               covered_lower=max(Q(0),min(a,b,outer-d['upper'])),covered_upper=max(Q(0),min(a,b,outer-d['lower'])))

def time_for_grasa(eclipsed_arcmin,occulter_arcmin,latitude_arcmin,relative_motion_arcmin_day,source_grasa_arcmin,*,mean_over_apparent=1):
    z=eclipse_magnitude(eclipsed_arcmin,occulter_arcmin,latitude_arcmin)
    y,v,g,k=map(q,(latitude_arcmin,relative_motion_arcmin_day,source_grasa_arcmin,mean_over_apparent));r=z['outer_radius_arcmin']
    if min(v,k)<=0 or not 0<=g<=r:raise ValueError('invalid desired source extent or motion')
    rad=(r-g)**2-y*y
    if rad<0:return unknown('negative radicand at supplied latitude',radicand=rad)
    return tag('SS.4.22 SS.4.23',offset_ghatika=radical(rad*(60/(v*k))**2),qualification='For fixed supplied latitude; use tabular refinement for changing latitude.')

def projection_digits(daylight_ghatika,unnata_ghatika,measures_arcmin):
    d,u=map(q,(daylight_ghatika,unnata_ghatika))
    if d<=0 or not 0<=u<=d/2:raise ValueError('unnata outside half-day')
    scale=3+2*u/d
    return tag('SS.4.26',arcmin_per_angula=scale,measures_angula=[q(x)/scale for x in measures_arcmin])

def historical_perceptibility(kind,covered_arcmin,diameter_arcmin,*,reading):
    a,d=map(q,(covered_arcmin,diameter_arcmin))
    if kind not in ('LUNAR','SOLAR') or not 0<=a<=d or d<=0 or reading not in ('RECEIVED_SANSKRIT','RANGANATHA'):
        raise ValueError('explicit kind, admissible extent and named reading required')
    lim=d/12 if kind=='LUNAR' else Q(3)
    rel='AT' if a==lim else 'BELOW' if a<lim else 'ABOVE'
    assertion='UNSPECIFIED'
    if a==0:assertion='NO_OBSCURATION'
    elif kind=='SOLAR' and a==lim:assertion='NOT_VISIBLE_AT_THRESHOLD'
    elif kind=='LUNAR' and a==lim:assertion='VISIBLE_AT_THRESHOLD' if reading=='RECEIVED_SANSKRIT' else 'NOT_VISIBLE_AT_THRESHOLD'
    return tag('SS.6.13',reading=reading,threshold_arcmin=lim,relation=rel,source_assertion=assertion,actual_visibility='UNKNOWN')

def eclipse_colour(kind,covered_fraction,stage,*,reading):
    f=q(covered_fraction)
    if kind not in ('LUNAR','SOLAR') or not 0<=f<=1 or stage not in ('INGRESS','MIDDLE','EGRESS') or reading not in ('RECEIVED_SANSKRIT','RANGANATHA'):
        raise ValueError('explicit reading, fraction and phase required')
    label='UNSPECIFIED'
    if f==0:label='NO_OBSCURATION'
    elif kind=='SOLAR':
        if reading=='RANGANATHA':label='BLACK'
    elif f==1:label='TAWNY'
    elif stage=='EGRESS' and (reading=='RECEIVED_SANSKRIT' or f>Q(3,4)):label='DARK_COPPER'
    elif f<Q(1,2):label='SMOKY'
    elif f>Q(1,2):label='BLACK'
    return tag('SS.6.23',reading=reading,source_colour=label,actual_colour='UNKNOWN')

def parallax_tabular(sun_deg,reference_deg,signed_drkksepa_jya,mean_relative_arcmin_day,witness,*,latitude_rule):
    k,v=q(signed_drkksepa_jya),q(mean_relative_arcmin_day)
    if abs(k)>R or v<=0 or latitude_rule not in ('MEAN_MOTION','DIVIDE_70','MULTIPLY_49'):raise ValueError('invalid source input')
    g=radical(R*R-k*k);sin=jy(q(sun_deg)-q(reference_deg),witness)
    c=4*sin/(R*R);x,y=sorted([c*g['lower'],c*g['upper']])
    n={'MEAN_MOTION':k*v/(15*R),'DIVIDE_70':k/70,'MULTIPLY_49':49*k/R}[latitude_rule]
    return tag('SS.5.7 SS.5.8 SS.5.9 SS.5.10 SS.5.11 SS.5.12',drggati_jya=g,lambana_ghatika_lower=x,lambana_ghatika_upper=y,
               avanati_arcmin=n,latitude_rule=latitude_rule,qualification='Declared signed dṛkkṣepa; no observer or contact-shift dependency inferred.')

def valana_tabular(observer_latitude_deg,hour_angle_deg,eclipsed_longitude_deg,witness):
    lat,t,l=map(q,(observer_latitude_deg,hour_angle_deg,eclipsed_longitude_deg))
    if abs(lat)>90:raise ValueError('latitude out of range')
    aksa=arc(-jy(t,witness)*jy(lat,witness)/R,witness)
    ayana=arc(1397*jy(l+90,witness)/R,witness)
    return tag('SS.4.24 SS.4.25',aksa_deg=aksa,ayana_deg=ayana,combined_deg=aksa+ayana,
               valana_signed_angula=jy(aksa+ayana,witness)/70,qualification='Traditional signed component approximation; supplied longitude frame.')

def rohini(longitude_deg,latitude_deg,*,reading):
    l,b=q(longitude_deg)%360,q(latitude_deg)
    if abs(b)>90 or reading not in ('RECEIVED_ORDINAL_BIN','RANGANATHA_POINT'):
        raise ValueError('choose declared longitude interpretation')
    # Commentary explicitly excludes latitudes farther south than Rohini.
    pred=(46<=l<47 and b<-2) if reading=='RECEIVED_ORDINAL_BIN' else (l==47 and -5<b<-2)
    return tag('SS.8.13',reading=reading,source_numeric_predicate=pred,physical_cart_intersection='UNKNOWN',
               qualification='Ordinal-bin interpretation vs commentary 17-degree point and southern bound; no star-boundary polygon supplied.')

def star_catalogue():
    z=s.star_catalogue()
    groups=[
        ('NORTHMOST','PURVA_PHALGUNI UTTARA_PHALGUNI PURVA_BHADRAPADA UTTARA_BHADRAPADA PURVA_ASADHA UTTARA_ASADHA VISAKHA ASVINI MRGASIRSA'),
        ('SECOND_WEST_FROM_NORTHWEST','HASTA'),('WESTMOST','SRAVISTHA'),
        ('MIDDLE','JYESTHA SRAVANA ANURADHA PUSYA'),('SOUTHMOST','BHARANI KRTTIKA MAGHA REVATI'),
        ('EASTMOST','ROHINI PUNARVASU MULA ASLESA'),('LARGEST','ARDRA CITRA SVATI ABHIJIT'),('REMAINING_GROUP_TEXT_ONLY','SATABHISA')]
    descriptors={n:d for d,names in groups for n in names.split()}
    assert len(descriptors)==28
    for star in z['junction_stars']:star['junction_star_description']=descriptors[star['name']]
    z['verse_ids']+=['SS.8.16','SS.8.17','SS.8.18','SS.8.19']
    z['qualification']='Polar catalogue and textual identification descriptors (Raṅganātha VIII.16–18 including continuation on VIII.19); no modern star IDs.'
    return z

def armillary(radius_angula,witness):
    r=q(radius_angula)
    if r<=0:raise ValueError('positive radius required')
    lons=[30,60,90,120,150,180,210,240,270,300,330,0]
    ds=[arc(1397*jy(l,witness)/R,witness) for l in lons]
    z=s.armillary(r,ds,witness)
    z.update(rings=['TWO_SUPPORT_GREAT_CIRCLES','EQUATOR','ECLIPTIC','LOCAL_HORIZON'],
             zodiac_divisions_deg=lons,ecliptic_obliquity_deg=arc(Q(1397),witness),
             zodiac_day_circle_indices=list(range(12)),
             construction_status='TEXTUAL_RING_LAYOUT',withheld_mechanism='UNKNOWN')
    return z

def clocks(sink_count,*,clear_sun=None):
    z=s.sr.water_clock(sink_count)
    z.update(water_clock_material='COPPER',water_clock_opening='BOTTOM',sinks_per_ahoratra=60,
             gnomon_time_use='CLEAR_DAY' if clear_sun is True else 'NOT_ESTABLISHED',vessel_calibration='UNKNOWN',
             verse_ids=['SS.13.16','SS.13.17','SS.13.19','SS.13.20','SS.13.21','SS.13.22','SS.13.23','SS.13.24'])
    return z

def polar_day(latitude_deg,declination_deg,witness):
    l,d=map(q,(latitude_deg,declination_deg))
    if abs(l)>90 or abs(d)>90:raise ValueError('invalid latitude or declination')
    if abs(l)==90:
        if d==0:return unknown('equinox at mathematical pole; no horizon convention specified')
        n=21600 if l*d>0 else 0
        return tag('SS.12.45 SS.12.46 SS.12.47 SS.12.48 SS.12.49 SS.12.50 SS.12.51',day_prana=n,night_prana=21600-n)
    if abs(d)>=90-abs(l) and l*d!=0:
        n=21600 if l*d>0 else 0
        return tag('SS.12.55 SS.12.56 SS.12.57 SS.12.58 SS.12.61 SS.12.62 SS.12.64 SS.12.66 SS.12.67',day_prana=n,night_prana=21600-n,at_boundary=abs(d)==90-abs(l))
    return s.cara(d,12*jy(l,witness)/jy(90-l,witness),witness)

def tabular_lunar_eclipse(mid_day,sun_deg,moon_deg,node_deg,sun_motion_arcmin_day,moon_motion_arcmin_day,node_motion_arcmin_day,witness,*,tolerance_ghatika='1/1000000000'):
    """IV.1–17, linear local bhukti and tabular latitude. Exact residual
    bracket for each contact seeded at syzygy; no physical ephemeris claim.
    Bisection refines the source contact equation, not a new source formula.
    """
    t,S,M,N,vs,vm,vn,tol=map(q,(mid_day,sun_deg,moon_deg,node_deg,sun_motion_arcmin_day,moon_motion_arcmin_day,node_motion_arcmin_day,tolerance_ghatika))
    if (M-S)%360!=180:return unknown('IV.6–9 requires declared exact opposition')
    if not 0<vs<vm or vn>0 or not Q(1,10**18)<=tol<=Q(1,100):raise ValueError('invalid signed source bhukti or bounded tolerance')
    ds=s.diameters(vs,vm)
    a=ds['moon_arcmin']; b=ds['shadow']['diameter_arcmin']
    if b is None:return unknown('no positive umbra in IV.4–5 model')
    v=vm-vs
    def lat(h):return 270*jy(M-N+(vm-vn)*h/3600,witness)/R
    beta=lat(Q(0));mag=eclipse_magnitude(a,b,beta)
    def refine(radius,side):
        # sign bracket anchored at syzygy; no seed makes no global assertion.
        def residual(h):return (h*v/60)**2+lat(side*h)**2-radius**2
        if residual(0)>0:return {'status':'NO_SEED'}
        if residual(0)==0:return {'status':'TANGENT','offset_ghatika_lower':Q(0),'offset_ghatika_upper':Q(0),'day_lower':t,'day_upper':t}
        lo=Q(0);hi=60*radius/v
        steps=0
        while hi-lo>tol and steps<256:
            m=(lo+hi)/2
            if residual(m)>0:hi=m
            else:lo=m
            steps+=1
        if hi-lo>tol:return unknown('refinement failed tolerance')
        x,y=sorted((side*lo,side*hi))
        return dict(status='BRACKETED',offset_ghatika_lower=x,offset_ghatika_upper=y,day_lower=t+x/60,day_upper=t+y/60,
                    inside_residual=residual(lo),outside_residual=residual(hi),iterations=steps)
    contacts={k:refine(mag[r],side) for k,r,side in [('external_first','outer_radius_arcmin',-1),('external_last','outer_radius_arcmin',1),('internal_first','inner_radius_arcmin',-1),('internal_last','inner_radius_arcmin',1)]}
    return tag('SS.4.1 SS.4.2 SS.4.3 SS.4.4 SS.4.5 SS.4.6 SS.4.7 SS.4.8 SS.4.9 SS.4.10 SS.4.11 SS.4.12 SS.4.13 SS.4.14 SS.4.15 SS.4.16 SS.4.17',
               status='SOURCE_CONTACT_BRACKETS',middle_day=t,latitude_arcmin=beta,diameters=ds,magnitude=mag,contacts=contacts,
               qualification='Local anchored contact equation, caller-supplied opposition and constant motions. No claim of unique global roots, actual visibility or modern eclipse prediction.')

OPERATORS={**s.OPERATORS,**{f.__name__:f for f in (eclipse_magnitude,eclipse_half_duration,eclipse_at_offset,time_for_grasa,projection_digits,historical_perceptibility,eclipse_colour,parallax_tabular,valana_tabular,rohini,star_catalogue,clocks,polar_day,tabular_lunar_eclipse)}}
# Keep the V4 armillary call signature available, add full ring topology separately.
OPERATORS['armillary_layout']=armillary

def projection_path(ingress,middle,egress,*,obscuration_digits=None,eclipsed_diameter_digits=None,eclipsing_diameter_digits=None):
    """VI.14–22 exact matsya center and radical circle intersection.
    Intersections are unordered; use the explicit stage-aware archived SS
    projection for arc selection (not a silent numerical branch choice).
    """
    def pt(x):
        if len(x)!=2:raise ValueError('two coordinates required')
        return tuple(map(q,x))
    a,b,c=map(pt,(ingress,middle,egress));u=(b[0]-a[0],b[1]-a[1]);v=(c[0]-a[0],c[1]-a[1])
    dot=lambda x,y:sum(i*j for i,j in zip(x,y))
    det=u[0]*v[1]-u[1]*v[0]
    if not det:return unknown('VI.14–16 collinear or repeated points')
    uu,vv=dot(u,u),dot(v,v);x=a[0]+(uu*v[1]-vv*u[1])/(2*det);y=a[1]+(u[0]*vv-v[0]*uu)/(2*det)
    radius2=(x-a[0])**2+(y-a[1])**2
    z=tag('SS.6.14 SS.6.15 SS.6.16 SS.6.17 SS.6.18 SS.6.19 SS.6.20 SS.6.21 SS.6.22',status='COMPUTED',center=[x,y],radius=radical(radius2))
    if obscuration_digits is not None:
        a,b,g=map(q,(eclipsed_diameter_digits,eclipsing_diameter_digits,obscuration_digits));d=(a+b)/2-g
        if min(a,b)<=0 or not 0<=g<=(a+b)/2:raise ValueError('source extent outside drawing domain')
        D=x*x+y*y
        if not D:z['intersection_status']='CONCENTRIC_UNDERDETERMINED' if d*d==radius2 else 'DISJOINT';return z
        scale=(d*d+D-radius2)/(2*D);h2=d*d/D-scale*scale
        if h2<0:z['intersection_status']='DISJOINT';return z
        z.update(intersection_status='TANGENT' if h2==0 else 'TWO_CANDIDATES',foot=[scale*x,scale*y],perpendicular_vector=[-y,x],perpendicular_multiplier=radical(h2))
    return z

OPERATORS['projection_path']=projection_path
