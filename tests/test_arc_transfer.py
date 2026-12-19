import numpy as np
import pytest
from scipy import sparse
from scipy.optimize import nnls

from lenser.arc_transfer import remaining,compare


def test_response_matches_explicit_constrained_refits():
    rng = np.random.default_rng(33)
    a = rng.uniform(size=(30,6))
    penalty = np.diff(np.eye(6),axis=0)
    y = a@np.array([3.,4.,-4.,3.,-5.,2.])
    t = rng.normal(size=(30,7))
    def fit(data):
        return nnls(np.vstack([a,penalty]),np.r_[data,np.zeros(len(penalty))])[0]
    z = fit(y)
    assert 0<(z==0).sum()<len(z)
    q = remaining(sparse.csr_matrix(a),sparse.csc_matrix(penalty.T@penalty),z,t,batch=2)
    for delta,approx in zip(t.T,q.T,strict=True):
        updated = fit(y+1.e-4*delta)
        np.testing.assert_array_equal(updated>0,z>0)
        np.testing.assert_allclose(approx,delta-a@(updated-z)/1.e-4,atol=1.e-8)
    r = y-a@z
    for label,v in [('raw',t),('transferred',q)]:
        np.testing.assert_allclose(compare(r,t,q)[label],.5*(r@r-np.sum((r[:,None]-v)**2,axis=0)))


def test_reject_empty_support():
    with pytest.raises(ValueError):
        remaining(sparse.eye(2),sparse.eye(2),np.zeros(2),np.ones((2,3)))
