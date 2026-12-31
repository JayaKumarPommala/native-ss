"""Fail-closed gate for observation-initialized SS holdouts.

Caller-provided provenance is not authenticated. Crater shadow timings are
not lunar-limb contacts or geocentric coordinates and are never auto-converted.
"""
import logging
import math
from . import diagnostics as diag, observation_frame_v2 as frame

PROFILE='SS_MEASURED_EPOCH_V1'

def predict_from_measured_epoch(axis, *, evidence, windows):
    """Require a complete independently documented state, or report blocked.

    Source claims, uncertainties, plane and clock conventions must still be
    independently reviewed. The solver does not propagate measurement errors.
    """
    if not isinstance(evidence,dict):raise ValueError('evidence object required')
    kind=evidence.get('evidence_type')
    if kind=='DIRECT_OBSERVED_CRATER_SHADOW_TIMINGS':
        missing=['geocentric Moon-minus-Sun longitude','signed geocentric lunar latitude',
                 'independent node branch','reference solar latitude in the same plane',
                 'time and angular uncertainties and source-to-UT mapping']
        result={'status':'BLOCKED_INCOMPLETE_MEASURED_STATE','evidence_type':kind,
                'missing':missing,'events':[],'source':evidence.get('source'),
                'qualification':'Crater shadow crossings are not whole-lunar-limb contacts or a complete geocentric state. No NASA/model fallback or inferred point estimate was used.'}
        diag.event('eclipse.measured_epoch.blocked',logging.INFO,reason='crater_data_insufficient',missing=missing)
        return result
    if kind!='MEASURED_GEOCENTRIC_RELATIVE_STATE':
        return {'status':'BLOCKED_UNSUPPORTED_EVIDENCE','evidence_type':kind,'events':[],
                'qualification':'A reference ephemeris or synthetic state is not an independently observed anchor.'}
    required={'evidence_type','anchor','reference_frame','metadata','uncertainties','branch_source'}
    if set(evidence)!=required:raise ValueError('complete observed-state evidence object required')
    anchor=evidence['anchor'];reference=evidence['reference_frame'];metadata=evidence['metadata']
    if not isinstance(anchor,dict) or anchor.get('input_kind')!='MEASURED':
        raise ValueError('measured relative-state anchor required')
    if not isinstance(reference,dict) or reference.get('input_kind')!='MEASURED':
        raise ValueError('measured solar-frame evidence required')
    if not isinstance(evidence['branch_source'],str) or not evidence['branch_source'].strip():
        raise ValueError('independently documented branch source required')
    uncertainties=evidence['uncertainties']; keys={'time_seconds','moon_sun_longitude_deg','moon_latitude_arcmin'}
    if not isinstance(uncertainties,dict) or set(uncertainties)!=keys:raise ValueError('time and angle uncertainty bounds required')
    for value in uncertainties.values():
        if isinstance(value,bool) or not isinstance(value,(float,int)) or not math.isfinite(value) or value<0:
            raise ValueError('uncertainties must be finite nonnegative numbers')
    computed=frame.predict_lunar_holdouts(axis,anchor=anchor,metadata=metadata,windows=windows,reference_frame=reference)
    result={'status':computed['status'],'source_profile':PROFILE,'guarded_prediction':computed,
            'provenance_review':'CALLER_DECLARED_NOT_INDEPENDENTLY_AUTHENTICATED',
            'uncertainties':uncertainties,'uncertainty_propagation':'NOT_IMPLEMENTED',
            'qualification':'Conditional source model only: labels and URLs do not verify independence or historical frame/time; measurement errors are not propagated.'}
    diag.event('eclipse.measured_epoch.result',logging.INFO,status=result['status'],provenance=result['provenance_review'])
    return result
