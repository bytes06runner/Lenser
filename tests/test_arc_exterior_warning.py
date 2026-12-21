import numpy as np
import pytest
from scripts import s3_arc_exterior_warning as E


def test_only_exterior_crosses_boundary():
    image = np.arange(9.).reshape(3,3)
    e = np.arange(9)%2==0
    x = E.visible(image,e)
    image.ravel()[~e] = np.nan
    np.testing.assert_array_equal(E.visible(image,e),x)
    image.ravel()[e] = np.nan
    with pytest.raises(ValueError):
        E.visible(image,e)
    with pytest.raises(ValueError):
        E.reconstruct(None,x,e,e,None)


def test_signed_projection_and_order_invariant_normalization():
    t = np.array([[2.,1.],[1.,-1.]])
    q,d = E.project(t,np.diag([2.,1.]),np.array([-1.,2.]))
    np.testing.assert_allclose(q,[1.,-2.5])
    np.testing.assert_allclose(d,[3.,1.5])
    a,b = np.stack([q,q*3]),np.stack([d,d*7])
    np.testing.assert_allclose(E.standardize(a,b),q/np.sqrt(d))
    np.testing.assert_array_equal(E.standardize(a,b),E.standardize(a[::-1],b[::-1]))
    with pytest.raises(ValueError):
        E.standardize(a,b*0)
