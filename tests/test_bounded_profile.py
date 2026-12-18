import numpy as np
import pytest
from scipy import sparse
from scipy.optimize import lsq_linear
from lenser.bounded_profile import solve


def test_box_fit_against_active_set_and_objective_bound():
    rng = np.random.default_rng(51)
    m = rng.normal(size=(50,14))
    rhs = rng.normal(size=(50,8))
    lo = np.r_[np.full(4,-.1), np.zeros(10)]
    hi = np.r_[np.full(4,.1), np.full(10,np.inf)]
    x, c, gaps, _ = solve(sparse.csr_matrix(m),rhs,lo,hi,1000)
    for i, y in enumerate(rhs.T):
        ref = lsq_linear(m,y,bounds=(lo,hi),method='bvls',tol=1.e-13)
        assert ((x[:,i]>=lo)&(x[:,i]<=hi)).all()
        np.testing.assert_allclose(x[:,i],ref.x,atol=1.e-6)
        assert c[i]-gaps[i]-1.e-10 <= ref.cost <= c[i]+1.e-10
        assert gaps[i] < 1.e-7


def test_enforces_physical_bounds_on_both_members():
    x, _, _, _ = solve(sparse.eye(2),np.array([[-2.,-3.],[4.,9.]]),
                       np.array([0.,-.5]), np.array([np.inf,.5]), 10)
    np.testing.assert_array_equal(x, [[0.,0.],[.5,.5]])
    with pytest.raises(ValueError):
        solve(sparse.eye(2),np.eye(2),np.ones(2),np.full(2,2.),10)


def test_qr_gap_handles_nearly_parallel_columns():
    from lenser.bounded_profile import qr_gap
    # Small orthogonal component can vanish in the rounded normal equations.
    a = sparse.csr_matrix([[2.**22, 2.**22],[0., 3./64]])
    rhs = np.array([[0., 0.], [1./64, 1./1024]])
    lo, hi = np.array([-.5,0.]), np.array([.5,np.inf])
    out = qr_gap(a,rhs,lo,hi,np.zeros_like(rhs))
    # Exact interior solution is feasible with zero cost.
    np.testing.assert_allclose(out['gaps'],(rhs**2).sum(0)/2,rtol=1.e-8,atol=0.)
    assert out['triangular_rcond'] < 1.e-6
    with pytest.raises(ValueError):
        qr_gap(a,rhs,lo,hi,-np.ones_like(rhs))
