"""SS XI pāta geometry, source arithmetic and bounded native event service.

No new positions, epochs or fit. Separate from AR48 (nitya yoga) and AR49
(Sayana longitude-sum crossing). Numerical scanning is not an exhaustive
grazing proof. Angles in degrees; native day = 60 nāḍīs.
"""
import math
from dataclasses import dataclass
from fractions import Fraction as F
from functools import lru_cache
from scipy.optimize import brentq, minimize_scalar

QUALIFICATION = ('SS XI.1–2,6–15,19 source-qualified equality and duration; '
                 'nominal native ayana and lunar latitude; bounded numerical '
                 'root sampling, not historical or exhaustive grazing certification')
FAMILIES = ('SS.MAHAPATA.VAIDHRITI','SS.MAHAPATA.VYATIPATA')
ANGLE_TOL=1e-9
TIME_TOL=1e-10


def _q(x):
    return F(str(x)) if isinstance(x,float) else F(x)


def _wrap(x):
    return (x+180)%360-180


def _sin(x):
    x=x%360
    return (0.,1.,0.,-1.)[int(x//90)] if x%90==0 else math.sin(math.radians(x))


def _asin(x):
    return math.degrees(math.asin(max(-1.,min(1.,x))))


def _unknown(reason,**fields):
    return {'status':'UNKNOWN','reason':reason,**fields}


@dataclass(frozen=True)
class PataSample:
    """Common tropical ecliptic longitudes and lunar latitude."""
    sun_deg:float
    moon_deg:float
    moon_latitude_deg:float
    obliquity_deg:float=24.
    def __post_init__(self):
        if (not all(map(math.isfinite,(self.sun_deg,self.moon_deg,self.moon_latitude_deg,
                                      self.obliquity_deg))) or
                abs(self.moon_latitude_deg)>90 or not 0<self.obliquity_deg<90):
            raise ValueError('finite positions, latitude and obliquity required')


def _ayana(lon):
    x=lon%360
    if abs(x-90)<=ANGLE_TOL or abs(x-270)<=ANGLE_TOL:return None
    return 'NORTHWARD' if x<90 or x>270 else 'SOUTHWARD'


def pata_configuration(sample,branch_window_deg=90.):
    """XI.1–2,6. Near-full vs near-half circle plus same/opposite ayana.

    Window is an explicitly declared numerical interpretation of 'near', not
    a numeric threshold from the text. Even at equality solstitial borders
    are not silently assigned to one course.
    """
    if not math.isfinite(branch_window_deg) or not 0<branch_window_deg<=90:
        raise ValueError('branch window must be in (0,90] degrees')
    a,b=(_ayana(x) for x in (sample.sun_deg,sample.moon_deg))
    total=(sample.sun_deg+sample.moon_deg)%360
    offsets=(abs(_wrap(total)),abs(_wrap(total-180)))
    if a is None or b is None:return _unknown('solstitial ayana boundary',
                                               sun_ayana=a,moon_ayana=b,sum_deg=total)
    if abs(offsets[0]-offsets[1])<=ANGLE_TOL:
        return _unknown('equidistant nominal sum branches',sun_ayana=a,moon_ayana=b,sum_deg=total)
    which=int(a!=b);near=min(offsets)
    z={'sun_ayana':a,'moon_ayana':b,'sum_deg':total,'nominal_sum_deg':which*180,
       'sum_offset_deg':_wrap(total-which*180),'branch_window_deg':branch_window_deg}
    if offsets[which]>branch_window_deg or offsets[which]>near:
        return {'status':'NOT_APPLICABLE','reason':'ayana/near-sum conditions disagree',**z}
    return {'status':'COMPUTED','kind':FAMILIES[which],**z}


def solve_mahapata(sample_at,start,end,*,step=F(1,8),declination_rule='SOURCE_ADDITIVE_LATITUDE',
                    branch_window_deg=90.,secondary_equator_window_deg=4.5,angle_tolerance_deg=ANGLE_TOL,source_declinations_at=None):
    """Find both signed equality branches, including same-sign sampled extrema.

    sample_at: callback from Fraction time to PataSample, or None for
    unavailable source geometry. Center ownership (low,high], reverse
    ordering. Unresolved missing samples/tangencies explicitly preserved.
    """
    a,b,step=map(_q,(start,end,step));lo,hi=sorted((a,b))
    if not 0<hi-lo<=366 or not 0<step<=F(1,4) or (hi-lo)/step>100000:
        raise ValueError('distinct bounded interval and step <= 0.25 day required')
    if (declination_rule!='SOURCE_ADDITIVE_LATITUDE' or source_declinations_at is None or not math.isfinite(branch_window_deg)
            or not 0<branch_window_deg<=90 or not math.isfinite(secondary_equator_window_deg)
            or not 0<secondary_equator_window_deg<=90 or not math.isfinite(angle_tolerance_deg)
            or not 0<angle_tolerance_deg<=1e-5):
        raise ValueError('geometry rule, branch window or tolerance invalid')
    grid=[lo+i*step for i in range(int((hi-lo)//step)+1)]
    if grid[-1]!=hi:grid.append(hi)
    @lru_cache(maxsize=8192)
    def point(t):
        x=sample_at(t)
        if x is None:return None
        return (x,*source_declinations_at(t))
    vals=[point(t) for t in grid]
    unresolved=[];rejected=[];out=[]
    if any(x is None for x in vals):
        unresolved.extend({'jd':t,'reason':'source geometry unavailable'} for t,x in zip(grid,vals) if x is None)

    for branch in (1,-1):
        def residual(t):
            x=point(t)
            if x is None:raise LookupError('source geometry unavailable inside bracket')
            return x[1]-branch*x[2]
        y=[None if x is None else x[1]-branch*x[2] for x in vals]
        roots=[]
        def root(x0,x1,method):
            if x0==x1:
                roots.append((x0,method));return
            try:
                r=brentq(lambda d:residual(x0+_q(d)),0.,float(x1-x0),xtol=TIME_TOL)
                roots.append((min(x1,x0+_q(r)),method))
            except (LookupError,ValueError) as ex:
                unresolved.append({'bracket':(x0,x1),'relation':branch,'reason':str(ex)})
        for i,(t,v) in enumerate(zip(grid,y)):
            if v is None:continue
            if i and y[i-1] is not None and y[i-1]*v<0:root(grid[i-1],t,'sign_bracket')
            elif abs(v)<=angle_tolerance_deg:
                # A flat/near-flat equality interval or an isolated
                # interior tangency is not a certified occurrence. Endpoint
                # numerical equality is retained for half-open ownership.
                before=y[i-1] if i else None
                after=y[i+1] if i+1<len(y) else None
                near=lambda z:z is not None and abs(z)<=angle_tolerance_deg
                if near(before) or near(after):
                    if i and not near(before):
                        unresolved.append({'jd':t,'relation':branch,'reason':'near-flat equality interval'})
                    elif i==0:
                        unresolved.append({'jd':t,'relation':branch,'reason':'near-flat equality interval'})
                elif before is not None and after is not None and before*after>0:
                    unresolved.append({'jd':t,'relation':branch,'reason':'possible sampled tangency'})
                else:root(t,t,'sample_equality')
        # Search sampled local extrema even when both neighbours have the
        # same sign: two roots can lie inside a single nominal cell.
        for i in range(1,len(grid)-1):
            l,v,r=y[i-1:i+2]
            if None in (l,v,r) or not ((v<l and v<r) or (v>l and v>r)):continue
            if l*r<=0 or l*v<=0 or v*r<=0:continue
            x0,x1=grid[i-1],grid[i+1]
            sign=1 if v<l and v<r else -1
            try:
                z=minimize_scalar(lambda d:sign*residual(x0+_q(d)),bounds=(0.,float(x1-x0)),
                                  method='bounded',options={'xatol':TIME_TOL})
                if not z.success:raise LookupError('extremum refinement failed')
                x=x0+_q(z.x);w=residual(x)
                if l*w<0 and r*w<0:
                    root(x0,x,'sampled_extremum_bracket');root(x,x1,'sampled_extremum_bracket')
                elif abs(w)<=angle_tolerance_deg:
                    unresolved.append({'jd':x,'relation':branch,'reason':'possible tangency; no sign-changing bracket'})
            except (LookupError,ValueError) as ex:
                unresolved.append({'bracket':(x0,x1),'relation':branch,'reason':str(ex)})
        last=None
        for t,method in sorted(roots):
            if not lo<t<=hi:continue
            if last is not None and abs(float(t-last))<=TIME_TOL*4:continue
            last=t
            x,ds,dm=point(t);cfg=pata_configuration(x,branch_window_deg)
            z={'jd':t,'middle_jd':t,'declination_relation':branch,
               'sun_declination_deg':ds,'moon_declination_deg':dm,
               'residual_deg':ds-branch*dm,'sun_tropical_deg':x.sun_deg%360,
               'moon_tropical_deg':x.moon_deg%360,
               'moon_latitude_deg':x.moon_latitude_deg,'obliquity_deg':x.obliquity_deg,
               'method':method,'configuration':cfg}
            if abs(z['residual_deg'])>angle_tolerance_deg:
                unresolved.append({**z,'reason':'root residual outside tolerance'});continue
            if cfg['status']=='NOT_APPLICABLE':rejected.append(z);continue
            if cfg['status']!='COMPUTED':
                unresolved.append({**z,'reason':cfg['reason']});continue
            expected=(1 if cfg['kind']==FAMILIES[1] else -1)
            # XI.19 permits a secondary signed branch in the same
            # near-equatorial episode: do not reassign its family by sign.
            # Elsewhere the alternative signed equations generate unrelated
            # conjunction/opposition equalities. Explicit numerical screening
            # convention: the source does not quantify 'near the equator'.
            if branch!=expected and max(abs(ds),abs(dm))>secondary_equator_window_deg:
                rejected.append({**z,'reason':'secondary branch outside declared near-equator window'})
                continue
            out.append({**z,'kind':cfg['kind'],'branch_role':'PRIMARY' if branch==expected else 'SECONDARY',
                        'status':'COMPUTED'})
    out.sort(key=lambda x:x['jd'])
    # Merge exactly coincident equatorial roots, preserving both relations.
    merged=[]
    for z in out:
        if (merged and z['kind']==merged[-1]['kind'] and
                abs(float(z['jd']-merged[-1]['jd']))<=TIME_TOL*4 and
                abs(z['sun_declination_deg'])<=angle_tolerance_deg and
                abs(z['moon_declination_deg'])<=angle_tolerance_deg and
                z['declination_relation']!=merged[-1]['declination_relation']):
            prev=merged[-1];prev['declination_relations']=(-1,1);prev['branch_role']='EQUATORIAL_COINCIDENCE'
        else:merged.append(z)
    if a>b:merged.reverse();rejected.sort(key=lambda x:x['jd'],reverse=True)
    else:rejected.sort(key=lambda x:x['jd'])
    return {'status':'UNKNOWN' if all(v is None for v in vals) else 'PARTIAL' if unresolved else 'COMPUTED','events':merged,'unresolved':unresolved,
            'rejected_configurations':rejected,'ownership':'(low,high]',
            'declination_rule':declination_rule,'branch_window_deg':branch_window_deg,
            'secondary_equator_window_deg':secondary_equator_window_deg,
            'step_days':step,'qualification':QUALIFICATION,'completeness':'SAMPLED_NOT_CERTIFIED'}
