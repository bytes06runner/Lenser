import numpy as np
import pytest
from scripts.s3_arc_separation import separation


def test_full_projection_and_noise_covariance():
    rng = np.random.default_rng(358)
    delta = rng.normal(size=(9,4))
    a,e = np.arange(9)<3,np.arange(9)>4
    h = rng.normal(size=(3,4))
    v = np.arange(1.,10.)
    b,n = rng.normal(size=(2,9))
    p = np.eye(9)[a]-h@np.eye(9)[e]
    c = p@np.diag(v)@p.T
    result = separation(delta,a,e,h,c,v,b,n)
    z = np.linalg.solve(np.linalg.cholesky(c),p@delta)
    np.testing.assert_allclose(result['actual'],np.linalg.norm(z,axis=0))
    np.testing.assert_allclose(result['sd'],result['actual'])
    np.testing.assert_allclose(result['smooth'],b@p.T@np.linalg.inv(c)@p@delta)
    assert (result['crop']>=result['support']).all()
    with pytest.raises(ValueError):
        separation(delta,a,e|a,h,c,v,b,n)


def test_projected_optimum_equals_explicit_row_projection():
    from scripts.s3_arc_projection_gap import optimal
    a,b = np.array([True,False,False]),np.array([False,True,False])
    delta = np.array([[1.,2.],[2.,-3.],[4.,1.]])
    v = np.array([1.,4.,1.])
    result = optimal(delta,a,b,np.array([[1.]]),v,np.ones(3),np.zeros(3))
    np.testing.assert_allclose(result['actual'],np.array([1.,5.])/np.sqrt(5))
    np.testing.assert_allclose(result['smooth'],0.)


def test_budget_squares_before_differencing():
    from scripts.s3_arc_projection_gap_report import budget
    np.testing.assert_allclose(budget(10.,8.,5.,3.),[.36,.39,.16,.09])
    with pytest.raises(ValueError):
        budget(10.,8.,9.,3.)
