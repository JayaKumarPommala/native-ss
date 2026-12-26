"""SS09: source-execution integrity, without changing V8 numerical operators.

A group attempt is not a resolved group, and one operator is not all its
alternative algorithms. The full manifest and dependency guards expose these
differences; the archived V8 interface remains unchanged.
"""
import logging
from . import diagnostics as diag
from . import ss_v8 as old
from .chapter_registry import GROUPS,CHAPTERS
PROFILE='SS_SOURCE_RULES_V9'
LIMITS={'UNKNOWN','NOT_SUPPLIED','NOT_APPLICABLE','NO_SEED','GRAZING_UNRESOLVED',
        'POLAR_LIMIT','SOURCE_BOUNDARY_UNSPECIFIED','TREND_REQUIRED','ARC_CONTEXT_REQUIRED',
        'UNSPECIFIED_FOR_SLOW_DIRECT','SOURCE_LIMIT_OR_UNKNOWN','NO_POSITIVE_UMBRA'}
def limited(x):
    if not isinstance(x,dict):return False
    s=x.get('status')
    return (isinstance(s,str) and (s in LIMITS or s.startswith(('PARTIAL','UNRESOLVED','NOT_CERTIFIED')))) or (isinstance(x.get('source_result'),dict) and limited(x['source_result']))
def contains_limit(x, field=None):
    """Only an exact eclipse label in its own field is safe as a dependency."""
    if isinstance(x,dict):
        return limited(x) or any(contains_limit(value,key) for key,value in x.items())
    if isinstance(x,(list,tuple)):
        return any(contains_limit(value) for value in x)
    if x is None:
        return True
    if not isinstance(x,str):
        return False
    if (field,x) in (('classification','PARTIAL'),('candidate','PARTIAL_CANDIDATE')):
        return False
    return x in LIMITS or x.startswith(('PARTIAL','UNRESOLVED','NOT_CERTIFIED'))

def chapter_manifest(chapter=None):
    out=old.chapter_manifest(chapter)
    out['profile']=PROFILE
    out['registered_group_operation_links']=sum(len(f['operations']) for c in out['chapters'] for f in c['formula_groups'])
    out['qualification']='Executable register; group coverage, operation coverage and source/observation certification are distinct.'
    return out
def _execute(steps,chapters):
    if not isinstance(steps,list):raise ValueError('ordered list required')
    results={};seen=set(); records=[]
    def resolve(x):
        if isinstance(x,dict) and '$result' in x:
            if set(x)!={'$result','path'} or not isinstance(x['path'],list):raise ValueError('reference requires step ID and literal path array')
            sid=x['$result']
            if not isinstance(sid,str) or sid not in results:raise ValueError('reference must point to an earlier resolved step')
            y=results[sid]
            for key in x['path']:
                if limited(y):raise ValueError('reference crosses unresolved source result')
                if isinstance(y,dict) and isinstance(key,str) and key in y:y=y[key]
                elif isinstance(y,(list,tuple)) and type(key) is int and 0<=key<len(y):y=y[key]
                else:raise ValueError('invalid result reference path')
            if contains_limit(y, x['path'][-1] if x['path'] else None):
                raise ValueError('cannot use unresolved source result as input')
            return y
        if isinstance(x,dict):return {k:resolve(v) for k,v in x.items()}
        if isinstance(x,list):return [resolve(v) for v in x]
        return x
    def execute_step(step,info=None):
        if not isinstance(step,dict) or set(step)!={'id','chapter','formula_id','operation','arguments'}:raise ValueError('explicit step id, chapter, formula, operation and arguments required')
        sid,n,f,op,args=(step[k] for k in ('id','chapter','formula_id','operation','arguments'))
        if not isinstance(sid,str) or not sid or sid in seen:raise ValueError('unique nonempty step ID required')
        if type(n) is not int or n not in chapters or not isinstance(f,str) or f not in GROUPS or n not in GROUPS[f]['chapters'] or not isinstance(op,str) or op not in GROUPS[f]['operations'] or not isinstance(args,dict):
            raise ValueError('formula and operation must be registered in declared chapter')
        seen.add(sid)
        if info is not None:
            info.update(step_id=sid[:96],chapter=n,formula_id=f,operation=op,stage='dependency')
        resolved_args=resolve(args)
        if info is not None:
            info['stage']='operation'
        r=OPERATORS[op](**resolved_args)
        unknown=limited(r)
        if info is not None:
            info.update(top_level_limit=unknown,markers=list(diag.limit_paths(r,LIMITS)))
        if not unknown:results[sid]=r
        records.append(dict(id=sid,chapter=n,formula_id=f,operation=op,execution_status='SOURCE_LIMIT_OR_UNKNOWN' if unknown else 'EXECUTED_DECLARED_OPERATION',result=r))
    tracing=diag.LOG.isEnabledFor(logging.INFO)
    for index,step in enumerate(steps):
        if tracing:
            with diag.trace('step',index=index,stage='validation') as info:
                execute_step(step,info)
        else:
            execute_step(step)
    report=[]
    for n in chapters:
        required={f for f,g in GROUPS.items() if n in g['chapters']}
        required_ops={(f,op) for f in required for op in GROUPS[f]['operations']}
        attempts={(r['formula_id'],r['operation']) for r in records if r['chapter']==n}
        resolved_ops={(r['formula_id'],r['operation']) for r in records if r['chapter']==n and r['execution_status']=='EXECUTED_DECLARED_OPERATION'}
        failures={(r['formula_id'],r['operation']) for r in records if r['chapter']==n and r['execution_status']=='SOURCE_LIMIT_OR_UNKNOWN'}
        resolved={f for f,_ in resolved_ops};done={f for f,_ in attempts}
        report.append(dict(chapter=n,formula_groups=len(required),executed=len(done),resolved_groups=len(resolved),
            missing=sorted(required-done),source_limit_or_unknown=sorted({f for f,_ in failures}),
            full_declared_input_coverage=done==required,all_groups_have_resolved_result=resolved==required,
            operation_links=len(required_ops),attempted_operation_links=len(attempts),resolved_operation_links=len(resolved_ops),
            missing_operation_links=[list(x) for x in sorted(required_ops-attempts)],
            unresolved_attempts=[list(x) for x in sorted(failures)],
            all_operation_links_attempted=attempts==required_ops,all_operation_links_have_resolved_result=resolved_ops==required_ops))
    return dict(profile=PROFILE,chapters=report,steps=records,
        executed_unique_groups=len({r['formula_id'] for r in records}),
        all_requested_chapters_executed=all(c['full_declared_input_coverage'] for c in report),
        all_requested_groups_have_resolved_result=all(c['all_groups_have_resolved_result'] for c in report),
        all_requested_operation_links_attempted=all(c['all_operation_links_attempted'] for c in report),
        all_requested_operation_links_have_resolved_result=all(c['all_operation_links_have_resolved_result'] for c in report),
        independent_astronomical_accuracy='NOT_CERTIFIED',qualification='Resolved means a declared operation returned without a top-level source-limit status. Nested limits are guarded on result references. Neither full operation coverage nor source-derived fixture passing certifies all inputs or observations.')
def chapter_execute(chapter,steps):
    if type(chapter) is not int or chapter not in CHAPTERS:raise ValueError('chapter must be 1..14')
    return _execute(steps,[chapter])
def engine_execute(steps):return _execute(steps,list(CHAPTERS))
OPERATORS={**old.OPERATORS,**{f.__name__:f for f in (chapter_manifest,chapter_execute,engine_execute)}}
