"""SS VI.14–22 drawing proof and Raṅganātha source qualifications.

No observations are synthesized. All prior result fields remain untouched.
"""
from fractions import Fraction as Q
from . import resolution17, ss_v6, ss_v7, r94_workflows as r94
from math import factorial


def no_inner_circle(ingress,middle,egress,eclipsed_radius,eclipsing_radius):
    """Prove disjointness of the whole circumcircle and inner-contact circle.

    Rational replay of the three points of the SS matsya construction.
    Strict inequality only; equality/tangency and a possibly intersecting
    circle remain open. Proof is for supplied planar drawing coordinates.
    """
    def point(a):
        if not isinstance(a,(list,tuple)) or len(a)!=2:
            raise ValueError('two-coordinate point required')
        return tuple(Q(str(x)) for x in a)
    a,b,c=map(point,(ingress,middle,egress))
    r,R=Q(str(eclipsed_radius)),Q(str(eclipsing_radius))
    if min(r,R)<=0:raise ValueError('positive radii required')
    if R<r:return dict(status='TOTAL_DARKNESS_NOT_POSSIBLE',verse_ids=['SS.6.20','SS.6.21','SS.6.22'])
    u=(b[0]-a[0],b[1]-a[1]);v=(c[0]-a[0],c[1]-a[1])
    norm=lambda z:sum(x*x for x in z)
    det=2*(u[0]*v[1]-u[1]*v[0])
    if det==0:return dict(status='COLLINEAR_OR_COINCIDENT')
    uu,vv=norm(u),norm(v)
    offset=((uu*v[1]-vv*u[1])/det,(u[0]*vv-v[0]*uu)/det)
    center=(a[0]+offset[0],a[1]+offset[1])
    D2,R2=norm(center),norm(offset)
    d=R-r
    x=D2+R2-d*d
    margin=x*x-4*D2*R2
    return dict(status='NO_INNER_CONTACT_ON_CIRCUMCIRCLE' if x>0 and margin>0 else 'NOT_EXCLUDED',
                center=center,center_distance_squared=D2,path_radius_squared=R2,
                inner_contact_radius=d,comparison_left=x,strict_squared_margin=margin,
                verse_ids=['SS.6.14','SS.6.15','SS.6.16','SS.6.20','SS.6.21','SS.6.22'],
                qualification='Exact rational geometry of supplied drawing points; not a temporal or observed contact proof.')


# Rational bounds for the existing continuous R94 lunar reconstruction.
PI_LO=Q('3.14159265358979323846264338327950288')
PI_HI=PI_LO+Q(1,10**35)


def sin_abs_bounds(angle):
    """Absolute sine of a rational degree angle, enclosed by alternating series."""
    a=angle%180
    a=min(a,180-a)
    lo,hi=a*PI_LO/180,a*PI_HI/180
    def series(x,n):
        return sum((-1)**k*x**(2*k+1)/factorial(2*k+1) for k in range(n))
    return max(Q(0),series(lo,6)),Q(1) if hi>PI_LO/2 else min(Q(1),series(hi,7))


