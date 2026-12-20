"""Linear error prediction excluding the span of a fitted halo bank."""
import numpy as np
from scipy.linalg import solve_triangular


def protected_gain(cov, target, donor, templates):
    """Minimize residual variance subject to gain @ donor_templates == 0."""
    if (target.dtype != bool or donor.dtype != bool or target.ndim != 1
            or donor.shape != target.shape or np.any(target & donor)
            or not target.any() or cov.shape != (target.size, target.size)
            or templates.ndim != 2 or templates.shape[0] != target.size
            or not templates.shape[1]):
        raise ValueError("invalid masks, covariance or template bank")
    if not donor.any():
        return np.zeros((target.sum(), 0)), 0
    lower = np.linalg.cholesky(cov[np.ix_(donor, donor)])
    cross = solve_triangular(lower, cov[np.ix_(donor, target)], lower=True)
    bank = solve_triangular(lower, templates[donor], lower=True)
    u, s, _ = np.linalg.svd(bank, full_matrices=False)
    rank = int(np.sum(s > s.max() * max(bank.shape) * np.finfo(s.dtype).eps))
    if rank == donor.sum():
        return np.zeros_like(cross.T), rank
    basis = u[:, :rank]
    orthogonal = cross - basis @ (basis.T @ cross)
    gain = solve_triangular(lower.T, orthogonal, lower=False).T
    np.testing.assert_allclose(gain @ templates[donor], 0., atol=1e-7)
    return gain, rank


def predict(cov, target, donor, templates, observed):
    gain, rank = protected_gain(cov, target, donor, templates)
    # Only disjoint donor residuals can enter the fitted correction.
    return gain @ observed[donor], gain, rank


def mean_gain(cov, target, donor, templates, *, scatter=True):
    """Preserve mean donor signal and penalize expected removal under uniform offsets."""
    if templates.ndim != 2 or not templates.shape[1] or not np.isfinite(templates).all():
        raise ValueError("empty or nonfinite bank")
    mean = templates.mean(axis=1, keepdims=True)
    adjusted = cov.copy()
    if scatter:
        deviation = templates[donor] - mean[donor]
        adjusted[np.ix_(donor, donor)] += deviation @ deviation.T / templates.shape[1]
    return protected_gain(adjusted, target, donor, mean)[0]
