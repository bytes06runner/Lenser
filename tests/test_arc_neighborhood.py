import numpy as np
import pytest
from scipy import sparse
from lenser import arc_neighborhood as N


def test_bank_and_log_mean():
    grid = np.array([[-.1,.3],[.2,.3],[.2,1.]])
    np.testing.assert_array_equal(N.centers(grid,1,.3),[1,0])
    with pytest.raises(ValueError):
        N.centers(grid,0,-.1)
    z = np.array([[1.,-1.],[2.,3.],[4.,-2.]])
    np.testing.assert_allclose(N.combine(z+1000),1000+np.log(np.exp(z).mean(axis=0)))


@pytest.mark.parametrize('partner',[False,True])
def test_joint_singletons_and_permutation(partner):
    rng = np.random.default_rng(322)
    i = np.arange(29)
    e,a,d = i<17,(i>=17)&(i<23),(i>=23)&partner
    src,j = [sparse.csr_matrix(rng.normal(size=(29,k))) for k in (4,2)]
    u,y = rng.normal(size=(2,29))
    args = src,j,sparse.eye(4),u,(e,a,d),y,np.exp(rng.normal(size=29))
    patterns = rng.normal(size=(29,6))
    full = N.evaluate(*args,patterns)
    rev = N.evaluate(*args,patterns[:,[4,5,2,3,0,1]])
    for name,v in full['scores'].items():
        np.testing.assert_allclose(v,rev['scores'][name])
    for k in range(3):
        single = N.evaluate(*args,patterns[:,2*k:2*k+2])
        for name,v in full['per_center'].items():
            np.testing.assert_allclose(v[k],single['scores'][name])