def lunar_inner_time_bound(mid,diameter,occulter,relative_motion):
    """IV.12–15: exclude all internal roots in the existing R94 contact model.

    Any root requires |offset day| <= inner_radius / frozen relative motion.
    Bound the lunar-node angle across that entire interval from the exact
    mean phases and a derivative bound for the inherited continuous manda.
    This is a model proof, not an observation or a proof for other profiles.
    """
    t=Q(mid);a,b,v=map(lambda x:Q(str(x)),(diameter,occulter,relative_motion))
    if min(a,b,v)<=0:raise ValueError('positive diameters and relative motion required')
    radius=abs(a-b)/2
    dt=radius/v
    M,A,N=(r94.phase_from_creation(r94.KEYS[k],r94.KALI_DAYS+t-r94.EPOCH) for k in ('Moon','Moon.apsis','Rahu'))
    an=(M-A)%360
    slo,shi=sin_abs_bounds(an)
    # |sin| <= 1; asin derivative <= 100/99 for 32/360 < 0.1.
    u=lambda x:(32-x/3)*x/360
    c0=u(slo)*180/PI_HI
    c1=u(shi)*Q(100,99)*180/PI_LO
    if an>=180:c0,c1=-c1,-c0
    Ldot,Adot,Ndot=(r94.RATES[k] for k in ('Moon','Moon.apsis','Rahu'))
    slope=abs(Ldot-Ndot)+Q(32,360)*Q(100,99)*abs(Ldot-Adot)
    low,high=M-N-c1-slope*dt,M-N-c0+slope*dt
    if low//180!=high//180:lower=Q(0)
    else:lower=270*min(sin_abs_bounds(low)[0],sin_abs_bounds(high)[0])
    # Report directed decimal bounds (floor/ceil) for a compact wire result.
    scale=10**12
    floor=lambda x:Q(x*scale//1,scale)
    ceil=lambda x:-floor(-x)
    return dict(status='PROVEN_NO_TEMPORAL_INNER_CONTACT' if lower>radius else 'NOT_EXCLUDED',
                half_window_days=ceil(dt),inner_radius_arcmin=radius,
                latitude_lower_bound_arcmin=floor(lower),angle_low_deg=floor(low),angle_high_deg=ceil(high),
                verse_ids=['SS.2.56','SS.4.12','SS.4.13','SS.4.14','SS.4.15'],
                qualification='Bound for inherited R94 continuous lunar model and frozen supplied dimensions and motion.')

def event_evidence(event):
    p=event.get('projection',{}); path=p.get('path',{}); cir=p.get('circles',{})
    out={}
    if event.get('kind')=='lunar' and all(k in event for k in ('syzygy','eclipsed_diameter_arcmin','eclipsing_diameter_arcmin','relative_arcmin_per_day')):
        out['inner_time']=lunar_inner_time_bound(event['syzygy'],event['eclipsed_diameter_arcmin'],
            event['eclipsing_diameter_arcmin'],event['relative_arcmin_per_day'])
    if path.get('status')=='COMPUTED' and path.get('path_type')=='CIRCLE_ARC':
        out['inner_drawing']=no_inner_circle(path['ingress'],path['middle'],path['egress'],
                                           cir['eclipsed_radius'],cir['eclipsing_radius'])
    out['daylight_exclusions']=[stage for stage,s in event.get('stages',{}).items()
        if s.get('day_context',{}).get('center_geometric_horizon')=='BELOW'
        and s['day_context'].get('reason')=='IV.26 time-altitude below geometric horizon']
    # Raṅganātha VI.23 explicitly gives the eclipsed solar part as black.
    # Use linear source extent from each actual stage, preserving uncertainty
    # at contact and not supplying a label for zero obscuration.
    histories=event.get('historical_stages',{})
    colours={}
    for stage in histories:
        # Stage obscuration is the authoritative numerical input.
        m=event.get('stage_obscuration',{}).get(stage,{})
        covered=m.get('clamped_obscuration_arcmin') if isinstance(m,dict) else None
        if covered is None:continue
        diam=event['eclipsed_diameter_arcmin']
        if not 0<=covered<=diam:continue
        colours[stage]=ss_v6.colour_rule(event['kind'].upper(),Q(str(covered))/Q(str(diam)),
                                         stage.upper(),reading='RANGANATHA')
    out['commentary_colour']=colours
    return out


def review(step,context=None):
    result=resolution17.review(step,context)
    op=step['operation']
    original=result['original']['result']
    evidence={}
    if op=='r94_eclipse_pipeline':
        evidence['events']=[event_evidence(e) for e in original.get('source_result',{}).get('events',[])]
    if op in ('armillary_layout','armillary_construction','clock_register','clock_instrument_model'):
        evidence['withheld_drive']={'disposition':'EXPLICITLY_WITHHELD_BY_SS','verse_ids':['SS.13.17'],
                                   'commentary':'Ranganatha, Gudharthaprakashaka, printed p.359'}
    if op in ('clock_register','clock_instrument_model'):
        bowl=ss_v7.kapalaka_calibration(step['arguments']['sink_count'])
        evidence['clock_recipe']=dict(water_mass_per_full_sink_pala=bowl['vessel']['capacity_water_mass_pala'],
                                      target_day_fraction=bowl['calibration_target_per_sink_declared_day'],
                                      verse_ids=['SS.13.23'],volume_and_bore_unspecified=True)
    issues=[]
    for i in result['issues']:
        path=i['path']; status=i['disposition']; disposition=status
        if path.endswith(('.withheld_mechanism','.withheld_self_motion','.secret_motion')) and 'withheld_drive' in evidence:
            disposition='EXPLICITLY_WITHHELD_BY_SS'
        elif path=='$.vessel_calibration' and 'clock_recipe' in evidence:
            disposition='SOURCE_RECIPE_IMPLEMENTED'
        elif '.events[' in path and 'events' in evidence:
            import re
            m=re.search(r'^\$\.source_result\.events\[(\d+)\]\.(.*)$',path)
            if m:
                ev=evidence['events'][int(m.group(1))];suffix=m.group(2)
                if ev.get('inner_drawing',{}).get('status')=='NO_INNER_CONTACT_ON_CIRCUMCIRCLE' and suffix in (
                    'projection.internal_contacts.status','projection.internal_contacts.detail.status',
                    'internal_contact_consistency.drawing_inner_status'):
                    disposition='PROVEN_NO_DRAWING_INNER_CONTACT'
                if ev.get('inner_time',{}).get('status')=='PROVEN_NO_TEMPORAL_INNER_CONTACT' and suffix in (
                    'source_event.durations.internal_first.status','source_event.durations.internal_last.status'):
                    disposition='PROVEN_NO_TEMPORAL_INNER_CONTACT'
                if any(suffix==f'stages.{stage}.day_context.status' for stage in ev['daylight_exclusions']):
                    disposition='BELOW_HORIZON_DRAWING_NOT_APPLICABLE'
        # Source-stream events retain duplicate diagnostics. Pair by exact syzygy.
        if i['marker']=='NO_SEED' and path.startswith('$.source_result.source_streams.lunar.events['):
            import re
            m=re.fullmatch(r'\$.source_result.source_streams.lunar.events\[(\d+)\].durations.internal_(?:first|last).status',path)
            if m:
                source=original['source_result']
                syzygy=source['source_streams']['lunar']['events'][int(m.group(1))]['syzygy']
                for event,ev in zip(source['events'],evidence['events']):
                    if event['kind']=='lunar' and event['syzygy']==syzygy and ev.get('inner_time',{}).get('status')=='PROVEN_NO_TEMPORAL_INNER_CONTACT':
                        disposition='PROVEN_NO_TEMPORAL_INNER_CONTACT'
        issues.append(dict(i,disposition18=disposition))
    terminal={'VALID_EXCLUDED_CANDIDATE','VALID_NEGATIVE_RADICAND','OUTSIDE_DECLARED_SCOPE',
              'EXPLICITLY_WITHHELD_BY_SS','SOURCE_RECIPE_IMPLEMENTED',
              'PROVEN_NO_DRAWING_INNER_CONTACT','PROVEN_NO_TEMPORAL_INNER_CONTACT','BELOW_HORIZON_DRAWING_NOT_APPLICABLE'}
    result.update(issues=issues,source_evidence=evidence,
                  remaining_issue_count=sum(i['disposition18'] not in terminal for i in issues),
                  source_calculation_open_count=sum(i['disposition18'] not in terminal|{'INDEPENDENT_OBSERVATION_REQUIRED'} for i in issues),
                  source_disposition18='COMPLETE_WITH_DECLARED_SOURCE_BOUNDARY' if all(i['disposition18'] in terminal for i in issues)
                  else 'OPEN_EVIDENCE_OR_INPUTS_REMAIN')
    return result


PROFILE='SS_SOURCE_REVIEW_V18'
OPERATORS={'review':review,'no_inner_circle':no_inner_circle,'lunar_inner_time_bound':lunar_inner_time_bound}
