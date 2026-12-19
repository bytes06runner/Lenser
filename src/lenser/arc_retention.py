"""Diagnostic only. Partition the cost of a known simulated image difference."""
import numpy as np
from scipy import sparse
from scipy.sparse.linalg import splu


def profiled(t, design, prior):
    """Whitened columns. Return residuals and minimum penalized costs."""
    h = (design.T@design+prior).tocsc()
    b = design.T@t
    coef = splu(h,permc_spec='MMD_AT_PLUS_A').solve(b)
    if not np.all(np.linalg.norm(h@coef-b, axis=0)<=1.e-7*np.maximum(1.,np.linalg.norm(b,axis=0))):
        raise ValueError('inaccurate projection')
    q = t-design@coef
    cost = np.sum(q*q,axis=0)+np.sum(coef*(prior@coef),axis=0)
    np.testing.assert_allclose(cost, np.sum(t*q,axis=0),rtol=1.e-7,atol=1.e-9)
    return q,cost


def diagnose(signal, noise, mismatch, patterns, light, lens, smooth):
    """The first column is the simulation's true finite difference in detector space."""
    t = np.column_stack((signal,patterns))
    residual = signal+noise+mismatch
    norm2 = float(signal@signal)
    if not norm2>0 or not np.isfinite(t).all() or not np.isfinite(residual).all():
        raise ValueError('invalid truth or template')
    blank = sparse.csc_matrix((lens.shape[1],)*2)
    joint = sparse.hstack([light,lens],format='csr')
    q, cost = profiled(t,joint,sparse.block_diag([smooth,blank]))
    if not np.all(np.isfinite(cost) & (cost > np.finfo(float).eps*np.sum(t*t,axis=0))):
        raise ValueError('degenerate projected norm')
    source = profiled(t[:,:1],light,smooth)[1][0]
    macro = profiled(t[:,:1],lens,blank)[1][0]
    if not -1.e-7 <= cost[0]/norm2 <= min(source,macro)/norm2+1.e-7 <= max(source,macro)/norm2+1.e-7 <= 1.+2.e-7:
        raise ValueError('inconsistent nested losses')
    denom = np.sqrt(np.maximum(1.,residual**2)@(q*q))
    if not np.all(denom>0):
        raise ValueError('empty filters')
    out = {k: v@q/denom for k,v in [('injection',signal),('noise',noise),
                                    ('mismatch',mismatch),('score',residual)]}
    np.testing.assert_allclose(out['score'],out['injection']+out['noise']+out['mismatch'],atol=1.e-8)
    out['cosine'] = signal@q/np.sqrt(cost*cost[0])
    if not np.all(np.abs(out['cosine'])<=1.+1.e-7):
        raise ValueError('invalid inner product')
    return dict(power=norm2, light=source/norm2, lens=macro/norm2, both=cost[0]/norm2,
                terms={k:v.tolist() for k,v in out.items()})
