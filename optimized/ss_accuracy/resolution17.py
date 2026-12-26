"""Source result dispositions and optional SS-native construction inputs."""
from fractions import Fraction as Q
from . import resolution, ss_v7, ss_only, planet_rules, exact


def native_paths(elapsed_days,witness,motion_radius):
    """XIII ring layout using II.56–57 frozen latitude amplitudes.

    For a declared instant the final śīghra hypotenuse is held fixed.
    This is a drawing parameter, not an assertion of rigid orbital planes.
    """
    paths={}
    for body in ('MOON','MERCURY','VENUS','MARS','JUPITER','SATURN'):
        p=ss_only.planet_state(elapsed_days,body,witness,motion_radius=motion_radius)
        h=exact.RADIUS if body=='MOON' else p['stages']['fourth_sighra']['hypotenuse_approx']
        paths[body]=dict(node_deg=p['corrected_node_deg'],
                         inclination_deg=Q(planet_rules.BETA[body])*exact.RADIUS/(60*h))
    return paths


def disposition(issue,operation):
    """Keep the historical warning visible and distinguish its consequence."""
    path,marker,category=issue['path'],issue['marker'],issue['category']
    if category=='EXCLUDED' and marker=='NOT_APPLICABLE':
        return 'VALID_EXCLUDED_CANDIDATE'
    if operation=='eclipse_half_duration' and marker=='NO_SEED':
        return 'VALID_NEGATIVE_RADICAND'
    if category=='OUTSIDE_SS':
        return 'OUTSIDE_DECLARED_SCOPE'
    if category=='CALIBRATION':
        return 'SOURCE_RECIPE_AVAILABLE'
    if category=='INPUT':
        return 'DECLARED_INPUT_REQUIRED'
    if category=='OBSERVATION':
        return 'INDEPENDENT_OBSERVATION_REQUIRED'
    if category=='SOURCE_BOUNDARY':
        return 'SOURCE_TEXT_LIMIT'
    if category=='GEOMETRY':
        return 'GEOMETRY_BRANCH_OPEN'
    return 'UNREVIEWED'


def review(step,context=None):
    ctx={} if context is None else context
    if not isinstance(ctx,dict):
        raise ValueError('context must be an object')
    op=step['operation']
    derivation=None
    ctx=dict(ctx)
    if 'native_epoch' in ctx:
        if op!='armillary_assembly' or 'planetary_nodes' in ctx or 'planetary_nodes' in step['arguments']:
            raise ValueError('native epoch only for armillary construction without supplied paths')
        epoch=ctx.pop('native_epoch')
        if not isinstance(epoch,dict) or set(epoch)!={'elapsed_days','motion_radius'}:
            raise ValueError('explicit native elapsed days and motion radius required')
        ctx['planetary_nodes']=native_paths(witness=step['arguments']['witness'],**epoch)
        derivation=dict(verse_ids=['SS.2.56','SS.2.57','SS.13.13','SS.13.14','SS.13.15'],
                        qualification='Frozen II.56–57 latitude amplitude at declared epoch, for schematic circles only.',
                        inputs=epoch,paths=ctx['planetary_nodes'],
                        argument_coordinates={'MERCURY':'SIGHROCCA','VENUS':'SIGHROCCA',
                                              'MOON':'TRUE_LONGITUDE','MARS':'TRUE_LONGITUDE',
                                              'JUPITER':'TRUE_LONGITUDE','SATURN':'TRUE_LONGITUDE'})
    result=resolution.review(step,ctx)
    issues=[dict(i,disposition=disposition(i,op)) for i in result['issues']]
    terminal={'VALID_EXCLUDED_CANDIDATE','VALID_NEGATIVE_RADICAND','OUTSIDE_DECLARED_SCOPE'}
    result.update(issues=issues,derivation=derivation,
                  source_disposition='SOURCE_RESULT_COMPLETE_WITH_EXCLUSIONS' if issues and all(i['disposition'] in terminal for i in issues)
                  else 'SOURCE_LIMITS_REMAIN' if issues else 'NO_RECORDED_SOURCE_LIMITS',
                  observation_certification='NOT_CERTIFIED')
    return result


PROFILE='SS_SOURCE_REVIEW_V17'
OPERATORS={'review':review,'native_paths':native_paths}
