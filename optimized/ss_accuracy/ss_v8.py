"""SS08: chapter-level native execution, exact declared local eclipse workflow.

The immutable V4–V7 operators are retained. V8 adds a local tabular V.9,
V.13–17 solar contact workflow with explicit observer geometry and a
chapter/engine execution registry. All numerical tolerances are declared
solver choices, never claimed as astronomical observation error.
"""
from fractions import Fraction as Q
from . import ss_v7 as old,ss_v5 as v5,ss_only as s,exact as e
from .ss_only import q,jy,R,tag,unknown
from .chapter_registry import GROUPS,CHAPTERS
PROFILE='SS_SOURCE_RULES_V8'

def tabular_solar_eclipse(true_middle_day,sun_deg,moon_deg,node_deg,
        sun_motion_arcmin_day,moon_motion_arcmin_day,node_motion_arcmin_day,
        reference_deg,reference_motion_deg_day,signed_drkksepa_jya,mean_relative_arcmin_day,
        witness,*,latitude_rule,tolerance_ghatika='1/1000000000',max_iterations=128,window_ghatika=30):
    """SS V.7–17, local constant-bhukti model and declared observer inputs.
    Reference longitude evolves linearly and dṛkkṣepa is held fixed by caller.
    At exact geocentric conjunction, middle solves T=−L(T). V.13 latitude
    half-durations are recomputed first on the apparent-middle anchor.
    V.14–17 then recomputes L on the geocentric ± frozen-half anchor.
    Signed L is the V.8 quantity; time correction is −L. Radical brackets
    and finite residuals describe this model only, not a global eclipse.
    """
    t,S,M,N,vs,vm,vn,ref,vr,k,mean,tol,window=map(q,(true_middle_day,sun_deg,moon_deg,node_deg,
        sun_motion_arcmin_day,moon_motion_arcmin_day,node_motion_arcmin_day,reference_deg,
        reference_motion_deg_day,signed_drkksepa_jya,mean_relative_arcmin_day,tolerance_ghatika,window_ghatika))
    if (M-S)%360!=0:return unknown('V.9 requires declared exact geocentric conjunction')
    if not 0<vs<vm or vn>0 or not 0<mean or abs(k)>R or not Q(1,10**18)<=tol<=Q(1,100) or not 0<window<=60:
        raise ValueError('valid positive relative motion, signed node, observer and bounded numerical tolerance required')
    n=e.integer(max_iterations,'max_iterations')
    if not 1<=n<=512:raise ValueError('1..512 iterations required')
    ds=s.diameters(vs,vm)
    a,b=ds['sun_arcmin'],ds['moon_arcmin'];v=vm-vs
    def pq(h):
        z=v5.parallax_tabular(S+vs*h/3600,ref+vr*h/60,k,mean,witness,latitude_rule=latitude_rule)
        return -z['lambana_ghatika_upper'],-z['lambana_ghatika_lower'],z['avanati_arcmin']
    def beta(h):
        return 270*jy(M-N+(vm-vn)*h/3600,witness)/R+pq(h)[2]
    def round24(x):return Q(round(x*10**24),10**24)
    def iterate(seed,fn,stage):
        h=seed
        for i in range(1,n+1):
            if abs(h)>window:return unknown('candidate outside declared window',stage=stage,iterations=i)
            interval=fn(h)
            if interval is None:return unknown('negative contact radicand',stage=stage,iterations=i)
            lo,hi=interval;new=round24((lo+hi)/2)
            if abs(new)>window:return unknown('candidate outside declared window',stage=stage,iterations=i)
            check=fn(new)
            if check is not None:
                residual=max(abs(new-check[0]),abs(new-check[1]))
                if residual<=tol:
                    return dict(status='CONVERGED',stage=stage,offset_ghatika=new,residual_bound_ghatika=residual,iterations=i)
            h=new
        return unknown('fixed-point procedure did not meet declared residual tolerance',stage=stage,iterations=n)
    middle=iterate(Q(0),lambda h:pq(h)[:2],'V9_MIDDLE')
    base=dict(true_middle_day=t,diameters=ds,middle_iteration=middle,declared_observer_model='FIXED_DRKKSEPA_LINEAR_REFERENCE',latitude_rule=latitude_rule,
        completeness='LOCAL_ANCHORED_PROCEDURE_ONLY',actual_visibility='UNKNOWN',astronomical_certification='NOT_OBSERVATIONALLY_CERTIFIED')
    if middle['status']!='CONVERGED':return unknown('middle iteration failed',**base,contacts={})
    mh=middle['offset_ghatika'];bm=beta(mh);mag=v5.eclipse_magnitude(a,b,bm)
    base.update(apparent_middle_day=t+mh/60,apparent_middle_offset_ghatika=mh,apparent_latitude_arcmin=bm,magnitude=mag)
    if mag['classification']=='NONE':return tag('SS.5.7 SS.5.9 SS.5.12 SS.5.13',status='NONE_AT_DECLARED_MIDDLE',**base,contacts={})
    if mag['classification']=='TANGENT':return unknown('grazing at declared middle',**base,contacts={})
    levels=[('external',mag['outer_radius_arcmin'])]
    if b>a and abs(bm)<mag['inner_radius_arcmin']:levels.append(('internal_total',mag['inner_radius_arcmin']))
    results={};details={}
    for label,radius in levels:
        for side,sname in [(-1,'first'),(1,'last')]:
            def lat_half(h):
                if h<0 or abs(mh+side*h)>window:return None
                r=radius*radius-beta(mh+side*h)**2
                if r<0:return None
                z=v5.radical(r*(60/v)**2);return z['lower'],z['upper']
            seed=lat_half(Q(0));key=label+'_'+sname
            lev=iterate((seed[0]+seed[1])/2,lat_half,'V13_LATITUDE_HALF') if seed else unknown('no contact seed')
            if lev['status']!='CONVERGED':
                details[key]={'latitude_iteration':lev};continue
            half=lev['offset_ghatika']
            if half<=0:details[key]={'latitude_iteration':lev,'status':'GRAZING_UNRESOLVED'};continue
            anchor=side*half
            def longitude(h):
                low,high,_=pq(h);return anchor+low,anchor+high
            lon=iterate(mh+anchor,longitude,'V14_17_LONGITUDE_CONTACT')
            details[key]={'latitude_iteration':lev,'longitude_iteration':lon,'geocentric_anchor_ghatika':anchor}
            if lon['status']!='CONVERGED':continue
            h=lon['offset_ghatika'];shift=h-anchor;diff=side*(shift-mh)
            # V.17 addition on crossing into the opposite hemisphere;
            # reverse crossing is not silently forced into the prescription.
            if mh*shift<0 and diff<0:
                details[key]['status']='REVERSE_HEMISPHERE_SOURCE_CONFLICT';continue
            if side*(h-mh)<=0:
                details[key]['status']='CONTACT_ORDER_UNRESOLVED';continue
            results[key]=dict(day=t+h/60,offset_ghatika=h,latitude_half_ghatika=half,
                longitude_correction_ghatika=diff,rule='V17_SUM' if mh*shift<0 else 'V15_16_SIGNED_DIFFERENCE',
                residual_bound_ghatika=lon['residual_bound_ghatika'])
    expected={label+'_'+sn for label,_ in levels for sn in ('first','last')}
    if expected==set(results) and 'internal_total_first' in results:
        times=[results[x]['day'] for x in ('external_first','internal_total_first','internal_total_last','external_last')]
        if times!=sorted(times):return unknown('contact order inconsistent',**base,contacts=results,contact_details=details)
    return tag('SS.5.7 SS.5.8 SS.5.9 SS.5.10 SS.5.11 SS.5.12 SS.5.13 SS.5.14 SS.5.15 SS.5.16 SS.5.17',
        status='SOURCE_LOCAL_CONTACTS' if expected==set(results) else 'PARTIAL_CONTACTS_UNRESOLVED',
        **base,contacts=results,contact_details=details,
        qualification='Input geometry and local linear rates are declared; exact tabular interpolation and bounded fixed-point residuals do not establish physical accuracy or global contact completeness.')

