"""Reusable safe guards for downstream chronological constraints.
These APIs replace unsafe wrapped-angle endpoint tests and loose DBM closure.
The archival search itself is retained unchanged; no new birth dates are asserted.
"""
import logging
import numpy as np
from scipy.optimize import brentq
LOG=logging.getLogger('birth_audit')
def angle_crossings(f,lo,hi,target,step=.25,tol=2e-5):
    """Find every ordinary crossing of target for a continuous angle, including endpoints.
    Require caller to select a step with <180 degrees physical motion per sample.
    Unwrapped bracket avoids artificial roots at the opposite meridian.
    """
    if not lo<=hi or not step>0:raise ValueError('bad interval')
    grid=np.linspace(lo,hi,max(2,int(np.ceil((hi-lo)/step))+1))
    val=np.asarray([float(f(t)) for t in grid])
    if not np.all(np.isfinite(val)):raise ArithmeticError('nonfinite angle')
    un=np.rad2deg(np.unwrap(np.deg2rad(val)));res=[]
    for n in range(int(np.ceil((un.min()-target-tol)/360)),int(np.floor((un.max()-target+tol)/360))+1):
        b=un-(target+360*n)
        for i in range(len(grid)):
            if abs(b[i])<=tol:
                res.append(float(grid[i]))
            if i+1<len(grid) and b[i]*b[i+1]<0:
                root=brentq(lambda x:float((f(x)-target+180)%360-180),grid[i],grid[i+1],xtol=2e-11,rtol=9e-16)
                err=abs(float((f(root)-target+180)%360-180))
                if err>tol:raise ArithmeticError(f'angular residual {err}')
                res.append(root);LOG.debug('angular root t=%.12f target=%s residual_deg=%g',root,target,err)
    roots=[]
    for t in sorted(res):
        if not roots or t-roots[-1]>1e-8:roots.append(t)
    return roots
def close_dbm(matrix,tol=1e-9):
    """DBM upper bounds q[i,j] on t_j-t_i; reject material negative cycles."""
    q=np.asarray(matrix,dtype=float).copy()
    if q.ndim!=2 or q.shape[0]!=q.shape[1] or np.any(np.isnan(q)) or np.any(np.isneginf(q)):raise ValueError('bad DBM')
    n=len(q)
    for k in range(n):q=np.minimum(q,q[:,k,None]+q[None,k,:])
    err=float(np.diag(q).min())
    if err<-tol:LOG.warning('DBM negative cycle min_diagonal_days=%g',err);return None
    if np.all(np.isfinite(q[:,0])) and np.all(np.isfinite(q[0,:])):
        x=(-q[:,0]+q[0,:])/2
        excess=float(np.max(x[None,:]-x[:,None]-q))
        if excess>tol:LOG.warning('DBM witness inequality excess_days=%g',excess);return None
    LOG.debug('DBM closure n=%d min_diagonal_days=%g',n,err);return q
