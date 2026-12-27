import numpy as np
import pytest

from scripts import s3_arc_lens_pool as M


def test_pool_before_solving_and_exposure_order():
    a,b = np.diag([1.,3.]),np.diag([7.,1.])
    k = M.pool([a,b,a,b])
    np.testing.assert_array_equal(k,np.diag([4.,2.]))
    np.testing.assert_array_equal(M.pool([b,b,a,a]),k)
    x = np.array([4.,2.])
    t = np.eye(2)
    raw,en = M.score(x,np.zeros(2),t,k)
    np.testing.assert_allclose(raw,[1.,1.])
    np.testing.assert_allclose(en,[.25,.5])
    assert not np.allclose(raw,(np.linalg.solve(a,x)+np.linalg.solve(b,x))/2)


def test_bad_covar_or_template():
    k = np.eye(2)
    with pytest.raises(np.linalg.LinAlgError):
        M.pool([k,-.1*k])
    with pytest.raises(ValueError):
        M.pool([k,np.array([[1.,0.],[.1,1.]])])
    with pytest.raises(ValueError):
        M.score(np.ones(2),np.zeros(2),np.zeros((2,1)),k)


def test_changing_truth_split_leaves_observed_score_unchanged():
    x = np.array([4.,5.])
    def record(signal):
        held = np.column_stack([x,x-signal,signal])
        return M.measured(x,held,np.ones(2),np.eye(2),np.eye(2))
    a,b = record(x),record(x/2)
    assert a['observed']==b['observed'] and a['energy']==b['energy']
    assert a['q']!=b['q']
