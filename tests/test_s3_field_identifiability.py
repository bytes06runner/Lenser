import numpy as np
import pytest

from scripts import s3_field_identifiability as M


def test_rank_exact_and_order_invariant():
    m = 10**30
    rows = [[0,1,1],[m,m+1,0],[m+1,m+2,0]]
    assert M.rank(rows) == M.rank(rows[::-1]) == 3
    assert M.rank([[0,0],[2,3],[4,6]]) == 1


def test_all_designs_against_contrast_matrices():
    for n,models in M.study().items():
        n = int(n)
        for d in models.values():
            a = np.array(d["operator"])
            assert d["rank"] == np.linalg.matrix_rank(a)
            cov = np.diag(np.arange(n)+2.)
            for i,j in d["free"]:
                cov[i,j] = cov[j,i] = (i+j+1)/20
            x = [*cov.diagonal(),*(cov[i,j] for i,j in d["free"])]
            contrast = np.array([np.eye(n)[i]-np.eye(n)[j] for i,j in d["differences"]])
            np.testing.assert_allclose(a@x, np.diag(contrast@cov@contrast.T))
            null = np.eye(a.shape[1]) - np.linalg.pinv(a)@a
            assert d["identified"] == list(np.flatnonzero(np.linalg.norm(null[:n],axis=1)<1e-9))


def test_extra_visit_assumptions():
    assert M.design(3,[])["identified"] == [0,1,2]
    assert M.design(3,[(0,1)])["identified"] == []
    assert M.design(4,[(0,1)])["identified"] == [0,1,2,3]
    assert M.design(4,[(0,1),(2,3)])["identified"] == []
    with pytest.raises(ValueError):
        M.design(3,[(1,0)])
