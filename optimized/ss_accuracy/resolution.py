"""Source-only follow-up to V9 step results. Never infer measurements from predictions."""
from . import ss_v9 as v9, ss_v7, context_rules
from .diagnostics import limit_paths


def explain(path, marker):
    field = path.rsplit('.',1)[-1]
    if marker=='NO_SEED':
        return 'GEOMETRY','Negative seed radicand. No real initial half-duration here. A global search is a separate question.'
    if marker=='NOT_APPLICABLE' and '.rejected' in path:
        return 'EXCLUDED','The candidate fails the ayana and near-sum conditions.'
    if field in ('actual_visibility','actual_visibility_status','visibility_status'):
        return 'OBSERVATION','Use the declared threshold or source class for prediction. Actual visibility needs a site and sighting.'
    if field in ('actual_colour','actual_colour_status'):
        return 'OBSERVATION','A source colour rule cannot establish observed colour.'
    if field=='numeric_subclass':
        return 'INPUT','Supply signed motion trend or station context to motion_classification.'
    if field=='winner':
        return 'INPUT','Supply both appearance records. Geometry alone cannot establish a victor.'
    if field=='physical_cart_intersection':
        return 'SOURCE_BOUNDARY','The Rohini test defines a numeric predicate but no cart polygon.'
    if field=='modern_identification':
        return 'OUTSIDE_SS','The junction rule selects candidate IDs only.'
    if field in ('withheld_mechanism','withheld_self_motion','secret_motion'):
        return 'SOURCE_BOUNDARY','The source withholds the drive mechanism.'
    if field in ('orifice_diameter','per_sink_volume'):
        return 'SOURCE_BOUNDARY','The commentary specifies pin dimensions and water mass, not bore diameter or volume.'
    if field=='vessel_calibration':
        return 'CALIBRATION','Use the XIII.23 water-bowl recipe returned in the supplement.'
    if field=='physical_device_accuracy':
        return 'OBSERVATION','Independent timed immersion trials are required.'
    if field=='shadow_observation_status':
        return 'INPUT','Provide a clear day and III.37–39 shadow geometry.'
    if '.planetary_paths.' in path:
        return 'INPUT','Provide node and inclination for this body.'
    if '.extra_star_day_circles.' in path or '.other_circles.' in path:
        return 'INPUT','Provide the declination for this circle.'
    if '.day_context.' in path:
        return 'GEOMETRY','The IV.26 time-altitude branch is below the horizon for this fixture.'
    if '.internal_contacts.' in path or field=='drawing_inner_status':
        return 'GEOMETRY','No unique inner-contact solution on this projection branch.'
    if '.visibility_thresholds.' in path or '.colour_rules.' in path:
        return 'SOURCE_BOUNDARY','This variant gives no label at the supplied phase or threshold.'
    return 'UNREVIEWED','Inspect the source result before using this field.'


def supplement(operation, args, context):
    """Evaluate an existing source method with explicit additional evidence."""
    if operation=='motion_taxonomy':
        allowed={'motion_trend_arcmin_day2','at_direction_change'}
        fn=ss_v7.motion_classification
    elif operation in ('clock_register','clock_instrument_model'):
        allowed={'clear_sun','shadow_observation','day_basis','elapsed_nadi_fraction','peacock_release_count'}
        fn=ss_v7.clock_instrument_model
    elif operation=='armillary_assembly':
        allowed={'other_star_declinations','planetary_nodes'}
        fn=ss_v7.armillary_assembly
    elif operation=='armillary_construction':
        allowed={'additional_declinations'}
        fn=ss_v7.OPERATORS[operation]
    elif operation=='yuddha_geometry' and context:
        if set(context)!={'first','second','observations','separation_deg'}:
            raise ValueError('supply distinct bodies, separation and paired appearance records')
        geometry=ss_v7.OPERATORS[operation](**args)
        if geometry['ray_condition'] is None:
            raise ValueError('explicit ray observation required')
        labels=geometry['source_candidates']
        outcome=context_rules.conjunction_appearance(**context,touching='ULLEKHA' in labels,
            division='BHEDA' in labels,mingling_rays=geometry['ray_condition'])
        records=outcome['body_description_evidence']
        winners=[k for k,x in records.items() if x['victor_description_match']]
        losers=[k for k,x in records.items() if x['vanquished_description_match']]
        if len(winners)==len(losers)==1 and winners!=losers:
            outcome['resolved_winner']=winners[0]
        return outcome
    elif context:
        raise ValueError('no additional input route for this operation')
    else:
        return None
    if set(context)-allowed or set(context)&set(args):
        raise ValueError('unexpected or conflicting supplemental input')
    return fn(**args,**context)


def review(step,context=None):
    """Run a standalone registered step. Keep the original output for comparison."""
    if context is not None and not isinstance(context,dict):
        raise ValueError("context must be an object")
    original=v9.engine_execute([step])['steps'][0]
    op=step['operation']
    extra=supplement(op,step['arguments'],{} if context is None else context)
    issues=[]
    for item in limit_paths(original['result'],v9.LIMITS):
        if item['kind']!='source_limit':
            continue
        kind,reason=explain(item['path'],item['marker'])
        issues.append(dict(**item,category=kind,reason=reason))
    return dict(original=original,supplement=extra,issues=issues)


PROFILE='SS_SOURCE_REVIEW_V16'
OPERATORS={'review':review}
