import numpy as np
import pytest

from scripts import s3_arc_lens_cross as C


def test_crossed_residuals_and_own_diagonal():
    b, halo = np.array([9.,5.]), np.array([2.,1.])
    mu = np.array([[5.,6.],[4.,2.]])
    m = np.array([[1.,1.],[1.,-1.]])
    filters = [(v,np.diag([1+i,2+i]),[m,m[:,::-1]]) for i,v in enumerate(mu)]
    cells = C.project(filters,b,halo)
    for i, row in enumerate(cells):
        w = m/np.array([1+i,2+i])[:,None]
        q = np.vstack([b-mu,halo])@w
        for k, name in enumerate(C.METHODS):
            v = row[name]
            np.testing.assert_allclose(v['q'],q[:,::1-2*k])
            np.testing.assert_allclose(v['observed'],(q[i]+i*q[2])[::1-2*k])
            np.testing.assert_allclose(v['energy'],(w*m).sum(axis=0)[::1-2*k])
        old = {name:dict(z,q=[z['q'][i],(i*np.array(z['q'][2])).tolist(),[0.,0.]])
               for name,z in row.items()}
        C.validate(row,i,dict(terms=old))
        with pytest.raises(AssertionError):
            C.validate(row,1-i,dict(terms=old))


def test_reject_invalid_covariance_or_batch():
    bad = (np.ones(2),np.diag([1.,-1.]),[np.eye(2)]*2)
    with pytest.raises(np.linalg.LinAlgError):
        C.project([bad,bad],np.zeros(2),np.ones(2))
    with pytest.raises(ValueError):
        C.additions(-1)
