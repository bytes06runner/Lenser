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


from scripts import s3_arc_lens_cross_report as R


@pytest.mark.parametrize('m,terms', [
    ([[1.,1.],[3.,3.]], [2.,0.,0.]),
    ([[1.,3.],[1.,3.]], [0.,2.,0.]),
    ([[1.,2.],[3.,8.]], [4.,3.,4.]),
    ([[1.,3.],[-1.,1.]], [-2.,2.,0.]),
    ([[5.,5.],[5.,5.]], [0.,0.,0.]),
])
def test_both_orders_and_symmetry(m, terms):
    m = np.asarray(m)
    p, f, h, p0, f1, f0, p1 = R.split(m)
    np.testing.assert_allclose([p,f,h],terms)
    np.testing.assert_allclose(R.split(m.T)[:3],[f,p,h])
    np.testing.assert_allclose(R.split(m[::-1,::-1])[:3],[-p,-f,h])
    np.testing.assert_allclose([p0+f1, f0+p1], m[1,1]-m[0,0])


def test_filter_specific_energy_and_two_predictions():
    def obs(x,scale):
        return dict(filters=[{method:dict(q=(x*np.arange(1,7).reshape(3,2)),
                                            energy=np.array([scale,scale])*(k+1)**2*(i+1)**2)
                               for k,method in enumerate(C.METHODS)} for i in range(2)])
    a,b = obs(2,1),obs(6,7)
    v = R.average([a,b])
    np.testing.assert_allclose(v[0,:,0], 2*np.arange(1,7).reshape(3,2))
    np.testing.assert_allclose(v[0,:,1],v[0,:,0]/2)
    np.testing.assert_allclose(v[1],v[0]/2)
    np.testing.assert_allclose(v[2],-v[1])
    with pytest.raises(ValueError):
        R.average([a,obs(1,0)])


def test_equal_galaxy_and_close_calls():
    assert R.pooled([('a',[1,3]),('a',[4,6]),('b',[10,10])]) == 6.75
    assert R.larger(1.,1.+1e-9)=='unresolved'
    assert R.larger(1.,2.)=='filter'
    with pytest.raises(ValueError):
        R.split(np.array([[1,np.nan],[2,3]]))
