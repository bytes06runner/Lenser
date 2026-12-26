import numpy as np
import pytest

from scripts import s3_arc_lens_pairing_report as M


def pair():
    q = np.arange(12.).reshape(2,2,3)
    e = np.array([[4.,1.,9.],[9.,16.,4.]])
    return q,e


def test_weight_identity_and_invariance():
    q,e = a = pair()
    r,w = M.factors(a)
    np.testing.assert_allclose(w[:,0],[2/np.sqrt(26),3/np.sqrt(26)])
    np.testing.assert_allclose(M.dot(r,w),q.sum(0)/np.sqrt(2*e.sum(0)))
    u,v = M.factors((q*5,e*25))
    np.testing.assert_allclose(u,r)
    np.testing.assert_allclose(v,w)
    e[0,1] = -1
    with pytest.raises(ValueError):
        M.factors(a)


def test_exposure_specific_rescaling_only_changes_weight():
    q,e = a = pair()
    scale = np.array([2.,1.])[:,None]
    b = q*scale[:,None,:],e*scale**2
    x = M.paths(a,b)[1.]
    np.testing.assert_allclose(x[:,0],0.)
    assert np.max(abs(x[:,1]))>0
    np.testing.assert_allclose(M.equal(a)[0],M.equal(b)[0])


def test_equal_energies_remove_weight_term():
    q,e = pair()
    e = np.ones_like(e)
    a,b = (q,e),(q+1.,e)
    v = M.split(a,b)
    np.testing.assert_allclose(v[:,0],1.)
    np.testing.assert_allclose(v[:,1],0.)
    np.testing.assert_allclose(M.equal(a)[0],q.mean(axis=0))
