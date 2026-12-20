import numpy as np
from scipy import sparse
import pytest

from lenser import arc_block, arc_context


@pytest.mark.parametrize('scale',[1.,1.e6])
def test_block_joint_prediction_matches_augmented_dense_least_squares(scale):
    rng = np.random.default_rng(312)
    src = rng.normal(size=(42,9))
    j = rng.normal(size=(42,3))
    j[:,0] += src[:,0]*2
    weights = np.array([scale,1.,1./scale])
    ext = np.arange(42)<29
    held = ~ext
    y = rng.normal(size=len(ext))
    y[held] = np.nan
    var = rng.uniform(.5,3.,len(ext))
    prior = arc_context.precision(3,.8)
    args = (sparse.csr_matrix(src),sparse.csr_matrix(j*weights),prior,ext,held,y,var)
    mu,cov,op,within = arc_block.predict(*args)
    x = np.column_stack((src,j))
    grid = np.eye(9).reshape(3,3,9)
    penalty = np.vstack([np.diff(grid,axis=k).reshape(-1,9) for k in (0,1)])/.8
    augmented = np.vstack([x[ext]/np.sqrt(var[ext,None]), np.pad(penalty,((0,0),(0,3)))])
    pinv = np.linalg.pinv(augmented)
    projection = x[held]@pinv
    expected = projection[:,:ext.sum()]/np.sqrt(var[ext])
    np.testing.assert_allclose(op,expected,atol=1.e-11)
    np.testing.assert_allclose(mu,expected@y[ext],atol=1.e-11)
    np.testing.assert_allclose(cov,np.diag(var[held])+projection@projection.T,atol=1.e-11)
    assert np.linalg.eigvalsh(cov-within).min()>-1.e-10
    with pytest.raises(ValueError,match='rank-deficient'):
        arc_block.predict(args[0],sparse.csr_matrix(j[:,[1,1]]),*args[2:])


def test_active_coordinates_keep_only_free_lens_columns():
    from types import SimpleNamespace
    from scripts.s3_arc_partner_bound import active
    model = SimpleNamespace(lo=-np.ones(14),hi=np.ones(14))
    x = np.zeros(14)
    x[0],x[11],x[12] = -1.+1.e-10,1.,-1.
    free,names = active(model,x)
    assert names==['source_x-','slope+']
    assert free.shape==(12,) and free[1:11].all() and free.sum()==10