def chapter_manifest(chapter=None):
    """All registered chapters or one chapter; preserve multi-chapter links."""
    if chapter is not None and (type(chapter) is not int or chapter not in CHAPTERS):raise ValueError('chapter must be 1..14')
    chapters=[chapter] if chapter is not None else list(CHAPTERS)
    return {'profile':PROFILE,'chapters':[dict(chapter=n,name=CHAPTERS[n],formula_groups=[
        dict(formula_id=f,verse_ids=list(g['verse_ids']),operations=list(g['operations']),scope=g['scope'])
        for f,g in GROUPS.items() if n in g['chapters']]) for n in chapters],
        'unique_formula_groups':len({f for f,g in GROUPS.items() if any(n in g['chapters'] for n in chapters)}),
        'qualification':'Executable group registry, not all Sanskrit verse authentication or independent sky certification.'}

def _run_steps(steps,chapters):
    if not isinstance(steps,list):raise ValueError('ordered list of formula requests required')
    results={}; covered=set(); records=[]
    def resolve(x):
        if isinstance(x,dict) and '$result' in x:
            if set(x)!={'$result','path'} or not isinstance(x['path'],list):raise ValueError('reference requires step ID and literal path array')
            sid=x['$result']
            if not isinstance(sid,str) or sid not in results:raise ValueError('reference must point to an earlier successful step')
            y=results[sid]
            for key in x['path']:
                if isinstance(y,dict) and isinstance(key,str) and key in y:y=y[key]
                elif isinstance(y,(tuple,list)) and type(key) is int and 0<=key<len(y):y=y[key]
                else:raise ValueError('invalid result reference path')
            if isinstance(y,dict) and y.get('status')=='UNKNOWN':raise ValueError('cannot use unresolved source result as input')
            return y
        if isinstance(x,dict):return {k:resolve(v) for k,v in x.items()}
        if isinstance(x,list):return [resolve(v) for v in x]
        return x
    for step in steps:
        if not isinstance(step,dict) or set(step)!={'id','chapter','formula_id','operation','arguments'}:raise ValueError('explicit step id, chapter, formula, operation and arguments required')
        sid,n,f,op,args=(step[k] for k in ('id','chapter','formula_id','operation','arguments'))
        if not isinstance(sid,str) or not sid or sid in results or any(r['id']==sid for r in records):raise ValueError('unique nonempty step ID required')
        if type(n) is not int or n not in chapters or not isinstance(f,str) or f not in GROUPS or n not in GROUPS[f]['chapters'] or not isinstance(op,str) or op not in GROUPS[f]['operations'] or not isinstance(args,dict):
            raise ValueError('formula and operation must be registered in the declared chapter')
        r=OPERATORS[op](**resolve(args))
        # Unknown stays visible and cannot feed subsequent steps; computed
        # means the implementation returned, not that observation was verified.
        raw_status=r.get('status') if isinstance(r,dict) else None
        unresolved=raw_status in ('UNKNOWN','PARTIAL_CONTACTS_UNRESOLVED','SOURCE_BOUNDARY_UNSPECIFIED','TREND_REQUIRED','ARC_CONTEXT_REQUIRED')
        covered.add((n,f));record=dict(id=sid,chapter=n,formula_id=f,operation=op,
           execution_status='SOURCE_LIMIT_OR_UNKNOWN' if unresolved else 'EXECUTED_DECLARED_OPERATION',result=r)
        records.append(record)
        if not unresolved:results[sid]=r
    report=[]
    for n in chapters:
        required={f for f,g in GROUPS.items() if n in g['chapters']}
        done={f for ch,f in covered if ch==n}
        unresolved={r['formula_id'] for r in records if r['chapter']==n and r['execution_status']=='SOURCE_LIMIT_OR_UNKNOWN'}
        report.append(dict(chapter=n,formula_groups=len(required),executed=len(done),missing=sorted(required-done),
                           source_limit_or_unknown=sorted(unresolved),full_declared_input_coverage=done==required))
    return dict(profile=PROFILE,chapters=report,executed_unique_groups=len({f for _,f in covered}),steps=records,
                all_requested_chapters_executed=all(c['full_declared_input_coverage'] for c in report),
                independent_astronomical_accuracy='NOT_CERTIFIED',qualification='Only caller-declared inputs and native source operations are executed. Partial or missing data is never invented.')

def chapter_execute(chapter,steps):
    if type(chapter) is not int or chapter not in CHAPTERS:raise ValueError('chapter must be 1..14')
    return _run_steps(steps,[chapter])

def engine_execute(steps):
    return _run_steps(steps,list(CHAPTERS))

OPERATORS={**old.OPERATORS,**{f.__name__:f for f in (tabular_solar_eclipse,chapter_manifest,chapter_execute,engine_execute)}}
