"""Account for an additional Gaussian lens coordinate in a local prediction."""
from itertools import permutations
import numpy as np
from scipy import sparse
from scipy.sparse.linalg import splu
from lenser import arc_fixed as F


def amplitude(design, penalty, extra, variance):
    """Posterior variance and linear mean weights for one unit-prior amplitude."""
    w = 1./variance
    eq = (design.T@sparse.diags(w)@design+penalty).tocsc()
    rhs = design.T@(w*extra)
    fit = splu(eq, permc_spec='MMD_AT_PLUS_A').solve(rhs)
    if np.linalg.norm(eq@fit-rhs)>1.e-7*np.linalg.norm(rhs):
        raise ValueError('bad column solve')
    residual = extra-design@fit
    info = residual@(w*residual)+fit@(penalty@fit)
    np.testing.assert_allclose(extra@(w*residual),info,rtol=1.e-6,atol=1.e-7)
    if not np.isfinite(info) or info < 0:
        raise ValueError('invalid profile information')
    return 1./(1.+info), (w*residual)/(1.+info)


def attribution(before, after):
    """Average the three marginal score differences over update order."""
    options = before, after
    scores = {}
    for mask in range(8):
        r = options[mask&1][0][:,:1]
        t = options[(mask>>1)&1][0][:,4:]
        c = options[(mask>>2)&1][1]
        scores[mask] = ((r-.5*t)*np.linalg.solve(c,t)).sum(0)
    out = np.zeros((3,len(scores[0])))
    for order in permutations(range(3)):
        mask = 0
        for k in order:
            nxt = mask | (1<<k)
            out[k] += (scores[nxt]-scores[mask])/6.
            mask = nxt
    np.testing.assert_allclose(out.sum(0),scores[7]-scores[0],atol=1.e-8)
    return dict(zip(('mean','template','covariance'), out.tolist(), strict=True))


def account(src, jac, prior, extra, masks, data, var):
    e,a,d = masks
    held = a|d
    within = F.C.predict(src,prior,e,held,data[:,0],var)[1]
    design = sparse.hstack([src,jac],format='csr')
    reg = sparse.block_diag([prior,sparse.csr_matrix((jac.shape[1],)*2)],format='csc')
    _,cov,op = F.C.predict(design,reg,e,held,data[:,0],var)
    scale,weights = amplitude(design[e],reg,extra[e],var[e])
    gap = extra[held]-op@extra[e]
    before = F.residual(op,cov,within,e,a,d,data)
    after = F.residual(op+np.outer(gap,weights),cov+scale*np.outer(gap,gap),within,e,a,d,data)
    return dict(variance=scale, mean=float(weights@data[e,0]),
                before=F.components(before[0],before),after=F.components(after[0],after),
                changes=attribution(before,after))
