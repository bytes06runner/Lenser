import numpy as np
import pytest
from scipy import sparse
from lenser import arc_lens_update as U


def test_scalar_posterior_versus_joint_normal_matrix():
    rng = np.random.default_rng(319)
    d = rng.normal(size=(19,7))
    b = rng.normal(size=19)
    v = 1.+rng.random(19)
    p = np.diag(np.arange(7))
    scale, weight = U.amplitude(sparse.csr_matrix(d), sparse.csc_matrix(p), b, v)
    full = np.column_stack([d,b])
    joint = full.T/v@full+np.diag(np.r_[np.diag(p),1.])
    post = np.linalg.inv(joint)
    np.testing.assert_allclose(scale,post[-1,-1])
    np.testing.assert_allclose(weight,post[-1]@full.T/v)
    v0,w = U.amplitude(sparse.csr_matrix(d),sparse.csc_matrix(p),d[:,0],v)
    assert v0 == pytest.approx(1.)
    np.testing.assert_allclose(w,0.,atol=1.e-12)


def test_three_marginal_effects_and_symmetry():
    r = np.ones((4,6))
    base = (r, np.eye(4))
    for i,key in enumerate(['mean','template','covariance']):
        a,b = r.copy(),np.eye(4)
        if i==0:
            a[:,0] *= 2
        elif i==1:
            a[:,4:] *= 2
        else:
            b *= 2
        after = a,b
        f = U.attribution(base,after)
        rev = U.attribution(after,base)
        for name in f:
            np.testing.assert_allclose(f[name],-np.array(rev[name]))
            assert bool(np.linalg.norm(f[name])) == (name==key)
