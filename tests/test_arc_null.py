import numpy as np
import pytest
from scipy import sparse
from lenser.arc_null import project,scores


def test_smooth_scene_removes_regularization_and_agrees_with_augmented_lstsq():
    rng = np.random.default_rng(931)
    a = rng.normal(size=(32,6))
    d = np.diff(np.eye(6),axis=0)
    t = rng.normal(size=(32,7))
    r,x = rng.normal(size=32),rng.normal(size=6)
    def calc(v):
        return project(v,t,sparse.csr_matrix(a),sparse.csc_matrix(d.T@d),x)
    def cost(v):
        m = np.vstack([a,d])
        rhs = np.r_[v,-d@x]
        residual = rhs-m@np.linalg.lstsq(m,rhs,rcond=None)[0]
        return residual@residual/2
    data = calc(r)
    np.testing.assert_allclose(scores(data,1.)['joint'],[cost(r)-cost(r-col) for col in t.T])
    null = calc(r*0)
    np.testing.assert_allclose(null['bias'],data['bias'])
    np.testing.assert_allclose(scores(null,1.)['guarded'],0.)
    np.testing.assert_allclose(null['robust'],data['variance'])
    assert np.all(data['robust']>=data['variance']-1.e-10)
    direct = np.array([calc(e)['center'] for e in np.eye(len(r))])
    np.testing.assert_allclose(data['robust'],np.maximum(r*r,1.)@(direct**2))
    with pytest.raises(ValueError):
        calc(r*np.nan)
