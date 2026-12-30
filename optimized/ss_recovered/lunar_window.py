"""Bounded SS IV.18–20 umbral-contact search away from opposition.

This opt-in search supplements, rather than changes, the legacy IV.12–15
fixed-point source pipeline. Sampled brackets cannot guarantee detection of
arbitrary tangencies or contacts between samples.
"""
import math
from scipy.optimize import brentq, minimize_scalar
from . import ss_source_eclipse_rules as iv


def search(moon_diameter_arcmin, shadow_diameter_arcmin, relative_arcmin_per_day,
           latitude_at_ghatika, *, half_window_ghatika=15., sample_step_ghatika=5/24):
    """Return sampled sign-changing contact roots in a symmetric source window.

    The offset is measured in ghatis from true opposition. The IV.20 source
    geometry uses fixed source diameters and the supplied relative daily speed;
    the latitude callback provides IV.14–15 movement. Exact sampled roots are
    included. Internal contacts are considered totality only when the umbra is
    at least as large as the Moon. This is not a global-exclusion or visibility
    certificate, even when no sampled contact is found.
    """
    iv._positive(moon_diameter_arcmin,shadow_diameter_arcmin,relative_arcmin_per_day,
                 half_window_ghatika,sample_step_ghatika)
    if not callable(latitude_at_ghatika):raise ValueError('latitude callback required')
    count=math.ceil(2*half_window_ghatika/sample_step_ghatika)
    if not 2<=count<=20000:raise ValueError('bounded sampling grid required')
    grid=[-half_window_ghatika+2*half_window_ghatika*i/count for i in range(count+1)]
    def separation(h):
        beta=latitude_at_ghatika(h)
        if beta is None or not math.isfinite(beta):raise ValueError('latitude unavailable in source window')
        return iv.obscuration_at_offset(moon_diameter_arcmin,shadow_diameter_arcmin,beta,
                                        relative_arcmin_per_day,h)['separation_arcmin']
    sep=[separation(h) for h in grid]
    def contacts(radius):
        vals=[s-radius for s in sep]
        roots=[x for x,v in zip(grid,vals) if v==0]
        roots.extend(brentq(lambda h:separation(h)-radius,a,b,xtol=1e-10)
                     for a,b,x,y in zip(grid,grid[1:],vals,vals[1:]) if x*y<0)
        roots.sort()
        return [x for i,x in enumerate(roots) if i==0 or abs(x-roots[i-1])>1e-8]
    k=min(range(len(grid)),key=sep.__getitem__)
    if k in (0,len(grid)-1):
        minimum={'status':'WINDOW_BOUNDARY','offset_ghatika':grid[k],'separation_arcmin':sep[k]}
    else:
        opt=minimize_scalar(separation,bounds=(grid[k-1],grid[k+1]),method='bounded',options={'xatol':1e-10})
        if not opt.success:raise ArithmeticError('source minimum refinement failed')
        minimum={'status':'SAMPLED_LOCAL_MINIMUM','offset_ghatika':float(opt.x),'separation_arcmin':float(opt.fun)}
    outer=(moon_diameter_arcmin+shadow_diameter_arcmin)/2
    inner=(shadow_diameter_arcmin-moon_diameter_arcmin)/2
    return {'opposition_separation_arcmin':separation(0), 'outer_threshold_arcmin':outer,
            'inner_threshold_arcmin':inner if inner>=0 else None,
            'outer_contact_offsets_ghatika':contacts(outer),
            'inner_totality_offsets_ghatika':contacts(inner) if inner>=0 else [],
            'minimum':minimum,'samples':len(grid),'half_window_ghatika':half_window_ghatika,
            'actual_sample_step_ghatika':2*half_window_ghatika/count,
            'qualification':'Sampled sign changes and a local minimum only; off-grid tangencies or multiple minima may be missed.'}
