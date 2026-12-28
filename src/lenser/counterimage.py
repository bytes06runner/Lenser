"""Forward positions for a softened isothermal potential plus external shear."""
import numpy as np
from scipy.optimize import brentq, least_squares, linear_sum_assignment
from scipy.spatial.distance import cdist


def matrices(p):
    """Trace-two shape Q, trace-free tidal field G in east/north coordinates."""
    b, core, e, f, g, h = p
    if (not np.isfinite(p).all() or min(b, core) <= 0
            or np.hypot(e, f) >= 1 or np.hypot(g, h) >= 1):
        raise ValueError("invalid lens")
    return np.array([[1-e, -f], [-f, 1+e]]), np.array([[g, h], [h, -g]])


def trace(x, ratio, p):
    """Back-project x. Strength and shear are for unit D_ls/D_s."""
    q, shear = matrices(p)
    v = x @ q
    r = np.sqrt(p[1]**2 + (v*x).sum(axis=-1, keepdims=True))
    return x - np.asarray(ratio)[..., None]*(p[0]*v/r + x @ shear)


def predict(anchor, ratio, p):
    """Enumerate other stationary images without any target count or coordinates.

    Write A = I - ratio G and diagonalize Q in the metric of A.
    In that basis (1 - pole_i/t) y_i = beta_i. Substitution into
    t² = core² + sum(lambda_i y_i²) gives a strictly convex function
    between consecutive positive poles. Bracket on each side of its
    minimum, including the central, often demagnified image.
    """
    if not 0 < ratio < 1 or anchor.shape != (2,) or not np.isfinite(anchor).all():
        raise ValueError("invalid anchor or distance ratio")
    q, shear = matrices(p)
    a = np.eye(2) - ratio*shear
    d, u = np.linalg.eigh(a)
    inv = (u/np.sqrt(d)) @ u.T
    lam, rot = np.linalg.eigh(inv @ q @ inv)
    basis = inv @ rot
    beta = trace(anchor, ratio, p) @ basis
    poles = p[0]*ratio*lam
    weights = lam*beta**2
    if np.linalg.norm(beta) < 1e-10:
        raise ValueError("central alignment")
    if np.ptp(poles) < 1e-12:
        # For a repeated eigenvalue the image is radial in this basis.
        splits = [poles.mean()]
    elif np.min(abs(beta)) < 1e-10:
        raise ValueError("axis alignment needs a singular root treatment")
    else:
        splits = list(poles)

    def equation(t):
        return (p[1]/t)**2 + np.sum(weights/(t-poles)**2) - 1

    def slope(t):
        return -2*((p[1]**2)/t**3 + np.sum(weights/(t-poles)**3))

    # Finite endpoints so bracketing never crosses a singularity.
    pad = 1e-11
    roots = []
    for lo, hi in zip([0.] + splits[:-1], splits):
        left, right = lo+pad, hi-pad
        if left >= right or min(equation(left), equation(right)) <= 0:
            raise ValueError("unresolved pole")
        minimum = brentq(slope, left, right, xtol=1e-14)
        if abs(equation(minimum)) < 1e-10:
            raise ValueError("degenerate caustic")
        if equation(minimum) < 0:
            roots.extend([brentq(equation, left, minimum, xtol=1e-14),
                          brentq(equation, minimum, right, xtol=1e-14)])
    end = splits[-1] + np.sqrt(p[1]**2 + weights.sum()) + 1
    roots.append(brentq(equation, splits[-1]+pad, end, xtol=1e-14))
    x = (beta/(1-poles/np.array(roots)[:, None])) @ basis.T
    if not np.allclose(trace(x, ratio, p), trace(anchor, ratio, p), atol=1e-6, rtol=0):
        raise ValueError("forward solution does not close")
    known = np.linalg.norm(x-anchor, axis=1) <= 1e-5
    if known.sum() != 1:
        raise ValueError("ambiguous anchor")
    return x[~known]


def jacobian(x, ratio, p):
    """Derivative of the source location with respect to the observed position."""
    q, shear = matrices(p)
    v = x @ q
    r = np.sqrt(p[1]**2 + np.sum(x*v, axis=-1))[..., None, None]
    outer = v[..., :, None] * v[..., None, :]
    return np.eye(2) - np.asarray(ratio)[..., None, None]*(shear + p[0]*(q/r - outer/r**3))


def shifts(beta, jac):
    """Least image-plane shifts to a common source, linearized at measured rays."""
    n = len(beta)
    idx = np.arange(n-1)
    a = np.zeros((n-1, 2, n, 2))
    a[:, :, 0] = -jac[0]
    a[idx, :, idx+1] = jac[1:]
    delta, _, rank, _ = np.linalg.lstsq(a.reshape(2*(n-1), 2*n),
                                         (beta[0]-beta[1:]).ravel(), rcond=None)
    if n < 2 or rank != 2*(n-1) or not np.isfinite(delta).all():
        raise ValueError("rank-deficient image shifts")
    return delta.reshape(n, 2)


def fit(systems, arm, cfg, *, image_metric=False):
    """Fit only training systems. Marginal source location is the group mean."""
    axes = {"round_shear": [0, 1, 4, 5], "oval_shear": list(range(6)),
            "oval_only": [0, 1, 2, 3]}[arm]
    x = np.vstack([s["x"] for s in systems])
    n = np.array([len(s["x"]) for s in systems])
    start = np.cumsum(n)-n
    group = np.repeat(np.arange(len(n)), n)
    ratio = np.array([s["ratio"] for s in systems])[group]
    scale = float(np.median(np.linalg.norm(x, axis=1)))
    el, sh = cfg["shape_component_limit"], cfg["shear_component_limit"]
    ranges = np.array([cfg["strength_range"], cfg["core_range"],
                       [-el, el], [-el, el], [-sh, sh], [-sh, sh]])[axes]
    ranges[:2] *= scale

    def full(v):
        out = np.zeros(6)
        out[axes] = v
        return out

    def residual(v):
        b = trace(x, ratio, full(v))
        if image_metric:
            jac = jacobian(x, ratio, full(v))
            delta = np.vstack([shifts(b[i:i+k], jac[i:i+k]) for i, k in zip(start, n)])
            return (delta/np.sqrt(n[group, None])).ravel()
        mean = np.add.reduceat(b, start, axis=0)/n[:, None]
        return ((b-mean[group])/np.sqrt(n[group, None])).ravel()

    init = np.array([scale/np.median(ratio), scale*0.1, 0, 0, 0, 0])[axes]
    result = least_squares(residual, init, bounds=ranges.T, x_scale="jac",
                           max_nfev=cfg["max_nfev"])
    if not result.success or not np.isfinite(result.cost):
        raise ValueError("fit failed")
    return full(result.x), np.array(axes)[result.active_mask != 0].tolist()


def score(predicted, truth, cap, radius):
    """Order-one OSPA plus a separate maximum-cardinality radius match."""
    if (not len(truth) or not cap > 0 or not radius > 0
            or not np.isfinite(predicted).all() or not np.isfinite(truth).all()):
        raise ValueError("invalid scoring input")
    dist = cdist(predicted, truth)
    loss = np.minimum(dist, cap)
    ix = linear_sum_assignment(loss)
    count = max(dist.shape)
    total = float(loss[ix].sum() + cap*abs(len(truth)-len(predicted)))
    far = (dist > radius).astype(int)
    hits = int(min(dist.shape) - far[linear_sum_assignment(far)].sum())
    return dict(loss=total/count, fraction=hits/len(truth), unmatched=len(predicted)-hits,
                hits=hits, targets=len(truth), predictions=len(predicted))
