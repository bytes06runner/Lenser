import numpy as np
import pytest

from scripts import s3_arc_noise_paths as N


@pytest.mark.parametrize('joint',[0.,2.,-1.])
def test_cross_terms_and_fixed_response(joint):
    e = np.array([True,False])
    u = np.array([[1.,2.,3.],[3.,5.,8.]])
    op = np.array([[joint]])
    packed = N.cross(np.ones((1,1)),u,np.array([2.,1.]),e,~e,op)
    for k,a in zip(N.ARMS,(0.,1.,joint-1.,joint),strict=True):
        x = np.array([3.-joint,5.-2*joint,8.-3*a])
        mat = N.H.M.R.unpack(packed[k],3)
        np.testing.assert_allclose(mat,np.outer(x,x)/(1.+2*a*a))
    independent = N.H.M.R.unpack(packed['independent'],2)
    np.testing.assert_allclose(independent,np.outer(x[:-1],x[:-1])/(3.+2*(joint-1.)**2))
