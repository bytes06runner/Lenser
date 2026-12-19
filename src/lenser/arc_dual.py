"""Block active-set check of nonnegative light fits with a feasible residual dual."""
import numpy as np
from scipy.sparse.linalg import spsolve


def solve_light(matrix, rhs, limit, relative_gap):
    """Cold start. Accept only a primal/dual pair bracketing the optimum."""
    a = matrix.tocsr()
    if (rhs.shape != (a.shape[0],) or not np.isfinite(rhs).all() or
            not np.isfinite(a.data).all() or not 0 < relative_gap < 1 or limit < 1):
        raise ValueError('invalid system')
    n = a.shape[1]
    h = (a.T @ a).tocsc()
    offsets = a.T @ rhs
    direction = a @ spsolve(h, np.ones(n))
    unity = a.T @ direction
    if not np.isfinite(unity).all() or np.min(unity) <= 0:
        raise ValueError('no interior dual direction')
    free = np.ones(n, dtype=bool)
    visited = set()
    for step in range(1, limit+1):
        key = free.tobytes()
        if key in visited:
            raise ValueError('repeated active set')
        visited.add(key)
        x = np.zeros(n)
        if free.any():
            reduced = h[free, :][:, free]
            x[free] = spsolve(reduced, offsets[free])
        res = a @ x - rhs
        gradient = a.T @ res
        drop = free & (x < 0)
        release = (~free) & (gradient < 0)
        if not drop.any():
            # Dual variable y has A.T@y >= 0. Correct rounding in the
            # least-squares residual by moving along an interior ray.
            shift = max(0., np.max(-gradient / unity))
            eps = np.finfo(float).eps
            scale = max(1., np.max(abs(a).T @ abs(res)))
            shift += eps*scale*32/np.min(unity)
            y = res + shift*direction
            dual_gradient = a.T @ y
            loss = float(res@res)/2
            lower = float(-rhs@y-y@y/2)
            exact_gap = float((res-y)@(res-y)/2+x@dual_gradient)
            if (np.min(dual_gradient) >= 0 and np.isfinite([loss,lower,exact_gap]).all()
                    and 0 <= exact_gap <= relative_gap*max(1.,loss)
                    and abs(loss-lower-exact_gap) <= 1.e-9*max(1.,loss)):
                return x, dict(loss=loss, lower=lower, gap=exact_gap, steps=step,
                               min_dual=float(np.min(dual_gradient)))
        if not np.isfinite(x).all() or not (drop.any() or release.any()):
            raise ValueError('could not certify objective')
        free[drop] = False
        free[release] = True
    raise ValueError('pivot budget exhausted')
