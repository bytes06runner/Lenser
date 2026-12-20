"""Eliminate the source first, then propagate smooth lens uncertainty."""
import numpy as np
from scipy import sparse
from scipy.linalg import solve_triangular
from scipy.sparse.linalg import splu

from lenser import arc_context as C


def predict(source, lens, prior, training, held, data, var):
    """Same joint Gaussian prediction as C.predict with a gradient prior.

    Use the residual after penalized source fitting for each lens column.
    The small triangular factor comes from a QR of detector and penalty
    residuals together, without subtracting nearly equal normal matrices.
    """
    mu, within, op = C.predict(source, prior, training, held, data, var)
    e, p = source[training], source[held]
    j, h = lens[training].toarray(), lens[held].toarray()
    wt = 1./var[training]
    # R is a graph Laplacian. Each negative upper off-diagonal is an edge.
    edges = sparse.triu(prior, k=1, format='coo')
    if np.any(edges.data > 0) or not np.allclose(prior.sum(axis=1), 0., atol=1.e-10):
        raise ValueError('expected a gradient prior')
    if (prior-prior.T).nnz:
        raise ValueError('asymmetric prior')
    k = (prior+e.T@sparse.diags(wt)@e).tocsc()
    rhs = e.T@(j*wt[:,None])
    z = splu(k, permc_spec='MMD_AT_PLUS_A').solve(rhs)
    if not np.isfinite(z).all() or np.linalg.norm(k@z-rhs)>1.e-7*np.linalg.norm(rhs):
        raise ValueError('unstable lens projection')
    r = j-e@z
    t = h-p@z
    np.testing.assert_allclose(t,h-op@j,rtol=1.e-7,atol=1.e-5)
    differences = (z[edges.row]-z[edges.col])*np.sqrt(-edges.data[:,None])
    augmented = np.vstack((np.sqrt(wt[:,None])*r, differences))
    scale = np.linalg.norm(augmented,axis=0)
    if (scale<=0).any() or not np.isfinite(scale).all():
        raise ValueError('unidentified lens direction')
    factor = np.linalg.qr(augmented/scale,mode='r')
    if np.linalg.matrix_rank(factor) != len(scale):
        raise ValueError('rank-deficient lens projection')
    def project(x):
        return solve_triangular(factor.T,(x/scale).T,lower=True).T
    u = project(t)
    correction = (u@project(r).T)*wt
    op = op+correction
    extra = u@u.T
    np.testing.assert_allclose(extra,extra.T,rtol=1.e-7,atol=1.e-5)
    cov = within+extra
    np.linalg.cholesky(cov)
    return op@data[training], cov, op, within
