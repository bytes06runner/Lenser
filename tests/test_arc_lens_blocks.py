import numpy as np
import pytest

from scripts import s3_arc_lens_blocks as M


def test_independent_block_and_template_owners():
    fits = {}
    for i,c in enumerate('CI'):
        m = np.diag([2.+i,1.+i])
        s = np.outer([1.,i],[1.,i])
        l = np.outer([1.+i,-1.],[1.+i,-1.])
        blocks,_ = M.A.split(m+s+l,m+s,m.diagonal())
        fits[c] = dict(mu=np.array([1.,2.+i]),cov=m+s+l,blocks=blocks,
                       template=np.array([[2.,i],[1.,-1.]]))
    cells,cond = M.project(fits,np.array([3.,4.]),np.array([1.,-3.]))
    assert set(cond)==set(M.CODES) and len(cells)==16
    for (t,a,b,c),x in cells.items():
        cov = fits[a]['blocks'][0]+fits[b]['blocks'][1]+fits[c]['blocks'][2]
        y = fits[t]['template']
        inv = np.linalg.inv(cov)
        np.testing.assert_allclose(x['energy'],np.diag(y.T@inv@y))
        parts = np.array([[2.,2.],[2.,1.],[1.,-3.]])
        np.testing.assert_allclose(x['q'],parts@inv@y,atol=1e-12)
        np.testing.assert_allclose(cond[a+b+c],np.linalg.cond(cov))


def test_no_repair_of_indefinite_source():
    with pytest.raises(ValueError):
        M.A.split(2*np.eye(2),np.eye(2),np.array([1.,1.1]))
    with pytest.raises(ValueError):
        M.path(-1)
