"""Explicit source predicates for previously unlinked VII and XII verses."""
from .exact import q
from .source_rules import yuddha

def conjunction_appearance(first,second,separation_deg,*,touching,division,mingling_rays,observations):
    """VII.18–23: historical descriptions only; no inferred photometry or fate.
    Missing or conflicting qualitative evidence stays UNKNOWN. Venus's usual
    victory is a textual tendency, not a deterministic override.
    """
    valid=('MARS','JUPITER','SATURN','MERCURY','VENUS','MOON')
    if first not in valid or second not in valid or first==second:
        raise ValueError('two distinct source bodies, including Moon where applicable')
    d=q(separation_deg)
    if not 0<=d<=180 or any(type(x) is not bool for x in (touching,division,mingling_rays)):
        raise ValueError('valid measured separation and contact predicates required')
    if not isinstance(observations,dict) or set(observations)!={first,second}:
        raise ValueError('observations required for both bodies')
    fields={'bright','faint','powerful','large','small','struck_down','covered','rough','colorless','side'}
    for o in observations.values():
        if set(o)!=fields or any(o[k] is not None and type(o[k]) is not bool for k in fields-{'side'}) or o['side'] not in ('NORTH','SOUTH','SAME',None):
            raise ValueError('explicit appearance flags (true/false/null) and side required')
        if (o['bright'] is True and o['faint'] is True) or (o['large'] is True and o['small'] is True):
            raise ValueError('contradictory body observations')
    z=list(observations.values())
    kinds=yuddha(d,touching,division,mingling_rays,any(o['faint'] is True for o in z))['candidate_source_classifications']
    if (d>1 and all(o['powerful'] is True for o in z)) or (d<1 and all(o['bright'] is True for o in z)):
        kinds.append('SAMAGAMA')
    if all(o['small'] is True and o['struck_down'] is True for o in z):
        kinds+=['KUTA','VIGRAHA']
    evidence={}
    for name,o in observations.items():
        evidence[name]={'victor_description_match':o['bright'] is True and o['large'] is True and (o['side']=='NORTH' or (o['side']=='SOUTH' and o['powerful'] is True)),
                        'vanquished_description_match':all(o[k] is True for k in ('covered','faint','rough','colorless','struck_down')) and o['side']=='SOUTH',
                        'usual_victor_textual_tendency':name=='VENUS'}
    return {'source_classification_candidates':list(dict.fromkeys(kinds)),
            'body_description_evidence':evidence,'resolved_winner':'UNKNOWN',
            'moon_conjunction_scope': 'MOON' in (first,second),
            'verse_ids':['SS.7.18–23'],
            'qualification':'Historical descriptions, not physical outcome or predictive rule. Exactly one degree, absent attributes, and ambiguous priorities remain unresolved.'}

def source_sphere_order():
    return {'rasi_count':12,'nakshatra_count':27,
            'planetary_spheres_outer_to_inner':['SATURN','JUPITER','MARS','SUN','VENUS','MERCURY','MOON'],
            'verse_ids':['SS.12.25','SS.12.30','SS.12.31'],
            'qualification':'Textual sphere order and equal-sector counts, not modern heliocentric distances.'}

OPERATORS={f.__name__:f for f in (conjunction_appearance,source_sphere_order)}
