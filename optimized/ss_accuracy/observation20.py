"""Non-fitting, native-axis holdout scorer; no fabricated observations.

The caller supplies measured data AND its provenance and native-axis mapping.
This scorer does not authenticate those sources or convert historical dates.
It intentionally accepts neither fitted offsets nor ephemeris-model comparators.
"""
from fractions import Fraction as Q
from . import events20 as ev,kinematics20 as kin
from . import ss_only as ss,planet_rules as p,epoch_rules as ep

def _number(x):return ep.rational(x)

def observation_holdout(records,witness):
    if not isinstance(records,list) or not records or len(records)>10000:raise ValueError('nonempty bounded observation list required')
    rows=[];ids=set()
    for x in records:
        if not isinstance(x,dict):raise ValueError('record object required')
        required={'id','evidence_kind','source','native_axis_mapping','quantity','body','day','value','uncertainty','site','frame'}
        if set(x)!=required:raise ValueError('explicit evidence, frame, site, mapping, measurement and uncertainty required')
        if x['evidence_kind']!='MEASURED_OBSERVATION':raise ValueError('no computed ephemeris or calculated worked example admitted')
        if any(not isinstance(x[y],str) or not x[y].strip() for y in ('id','source','native_axis_mapping','site','frame')) or x['id'] in ids:
            raise ValueError('unique id and nonempty provenance fields required')
        ids.add(x['id'])
        t,y,u=map(_number,(x['day'],x['value'],x['uncertainty']))
        if u<=0:raise ValueError('positive stated uncertainty required')
        if x['frame']!='SS_NATIVE_NIRAYANA_DECLARED':raise ValueError('explicit source coordinate alignment required; no inferred ayanamsa')
        w=ss.wkey(witness)
        if x['body'] not in ep.BODIES:raise ValueError('position-bearing source body required')
        z=p.planet_trace(t,ss.AXIS,x['body'],w,motion_radius='TRIJYA')
        quantity=x['quantity']
        if quantity=='LONGITUDE_DEG':
            if not 0<=y<360:raise ValueError('longitude in [0,360) required')
            predicted=z['true_longitude_deg'];res=ev.wrap(predicted-y)
        elif quantity=='LATITUDE_ARCMIN':
            if abs(y)>5400:raise ValueError('latitude out of range')
            predicted=z['latitude_arcmin'];res=predicted-y
        else:raise ValueError('unsupported measurement; no assumed unit conversion')
        rows.append(dict(id=x['id'],quantity=quantity,body=x['body'],native_day=t,source=x['source'],
            predicted=predicted,declared_measurement=y,declared_uncertainty=u,residual=res,
            signed_uncertainty_units=res/u,within_declared_uncertainty=abs(res)<=u))
    return dict(witness=witness,rows=rows,count=len(rows),within_declared_uncertainty=sum(x['within_declared_uncertainty'] for x in rows),
        evidence_status='CALLER_DECLARED_MEASUREMENTS_NOT_INDEPENDENTLY_AUTHENTICATED',
        qualification='No parameter fit, bīja, ephemeris or inferred time/frame alignment. Measurements and mappings need separate provenance verification before certification.')
