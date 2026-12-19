import numpy as np
import pytest
from scipy import sparse
from scipy.optimize import nnls

from lenser.arc_dual import solve_light


def test_dual_brackets_independent_nonnegative_fit():
    rng = np.random.default_rng(563)
    for _ in range(10):
        a = rng.normal(size=(35,14))
        b = rng.normal(size=len(a))
        x, info = solve_light(sparse.csr_matrix(a),b,100,1.e-9)
        truth, residual = nnls(a,b)
        np.testing.assert_allclose(x,truth,atol=1.e-10)
        assert info['min_dual']>=0
        assert info['lower']-1.e-10 <= residual**2/2 <= info['loss']+1.e-10
    with pytest.raises(ValueError):
        solve_light(sparse.eye(3),np.ones(2),100,1.e-9)


def test_all_constrained_solution_and_zero_data():
    for b in (np.zeros(5),-np.ones(5)):
        x, info = solve_light(sparse.eye(5),b,100,1.e-9)
        np.testing.assert_array_equal(x,0.)
        assert info['gap'] <= 1.e-10


def test_reject_nonoverlapping_numerical_bounds():
    from scripts.s3_arc_dual import verify
    record = dict(lower=3.,loss=3.000001,gap=1.e-6,min_dual=0.)
    verify(record,dict(loss=3.000002,gap=2.e-6),1.e-5)
    for bad in (dict(loss=2.,gap=1.e-6),dict(loss=4.,gap=1.e-6)):
        with pytest.raises(ValueError,match='nonoverlapping'):
            verify(record,bad,1.e-5)
