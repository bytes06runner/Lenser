import numpy as np
import pytest

from lenser.arc_scale import nested, searches


def test_polar_search_preserves_reference_and_wraps():
    scan = dict(angles=4, radii=[1., 2.])
    grid, count = nested(scan, 2)
    assert count == 8 and len(grid) == 24
    assert len(set(map(tuple, grid.round(10)))) == 24
    np.testing.assert_allclose(grid[:4], [[1,0],[0,1],[-1,0],[0,-1]], atol=1e-14)
    np.testing.assert_allclose(grid[4:8], 2*grid[:4])
    assert np.count_nonzero(np.isclose(np.linalg.norm(grid,axis=1),1.5)) == 8
    with pytest.raises(ValueError):
        nested(dict(scan, radii=[1.,1.]), 2)


def test_blind_maximum_includes_added_locations_and_both_masses():
    m = np.array([[[1, 2, 4], [3, -2, 0]], [[0, 0, 0], [1, 2, 3]]])
    out = searches(m, 2)
    np.testing.assert_array_equal(out['both_fine'], [[3,2,4],[1,2,3]])
    np.testing.assert_array_equal(out['both_coarse'].max(-1), [3,2])
    np.testing.assert_array_equal(out['small_fine'].max(-1), [3,3])
    np.testing.assert_array_equal(out['reference_coarse'].max(-1), [2,0])
    with pytest.raises(ValueError):
        searches(m[:,:1], 2)


def test_factored_projection_commutes_with_permutation_and_positive_rescaling():
    from scipy import sparse
    from lenser.arc_null import _factor, project, scores
    rng = np.random.default_rng(567)
    design = sparse.csr_matrix(rng.normal(size=(20, 4)))
    prior = sparse.eye(4)
    r, t, params = rng.normal(size=20), rng.normal(size=(20, 6)), rng.normal(size=4)
    base = project(r, t, design, prior, params)
    factor = _factor(design, prior)
    perm = rng.permutation(t.shape[1])
    for idx in np.array_split(perm, 2):
        chunk = project(r, t[:, idx], design, prior, params, factor=factor)
        for key in chunk:
            np.testing.assert_allclose(chunk[key], base[key][idx])
    scaled = project(r, 0.2*t, design, prior, params, factor=factor)
    np.testing.assert_allclose(scores(base, 1.)['guarded'], scores(scaled, 1.)['guarded'])
