"""Predict light-grid sensitivity with fixed exterior geometry, without halo labels."""
import numpy as np
from scipy import sparse
from scipy.linalg import solve_triangular
from scipy.sparse.linalg import splu


def light_operator(design, prior, keep, held, variance):
    """Map only exterior counts to the fixed held pixels, with signed light."""
    if (keep.dtype != bool or held.dtype != bool or not keep.any() or not held.any()
            or np.any(keep & held) or not np.all(variance[keep] > 0)):
        raise ValueError("invalid regions or exterior variance")
    e, h = design[keep], design[held]
    weighted = e.T @ sparse.diags(1. / variance[keep])
    normal = (prior + weighted @ e).tocsc()
    factor = splu(normal, permc_spec="MMD_AT_PLUS_A")

    def apply(exterior):
        if exterior.shape != (e.shape[0],):
            raise ValueError("expected exterior vector")
        rhs = weighted @ exterior
        z = factor.solve(rhs)
        if not np.isfinite(z).all() or np.linalg.norm(normal @ z - rhs) > 1e-7 * np.linalg.norm(rhs):
            raise ValueError("unstable phase fit")
        return h @ z

    return apply


def predict(operators, lower, keep, image):
    """Fix the predicted error and uncertainty span before testing components."""
    def shifts(exterior):
        predictions = np.column_stack([op(exterior) for op in operators])
        delta = predictions[:, 1:] - predictions[:, :1]
        return solve_triangular(lower, delta, lower=True)

    changes = shifts(image[keep])
    u, s, _ = np.linalg.svd(changes, full_matrices=False)
    tol = s[0] * max(changes.shape) * np.finfo(float).eps
    q = u[:, s > tol]
    if not q.shape[1]:
        raise ValueError("no grid variation")

    def response(exterior):
        return shifts(exterior).sum(axis=1) / len(operators)

    return q, changes.sum(axis=1) / len(operators), response


def alignment(q, columns, seed, frames):
    """Compare component fractions against the same isotropic frames."""
    n, rank = q.shape
    np.testing.assert_allclose(q.T @ q, np.eye(rank), atol=1e-10)
    scale = np.linalg.norm(columns, axis=0)
    if not np.all(np.isfinite(scale) & (scale > 0)) or not 0 < rank < n:
        raise ValueError("invalid contrast or rank")
    unit = columns / scale
    values = np.sum((q.T @ unit)**2, axis=0)
    rng = np.random.default_rng(seed)
    random = []
    for _ in range(frames):
        basis = np.linalg.qr(rng.standard_normal((n, rank)), mode="reduced")[0]
        random.append(np.sum((basis.T @ unit)**2, axis=0))
    return values, np.asarray(random)


def risk(error, prediction):
    return [float(z @ z) for z in (error, error - prediction)]
