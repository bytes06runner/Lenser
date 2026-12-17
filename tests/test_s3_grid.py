import numpy as np
import pytest

pytest.importorskip('scipy')
from scipy import sparse
from lenser.source_grid import hats,optics,profile


def test_bilinear_nodes_and_edges():
    x = np.array([0.,.25,-.5,4.])
    y = np.array([0.,-.5,.8,0.])
    a = hats(x,y,3,1.)
    np.testing.assert_allclose(a@np.ones(9),[1.,1.,1.,0.])
    np.testing.assert_allclose(a@np.tile([-1.,0.,1.],3),[0.,.25,-.5,0.])
    np.testing.assert_allclose(a@np.repeat([-1.,0.,1.],3),[0.,-.5,.8,0.])
    with pytest.raises(ValueError):
        hats(x,y,2,1.)


def test_schur_matches_explicit_augmented_fit():
    rng = np.random.default_rng(954)
    n,m,k = 60,13,4
    jac = rng.normal(size=(n,k))
    t = rng.normal(size=(n,7))
    a = rng.normal(size=(n,m))
    y = rng.normal(size=n)
    z,rms,frac = profile(y,t,jac,sparse.csr_matrix(a))
    big = np.block([[jac,a],[np.zeros((m,k)),np.eye(m)]])
    target = np.r_[y,np.zeros(m)]
    r = target-big@np.linalg.lstsq(big,target,rcond=None)[0]
    direct = np.vstack([t,np.zeros((m,t.shape[1]))])
    v = direct-big@np.linalg.lstsq(big,direct,rcond=None)[0]
    np.testing.assert_allclose(rms,np.sqrt(np.mean(r[:n]**2)))
    np.testing.assert_allclose(z,(v.T@r)/np.linalg.norm(v,axis=0)/max(1.,rms),atol=1.e-11)
    np.testing.assert_allclose(frac,np.linalg.norm(v,axis=0)/np.linalg.norm(
        t-jac@np.linalg.lstsq(jac,t,rcond=None)[0],axis=0))
    assert np.all(frac<=1.0000001)


def test_optical_operator_matches_fit():
    pytest.importorskip('lenstronomy')
    pytest.importorskip('sklearn')
    from lenser.inference_gate import AngularFit
    f = AngularFit(.08,.151,32.,8,30)
    x = np.random.default_rng(72).normal(size=(len(f.x),3))
    np.testing.assert_allclose(optics(f)@x,f.project(x),atol=1.e-12)


def test_knot_gradient_sign_and_padding():
    from lenser.source_grid import negative_gradient
    rng = np.random.default_rng(120)
    c = rng.normal(size=25)
    x,y = rng.uniform(-.3,.3,(2,500))
    u,v = rng.normal(size=(2,len(x)))
    a,b = negative_gradient(x,y,5,.065,c)
    def shifted(t):
        return hats(x-t*u,y-t*v,5,.065)@c
    eps = 1.e-8
    np.testing.assert_allclose(a*u+b*v,(shifted(eps)-shifted(-eps))/(2*eps),atol=1.e-6)


def test_grid_replay():
    from scripts import s3_grid_report as report
    assert report.report()==(report.ROOT/'docs/generated/P6_grid.md').read_text()


def test_grid_update_replay():
    from scripts import s3_grid_report as report
    assert report.report(True)==(report.ROOT/'docs/generated/P6_grid_update.md').read_text()
