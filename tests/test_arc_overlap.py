import numpy as np
from scipy import sparse
import pytest
from lenser import arc_overlap as O, arc_lens_update as U


@pytest.mark.parametrize('partner', [True,False])
@pytest.mark.parametrize('injected', [True,False])
def test_products_against_full_update(partner,injected):
    rng = np.random.default_rng(320)
    idx = np.arange(31)
    e,a,d = idx<18,(idx>=18)&(idx<26),(idx>=26)&partner
    src = sparse.csr_matrix(rng.normal(size=(31,5)))
    j = sparse.csr_matrix(rng.normal(size=(31,2)))
    prior = sparse.diags(np.arange(5.))
    extra = rng.normal(size=31)
    data = rng.normal(size=(31,6))
    data[:,2] *= injected
    data[:,0] = data[:,1:4].sum(1)
    var = np.exp(rng.normal(size=31))
    args = src,j,prior,extra,(e,a,d),data,var
    z = O.products(*args)
    ref = U.account(*args)
    ext, target = [np.array(z[k]) for k in ('exterior','target')]
    s = 1/(1+ext[-1,-1])
    _,after,ld = O.transform(ext,target,s)
    O.verify(z,ref,[(target[0,0]+z['logdet'])/(2*a.sum()),(after[0,0]+z['logdet']+ld)/(2*a.sum())])
    np.testing.assert_allclose(O.transform(ext,target,0.)[1],target[:-1,:-1])
    if not injected:
        assert O.cosine(target,2,-1) is None
    with pytest.raises(ValueError):
        O.transform(ext,target,-1.)


def test_lens_update_against_whitened_direct_system():
    rng = np.random.default_rng(32)
    x = rng.normal(size=(20,7))
    z = rng.normal(size=(8,7))
    ext = x.T@x
    s = 1/(1+ext[-1,-1])
    before,after,ld = O.transform(ext,z.T@z,s)
    y = z[:,:-1]-s*np.outer(z[:,-1],ext[-1,:-1])
    v = np.eye(len(y))+s*np.outer(z[:,-1],z[:,-1])
    np.testing.assert_allclose(before,y.T@y)
    np.testing.assert_allclose(after,y.T@np.linalg.solve(v,y))
    assert ld == pytest.approx(np.linalg.slogdet(v)[1])
