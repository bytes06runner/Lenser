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
