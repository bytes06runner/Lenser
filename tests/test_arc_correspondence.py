from types import SimpleNamespace
import numpy as np
import pytest
from scipy import sparse

from lenser import arc_correspondence as C

CFG = dict(change_tolerance=1.e-7,overlap_minimum=.1)


def test_grid_padding_conserves_flux_and_does_not_change_pitch():
    op = sparse.eye(4,format='csr')
    model = SimpleNamespace(blur=op,n=3,step=1.,f=SimpleNamespace(n=2,sampling=1))
    u,v = np.array([1.5,0.,1.5,0.]), np.zeros(4)
    maps = C.maps(model,np.arange(4),2,(u,v),(u[[1,0,2,3]],v),np.diag([.5,1.]))
    np.testing.assert_allclose(maps['Fit'][1],[.5,0.,.5,0.])
    np.testing.assert_allclose(maps['Extended'][0],np.eye(2))
    for rev in (0,1):
        r = C.match(maps,rev,np.arange(4),2,2,CFG)
        assert r['both']==2 and r['same']==0 and r['distance_sum']==2


def test_ignore_ties_and_unsupported_assignments():
    h = np.array([[.5,.5],[.1,0.],[0.,.09],[.4,.4+1.e-9]])
    a,b = C.partners(h,CFG)
    np.testing.assert_array_equal(a,[True,True,False,True])
    np.testing.assert_array_equal(b,[-1,0,-1,-1])


def test_opposite_jacobians_mixed_and_deposited():
    y,x = np.mgrid[-1.:2.,-1.:2.]
    op = sparse.csr_matrix(np.eye(x.size)[[0,2]]*.5+np.eye(x.size)[[2,2]]*.5)
    h,mixed = C.footprint(op,(x.ravel()**2,y.ravel()),3,5,1.)
    np.testing.assert_allclose(h.sum(axis=1),1.)
    np.testing.assert_array_equal(mixed,[True,False])


def test_score_split_and_validation_invariance():
    k = np.array([[4.,2.],[2.,3.]])
    r = np.array([4.,5.])
    ref = [9.,.5*(4.5+np.log(4*np.pi))]
    z = C.check_score(k,r,1,np.array([1.]),ref)
    np.testing.assert_allclose(z['Q_parts'],[2.,.5,2.])
    np.testing.assert_allclose(z['mse_parts'],[4.,1.,4.])
    r[1] = np.nan
    assert C.prediction(k,r,1)[0][0]==pytest.approx(2.)
    with pytest.raises(ValueError):
        C.density(-k,r)
