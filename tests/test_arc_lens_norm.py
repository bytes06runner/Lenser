import numpy as np
import pytest

from scripts import s3_arc_lens_norm as N


def test_known_metric_and_bad_overlap():
    cov = np.array([[2.,1.],[1.,2.]])
    h = np.array([1.,-1.])
    bank = np.array([[1.,1.,-1.],[-1.,1.,1.]])
    cell = dict(q=[None,None,[2.,0.,-2.]],energy=[2.,2/3,2.])
    assert N.power(cov,h,{'I':bank},{'I':cell})==pytest.approx(2.)
    cell['q'][2][0] = 3.
    with pytest.raises(ValueError):
        N.power(cov,h,{'I':bank},{'I':cell})
    with pytest.raises(ValueError):
        N.power(cov,h*0,{'I':bank},{'I':cell})


def test_stacked_cosine_and_component_identities():
    from scripts import s3_arc_lens_norm_report as M

    def example(h,t):
        e = np.sum(t*t,axis=1)
        q = (h[:,:,None]*t).sum(axis=1)
        power = np.sum(h*h,axis=1)
        pair = (np.stack([q,0*q],axis=1),e)
        g = M.geometry(pair,power)
        v = t.reshape(-1,t.shape[-1])
        expected = h.ravel() @ v / (np.linalg.norm(h)*np.linalg.norm(v,axis=0))
        np.testing.assert_allclose(g[1][1],expected)
        with pytest.raises(ValueError):
            M.geometry(pair,power*0.)
        with pytest.raises(ValueError):
            M.geometry(pair,power*.001)
        return g,pair

    h = np.array([[2.,0.],[1.,1.]])
    t = np.array([[[1.,0.],[0.,-1.]],[[3.,0.],[1.,-2.]]])
    metric = np.array([[.2,2.],[1.,3.]])
    a,base = example(h,t)
    b,dest = example(h*metric,t*metric[:,:,None])
    z,r,individual,w = M.components(a,b)
    reference = M.E.split(base,dest)[0,:,0]
    np.testing.assert_allclose(r[0].sum(axis=0),reference[0])
    np.testing.assert_allclose(w,reference[1])
    rev = M.components(b,a)
    for f,g in zip((z,r,individual),rev[:3],strict=True):
        np.testing.assert_allclose(f,-g[[0,2,1]])
    np.testing.assert_allclose(rev[3],-w)


def test_opposing_effects_and_zero_rival():
    from scripts import s3_arc_lens_norm_report as M

    np.testing.assert_allclose(M.split((2.,.8),(3.,.4)),[[.6,-1.],[.8,-1.2],[.4,-.8]])
    margin,ids = M.gap((2.,np.array([-.5,-.2])),1)
    assert margin==pytest.approx(-.2) and ids.tolist()==[2]
    margin,ids = M.gap((1.,np.array([.7,.6,.7])),1)
    assert margin==pytest.approx(-.1) and ids.tolist()==[0,2]
