"""Frame-checked opt-in entry point for SS observation-initialized holdouts.

This guard checks one necessary condition: the reference Sun's supplied
latitude in the same declared coordinate frame and instant is consistent with
zero within the caller's uncertainty. It cannot verify the full plane, epoch,
measurement, time scale or physical agreement with the traditional frame.
"""
import logging
import math
from . import diagnostics as diag, observation_holdout as legacy, r94_workflows as r

PROFILE='SS_OBSERVATION_HOLDOUT_V2'

def predict_lunar_holdouts(axis, *, anchor, metadata, windows, reference_frame,
                           witness='RANGANATHA_RECURRENCE', manda_witness='UNVE_R94_DECLARED'):
    """Refuse inconsistent solar latitude before any source initialization.

    The reference frame and uncertainty are supplied by the caller. Acceptance
    is conditional, not proof that the reference and SS ecliptic planes agree.
    """
    if axis!=r.AXIS:raise ValueError('explicit R94_NOMINAL_JD axis required')
    required={'jd_nominal_ut','coordinate_frame','sun_latitude_arcmin','sun_latitude_uncertainty_arcmin','source','input_kind'}
    if not isinstance(reference_frame,dict) or set(reference_frame)!=required:
        raise ValueError('explicit same-instant solar latitude and reference-frame evidence required')
    if not isinstance(anchor,dict) or 'jd_nominal_ut' not in anchor:
        raise ValueError('explicit lunar anchor required')
    if r.rational(reference_frame['jd_nominal_ut'])!=r.rational(anchor['jd_nominal_ut']):
        raise ValueError('solar and lunar anchor instants must agree exactly')
    if not isinstance(metadata,dict) or not isinstance(metadata.get('frame_convention'),str):
        raise ValueError('explicit shared frame declaration required')
    if not isinstance(reference_frame['coordinate_frame'],str) or not reference_frame['coordinate_frame'].strip() or reference_frame['coordinate_frame']!=metadata['frame_convention']:
        raise ValueError('solar and lunar frame declarations must match exactly')
    if not isinstance(reference_frame['source'],str) or not reference_frame['source'].strip() or reference_frame['input_kind'] not in ('MEASURED','EPHEMERIS_REFERENCE','SYNTHETIC'):
        raise ValueError('solar frame evidence provenance and kind required')
    try:
        if any(isinstance(reference_frame[k],bool) for k in ('sun_latitude_arcmin','sun_latitude_uncertainty_arcmin')):
            raise ValueError('booleans are not angular values')
        solar=float(reference_frame['sun_latitude_arcmin'])
        error=float(reference_frame['sun_latitude_uncertainty_arcmin'])
    except (TypeError,ValueError,OverflowError) as exc:
        raise ValueError('finite solar latitude and uncertainty required') from exc
    if not math.isfinite(solar) or not math.isfinite(error) or abs(solar)>5400 or not 0<=error<=5400:
        raise ValueError('finite solar latitude and nonnegative uncertainty within angular range required')
    consistent=abs(solar)<=error
    check={'status':'ZERO_CONSISTENT_NOT_FRAME_CERTIFIED' if consistent else 'FRAME_INCONSISTENT',
           'sun_latitude_arcmin':solar,'sun_latitude_uncertainty_arcmin':error,
           'coordinate_frame':reference_frame['coordinate_frame'],
           'solar_evidence_kind':reference_frame['input_kind'],
           'qualification':'Necessary zero-latitude test only. Solar and lunar frame, epoch, uncertainty, physical SS alignment and provenance remain caller-declared; uncertainty is not propagated.'}
    diag.event('eclipse.observation_frame.check',logging.INFO,**check)
    if not consistent:
        return {'status':'FRAME_INCONSISTENT','profile':PROFILE,'frame_check':check,'initialization':None,'events':[],
                'qualification':'Initializer did not run. Supply compatible independently justified source-plane inputs; no numerical clipping or zeroing was performed.'}
    predicted=legacy.predict_lunar_holdouts(axis,anchor=anchor,metadata=metadata,windows=windows,witness=witness,manda_witness=manda_witness)
    return {'status':predicted['status'],'profile':PROFILE,'frame_check':check,'result':predicted,
            'qualification':'Guard passed only a necessary solar-latitude consistency check. Traditional frame, source-to-UT clock, observation provenance and uncertainty remain uncertified.'}
