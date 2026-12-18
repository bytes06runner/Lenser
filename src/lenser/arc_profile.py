"""Reference calculation for a nonnegative source fitted separately per halo.

Every design maps the same source nodes into the same detector pixels. The
foreground mapping, noise weights, smoothing operator and data are fixed.
"""
import numpy as np
from scipy import sparse

from lenser.bounded_profile import solve, refine_light


def compare_light(obs, weights, smoothing, null, alternatives, *, limit, tolerance):
    """Compare frozen and re-optimised light with the same penalised loss.

    Alternatives may be a generator so memory need not scale with grid size.
    Neither the true source nor any injection parameters are inputs.
    """
    obs, weights = np.asarray(obs), np.asarray(weights)
    if (obs.ndim != 1 or weights.shape != obs.shape or not np.isfinite(obs).all()
            or not np.isfinite(weights).all() or not (weights > 0).all()
            or not 0 < tolerance < 1 or limit < 1):
        raise ValueError('invalid observations or settings')
    if null.shape[0] != len(obs) or smoothing.shape[1] != null.shape[1]:
        raise ValueError('incompatible grids')
    rhs = np.r_[obs*weights, np.zeros(smoothing.shape[0])]
    n = null.shape[1]

    def matrix(design):
        if design.shape != null.shape:
            raise ValueError('changed source or detector grid')
        return sparse.vstack([sparse.diags(weights)@design, smoothing], format='csr')

    def fit(a, start):
        # Solve for increments. For the alternative the zero increment
        # reproduces the entire frozen-light fit, including its penalty.
        delta, loss, gap, steps = solve(a, (rhs-a@start)[:, None], -start,
                                        np.full(n, np.inf), limit)
        x = start+delta[:, 0]
        retries = 0
        iterations = steps[0]
        while gap[0] > tolerance*max(1.,loss[0]) and retries < 2:
            corrected,loss,gap,nit = refine_light(a,rhs,x[:,None],limit)
            x = corrected[:,0]
            iterations += nit[0]
            retries += 1
        residual = a@x-rhs
        value = float(residual@residual)/2
        if (not np.all(x >= 0) or not np.isfinite(value)
                or abs(value-loss[0]) > 1.e-9*max(1.,value)
                or not 0 <= gap[0] <= tolerance*max(1.,value)):
            raise ValueError('inaccurate light fit')
        return x, dict(loss=value, gap=float(gap[0]), iterations=iterations, retries=retries)

    x, base = fit(matrix(null), np.zeros(n))
    candidates = []
    for design in alternatives:
        a = matrix(design)
        r = a@x-rhs
        frozen = float(r@r)/2
        _, fitted = fit(a, x)
        if fitted['loss'] > frozen + 1.e-9*max(1.,frozen):
            raise ValueError('re-optimisation increased the loss')
        candidates.append(dict(frozen=base['loss']-frozen,
                               profiled=base['loss']-fitted['loss'], **fitted))
    if not candidates:
        raise ValueError('empty search')
    return dict(null=base, candidates=candidates)
