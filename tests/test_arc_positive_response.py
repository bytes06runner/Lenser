import numpy as np
import pytest
from scipy import sparse
from scipy.optimize import nnls
from lenser.arc_positive_response import active, Source


def test_solver():
    rng = np.random.default_rng(57)
    for _ in range(15):
        m = rng.normal(size=(20,9))
        y = rng.normal(size=20)
        x,_ = active(sparse.csc_matrix(m.T@m),m.T@y,np.ones(9))
        np.testing.assert_allclose(x,nnls(m,y)[0],atol=1e-10)


def test_scale_and_kink():
    e = np.array([True, True, False])
    design = sparse.csr_matrix([[1.,0.],[0.,1.],[.2,.8]])
    g = sparse.csr_matrix([[-1.,1.]])
    state = dict(peak=2., design=design, gradient=g, prior=g.T@g, data=np.array([2.,-2.,np.nan]),
                 coeff=np.array([1.6,0.]), var=np.ones(3))
    src = Source(state,e,~e)
    step = np.array([0.,3.])
    diff,x,rhs,d = src.perturb(step)
    assert d['changed']==1
    np.testing.assert_allclose(x,nnls(src.matrix.toarray(),rhs)[0])
    assert not np.allclose(diff, -src.perturb(-step)[0])
    with pytest.raises(ValueError):
        Source(state,e,e)
