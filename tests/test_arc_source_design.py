import numpy as np
import pytest
from scipy import sparse
from scripts import s3_arc_source_design as Y


def test_peak_and_variance_are_distinct():
    design = sparse.csr_matrix([[1., 0], [0, 1], [.3, .7], [1, 0]])
    prior = sparse.csc_matrix([[1., -1], [-1, 1.]])
    e = np.arange(4)<2
    v = np.array([3., .5])
    for p in (1., 4.):
        s, err = Y.conditional(p*design, prior, e, ~e, v, p)
        h = design[~e].toarray()
        expected = h@np.linalg.inv(prior.toarray()/p**2 + np.diag(1/v))@h.T
        np.testing.assert_allclose(s, expected)
        assert err < 1e-9
    with pytest.raises(ValueError):
        Y.conditional(design, prior, e, e, v, 1)
    with pytest.raises(ValueError):
        Y.conditional(design, prior, e, ~e, -v, 1)
    with pytest.raises(AssertionError):
        Y.check_matrix(design, design[[1,0,2,3]])
