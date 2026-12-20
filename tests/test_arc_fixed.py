import numpy as np
import pytest
from lenser import arc_fixed as F


@pytest.mark.parametrize('use_donor',[False,True])
def test_trace_matches_direct_transformed_quadratic(use_donor):
    rng = np.random.default_rng(317)
    e = np.arange(20)<9
    a = (np.arange(20)>=9)&(np.arange(20)<13)
    b = (np.arange(20)>=15)&use_donor
    n = (a|b).sum()
    op = rng.normal(size=(n,e.sum()))
    bases = rng.normal(size=(n,5))
    w = np.eye(n)+bases@bases.T
    cov = w+np.ones_like(w)
    vals = rng.normal(size=(20,6))
    vals[:,0] = vals[:,1:4].sum(1)
    raw = F.residual(op,cov,w,e,a,b,vals)
    measured = F.components(raw[0],raw)
    g = w[:4,4:]@np.linalg.inv(w[4:,4:])
    k = np.column_stack([np.eye(4),-g])
    change = k@(vals[a|b]-op@vals[e])
    weighted = np.linalg.solve(k@cov@k.T,change[:,4:])
    np.testing.assert_allclose(measured['score'],((change[:,:1]-.5*change[:,4:])*weighted).sum(0))
    np.testing.assert_allclose(measured['noise'],change[:,3]@weighted)
    with pytest.raises(ValueError):
        F.residual(op,cov,w,e,a,a,vals)
    weight = F.coefficients(raw,op,cov,w,e,a,b)
    np.testing.assert_allclose(weight.T@vals[:,:4],weighted.T@change[:,:4])
    assert not weight[~(e|a|b)].any()
