"""Opt-in SS IV bounded contact check when opposition alone can miss overlap.

This adds no ephemeris state or source constant and preserves all legacy
routes. Results are limited to the supplied source opposition and sampled
window: they do not establish physical visibility or global completeness.
"""
import logging
import math
from . import diagnostics as diag, exact, r94_workflows as r

PROFILE = 'SS_LUNAR_OFF_SYZYGY_V1'

def lunar_off_syzygy_window(opposition_jd, axis, *, latitude_witness, manda_witness,
                            motion_mode='DERIVATIVE', half_window_ghatika=15.,
                            sample_step_seconds=60.):
    """Run existing IV.18–20 search without rejecting nonoverlap at opposition."""
    if latitude_witness not in exact.TABLES or manda_witness not in exact.TABLES:
        raise ValueError('explicit supported latitude and manda witnesses required')
    if isinstance(sample_step_seconds,bool) or not isinstance(sample_step_seconds,(int,float)) or not math.isfinite(sample_step_seconds) or sample_step_seconds<=0:
        raise ValueError('positive finite sample step in seconds required')
    # One ghaṭikā is 24 minutes (1,440 seconds); existing search bounds apply.
    out=r.lunar_window_audit(opposition_jd,axis,latitude_witness=latitude_witness,
          manda_witness=manda_witness,motion_mode=motion_mode,
          half_window_ghatika=half_window_ghatika,sample_step_ghatika=sample_step_seconds/1440.)
    window=out['window'];sep=window['opposition_separation_arcmin'];outer=window['outer_threshold_arcmin']
    minimum=window['minimum'];roots=window['outer_contact_offsets_ghatika']
    if sep==outer:
        classification='TANGENT_AT_OPPOSITION'
    elif sep<outer:
        classification='OVERLAP_AT_OPPOSITION'
    elif minimum['status']!='SAMPLED_LOCAL_MINIMUM':
        classification='INDETERMINATE_WINDOW_BOUNDARY'
    elif minimum['separation_arcmin']<outer and len(roots)>=2:
        classification='OFF_SYZYGY_UMBRAL_OVERLAP'
    elif minimum['separation_arcmin']<outer:
        classification='POSSIBLE_UNBRACKETED_OVERLAP'
    else:
        classification='NO_SAMPLED_UMBRAL_OVERLAP'
    diag.event('eclipse.off_syzygy.window',logging.INFO,axis=axis,classification=classification,
               opposition_sep=sep,outer_threshold=outer,minimum_sep=minimum['separation_arcmin'],outer_roots=len(roots))
    return {'status':'COMPUTED','profile':PROFILE,'classification':classification,
      'axis':axis,'opposition_jd':str(r.rational(opposition_jd)),
      'latitude_witness':latitude_witness,'manda_witness':manda_witness,
      'motion_mode':motion_mode,'window':out['window'],
      'qualification':'Opt-in sampled source-plane search only; no observer, penumbra, physical visibility, global exclusion or observational certification. Tangencies or multiple minima may be missed.'}
