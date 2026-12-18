"""Box-constrained local lens and brightness adjustments with a dual-gap check."""
import numpy as np
from scipy.optimize import minimize
from scipy.sparse.linalg import splu


def solve(matrix, rhs, lo, hi, limit):
    """Columns are paired right-hand sides. The origin must be a feasible starting point."""
    if (np.any(lo>0) or np.any(hi<0) or np.any(hi<=lo) or
            not np.isfinite(rhs).all() or not np.isfinite(matrix.data).all()):
        raise ValueError('invalid bounds or inputs')
    h = (matrix.T@matrix).tocsc()
    scale = 1./np.sqrt(h.diagonal())
    if not np.isfinite(scale).all():
        raise ValueError('empty parameter')
    factor = splu(h,permc_spec='MMD_AT_PLUS_A')
    solutions, costs, gaps, iterations = [], [], [], []
    for y in rhs.T:
        b = matrix.T@y
        def loss(z):
            x = scale*z
            g = h@x-b
            return .5*(x@(g-b)), scale*g
        result = minimize(loss, np.zeros_like(b), jac=True, method='L-BFGS-B',
                          bounds=list(zip(lo/scale, hi/scale)),
                          options=dict(maxiter=limit, maxcor=12, ftol=1.e-13, gtol=1.e-9))
        x = np.clip(result.x*scale, lo, hi)
        x = np.where(result.x == lo/scale, lo, np.where(result.x == hi/scale, hi, x))
        # Multipliers supported only on active faces. The residual gradient
        # bounds the remaining objective improvement in the Hessian metric.
        residual = matrix@x-y
        g = matrix.T@residual
        projected = np.where(((x==lo)&(g>0)) | ((x==hi)&(g<0)),0.,g)
        direction = factor.solve(projected)
        gap = .5*float(projected@direction)
        if (not result.success or not np.isfinite(gap) or gap < 0 or
                np.linalg.norm(h@direction-projected)>1.e-7*max(1., np.linalg.norm(projected))):
            raise ValueError(('invalid constrained solve',result.message,gap))
        solutions.append(x)
        costs.append(.5*float(residual@residual))
        gaps.append(gap)
        iterations.append(int(result.nit))
    return np.column_stack(solutions), np.array(costs), np.array(gaps), iterations


def qr_gap(matrix, rhs, lo, hi, solutions):
    """Recompute the gap via QR of the scaled augmented design, avoiding normal equations."""
    from scipy.linalg import qr, solve_triangular
    from scipy.linalg.lapack import dtrcon
    if matrix.shape[0] < matrix.shape[1]:
        raise ValueError('underdetermined')
    if np.any(solutions < lo[:,None]) or np.any(solutions > hi[:,None]):
        raise ValueError('outside feasible set')
    norm = np.sqrt(np.asarray(matrix.power(2).sum(0)).ravel())
    if not np.isfinite(norm).all() or np.any(norm <= 0):
        raise ValueError('invalid column')
    scaled = matrix.tocsc().multiply(1./norm).toarray(order='F')
    r = qr(scaled, mode='r', overwrite_a=True, check_finite=True)[0][:len(norm)].copy(order='F')
    rcond, info = dtrcon(r)
    if info or not rcond > np.finfo(float).eps*max(matrix.shape):
        raise ValueError('poor triangular conditioning')
    residual = matrix@solutions-rhs
    g = matrix.T@residual
    p = np.where(((solutions == lo[:,None]) & (g>0)) |
                 ((solutions == hi[:,None]) & (g<0)), 0., g)
    scaled_grad = p/norm[:,None]
    y = solve_triangular(r,scaled_grad,trans='T')
    err = np.linalg.norm(r.T@y-scaled_grad,axis=0)/np.maximum(1.,np.linalg.norm(scaled_grad,axis=0))
    gaps = (y*y).sum(0)/2
    if not np.isfinite(gaps).all() or not np.all(err < 1.e-8):
        raise ValueError('unreliable triangular solve')
    return dict(gaps=gaps.tolist(), triangular_rcond=float(rcond),
                residual=err.tolist(), projected_norm=np.linalg.norm(p,axis=0).tolist())


def refine_light(matrix,rhs,coeff,limit):
    """Recenter the identical quadratic so the solver can resolve small improvements."""
    old = coeff[:,0]
    residual = rhs-matrix@old
    delta,_,_,nit = solve(matrix,residual[:,None],-old,np.full_like(old,np.inf),limit)
    x = old+delta[:,0]
    r = matrix@x-rhs
    if (x<0).any() or not r@r <= residual@residual+1.e-9:
        raise ValueError('infeasible or worse correction')
    # Check the final vector directly, including any roundoff in the addition.
    g = matrix.T@r
    p = np.where((x==0)&(g>0),0.,g)
    h = (matrix.T@matrix).tocsc()
    d = splu(h,permc_spec='MMD_AT_PLUS_A').solve(p)
    gap = .5*(p@d)
    if not (0<=gap<np.inf and np.linalg.norm(h@d-p)<=1.e-7*max(1.,np.linalg.norm(p))):
        raise ValueError('unstable correction')
    return x[:,None],np.array([.5*(r@r)]),np.array([gap]),nit
