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
