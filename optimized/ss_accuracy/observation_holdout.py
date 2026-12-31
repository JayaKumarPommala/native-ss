"""Opt-in predeclared holdouts for SS observation-initialized lunar states.

This is an engineering workflow composed from SS-source rules. Caller-supplied
geocentric observations must be reduced externally into a declared compatible
frame and clock. A source URL or input-kind label is not authentication.
"""
import logging
from . import diagnostics as diag, observational_intersections as obs, r94_workflows as r
from . import eclipse_intersections as intersections

PROFILE='SS_OBSERVATION_HOLDOUT_V1'

def predict_lunar_holdouts(axis, *, anchor, metadata, windows,
                           witness='RANGANATHA_RECURRENCE', manda_witness='UNVE_R94_DECLARED'):
    """Predict source lunar states in disjoint windows after a single anchor.

    No reference event types or outcomes are accepted as inputs. The caller
    must declare frame, time and uncertainty provenance, and a branch. This
    checks order and computation, not provenance or frame accuracy.
    """
    if axis!=r.AXIS:raise ValueError('explicit R94_NOMINAL_JD axis required')
    if witness not in intersections.WITNESSES:raise ValueError('supported witness required')
    keys={'frame_convention','time_convention','uncertainty_description'}
    if not isinstance(metadata,dict) or set(metadata)!=keys or any(not isinstance(metadata[k],str) or not metadata[k].strip() for k in keys):
        raise ValueError('frame, time, and uncertainty descriptions required')
    if not isinstance(windows,list) or not 1<=len(windows)<=64:raise ValueError('one to 64 declared holdout windows required')
    if not isinstance(anchor,dict) or 'jd_nominal_ut' not in anchor:raise ValueError('explicit anchor required')
    anchor_time=r.rational(anchor['jd_nominal_ut'])
    parsed=[];seen=set()
    for item in windows:
        if not isinstance(item,dict) or set(item)!={'id','start','end'}:raise ValueError('windows contain only id/start/end, never reference outcomes')
        if not isinstance(item['id'],str) or not item['id'].strip() or item['id'] in seen:raise ValueError('unique nonempty holdout ids required')
        lo,hi=r.rational(item['start']),r.rational(item['end'])
        if not anchor_time<lo<hi or hi-lo>366:raise ValueError('each holdout must start after anchor and last at most 366 days')
        seen.add(item['id']);parsed.append((item['id'],lo,hi))
    ordered=sorted(parsed,key=lambda x:x[1])
    if any(a[2]>b[1] for a,b in zip(ordered,ordered[1:])):raise ValueError('holdout windows must not overlap')
    init=obs._initialize(anchor,witness,manda_witness)
    if init['status']!='INITIALIZED':return {'status':init['status'],'initialization':init,'events':[]}
    core=obs._AnchoredCore(intersections.WITNESSES[witness],init['moon_mean_phase_offset_deg'],init['lunar_node_phase_offset_deg'],manda_witness=manda_witness)
    rows=[]
    for key,lo,hi in parsed:
        sess=r.Session(lo,hi,intersections.WITNESSES[witness],manda_witness=manda_witness)
        sess.core=core
        phase=sess.events('FULL_MOON')
        if phase['status']!='COMPUTED' or len(phase['events'])!=1:
            raise ValueError('each holdout must contain exactly one computed source opposition')
        event=intersections._instant(core,phase['events'][0],'LUNAR',witness)
        minimum=event['minimum_center_separation']
        if minimum['status']!='SAMPLED_LOCAL_MINIMUM':
            rows.append({'id':key,'status':minimum['status'],'opposition_nominal_jd':phase['events'][0]['jd']})
            continue
        shadow=obs.lunar_shadow_series([str(minimum['jd_nominal_ut'])],axis,anchor=anchor,witness=witness,manda_witness=manda_witness)['instants'][0]
        moon_d,umbra_d=shadow['lunar_diameter_arcmin'],shadow['umbra_diameter_arcmin']
        sep=shadow['planar_center_separation_arcmin']
        row={'id':key,'status':'COMPUTED','opposition_nominal_jd':phase['events'][0]['jd'],
             'moon_minus_sun_phase_residual_deg':event['phase_residual_deg'],
             'pata_deg':event['lunar_node_deg'],'mandocca_deg':event['lunar_apogee_deg'],
             'latitude_at_opposition_arcmin':event['lunar_latitude_arcmin'],
             'minimum_nominal_jd':minimum['jd_nominal_ut'],
             'minimum_center_separation_arcmin':sep,'moon_diameter_arcmin':moon_d,
             'umbra_diameter_arcmin':umbra_d,'outer_margin_arcmin':sep-(umbra_d+moon_d)/2,
             'inner_margin_arcmin':sep-abs(umbra_d-moon_d)/2,
             'classification_bounded_minimum':shadow['intersection_status'],
             'minimum_search':minimum['qualification']}
        diag.event('eclipse.observation_holdout.event',logging.DEBUG,event_id=key,classification=row['classification_bounded_minimum'],pata_deg=row['pata_deg'],latitude_arcmin=row['latitude_at_opposition_arcmin'],outer_margin_arcmin=row['outer_margin_arcmin'],inner_margin_arcmin=row['inner_margin_arcmin'])
        rows.append(row)
    return {'status':'COMPUTED','profile':PROFILE,'axis':axis,'witness':witness,'manda_witness':manda_witness,
            'anchor':anchor,'metadata':metadata,'initialization':init,'events':rows,
            'provenance_status':'CALLER_DECLARED_NOT_INDEPENDENTLY_VERIFIED',
            'qualification':'Source inversion initializes runtime Moon and node only; SS rates/constants and Kali baseline remain unchanged. This is a source-rule-based engineering reconstruction, not a historically attested complete procedure. Compare reference outcomes only after prediction; frame/time assumptions remain external.'}
