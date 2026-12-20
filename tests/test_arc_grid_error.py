import numpy as np
import pytest
from scipy import sparse
from lenser import arc_grid_error as G


def test_prediction_matches_dense_fit_with_correlated_pixels_and_no_hidden_values():
    rng = np.random.default_rng(36)
    keep = np.arange(19) < 10
    held = np.arange(19) > 11
    data = rng.normal(size=len(keep))
    var = rng.uniform(.1, 2., size=len(keep))
    prior = np.diag(rng.uniform(.5, 3., size=5))
    a = rng.normal(size=(held.sum(), held.sum()))
    lower = np.linalg.cholesky(a @ a.T + np.eye(len(a)))
    ops, reference = [], []
    for design in rng.normal(size=(4, len(keep), 5)):
        ops.append(G.light_operator(sparse.csr_matrix(design), sparse.csc_matrix(prior), keep, held, var))
        design_fit = np.vstack([design[keep] / np.sqrt(var[keep, None]), np.sqrt(prior)])
        rhs = np.r_[data[keep] / np.sqrt(var[keep]), np.zeros(len(prior))]
        z = np.linalg.lstsq(design_fit, rhs, rcond=None)[0]
        reference.append(design[held] @ z)
    q, b, apply = G.predict(ops, lower, keep, data)
    r = np.linalg.solve(lower, np.asarray(reference).T)
    np.testing.assert_allclose(b, r.mean(1) - r[:, 0])
    centered = r - r.mean(1, keepdims=True)
    np.testing.assert_allclose(q @ q.T, centered @ np.linalg.pinv(centered), atol=1e-10)
    q2, b2, _ = G.predict(ops, lower, keep, np.where(keep, data, np.nan))
    np.testing.assert_array_equal(q2, q)
    np.testing.assert_array_equal(b2, b)
    np.testing.assert_allclose(apply(-2 * data[keep]), -2 * b)
    with pytest.raises(ValueError, match='invalid regions'):
        G.light_operator(sparse.csr_matrix(design), sparse.csc_matrix(prior), keep, keep, var)


def test_rank_deficient_changes_and_paired_random_frames():
    keep = np.array([True, False, False])
    ops = [lambda x, k=k: np.array([k*x[0], 0., 0.]) for k in (0,1,1,2)]
    q, b, _ = G.predict(ops, np.eye(3), keep, np.ones(3))
    assert q.shape == (3, 1)
    np.testing.assert_allclose(b, [1., 0., 0.])
    columns = np.eye(3)[:, [0, 1, 0]]
    actual, null = G.alignment(q, columns, [2, 3], 128)
    np.testing.assert_allclose(actual, [1., 0., 1.])
    np.testing.assert_array_equal(null[:, 0], null[:, 2])
    np.testing.assert_array_equal(null, G.alignment(q, columns, [2, 3], 128)[1])
    assert abs(null.mean()-1/3) < .08
    with pytest.raises(ValueError, match='no grid variation'):
        G.predict(ops, np.eye(3), keep, np.zeros(3))
    with pytest.raises(ValueError, match='contrast'):
        G.alignment(q, 0*columns, [2, 3], 128)


def test_alignment_does_not_imply_correct_sign():
    x = np.array([1., -2.])
    assert G.risk(x, x) == [5., 0.]
    assert G.risk(x, -x) == [5., 20.]
