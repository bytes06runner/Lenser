from types import SimpleNamespace
import numpy as np
import pytest
from lenser import arc_sector_error as S
from lenser.inference_gate import AngularFit
from lenser.source_grid import optics


def test_optical_guards_and_distinct_masks():
    f = AngularFit(.08,.151,32.,28,30)
    m = SimpleNamespace(f=f,blur=optics(f),cfg=dict(annulus_arcsec=[.65,1.55]))
    for angle in np.linspace(0,2*np.pi,9):
        pos = np.array([np.cos(angle),np.sin(angle)])
        keep,sectors,n = S.layout(m,pos,2,4)
        e,a,b = S.P.aperture(m,pos,2,4)
        assert n==e.sum() and not (keep&~e).any()
        for region in sectors:
            assert not (region&~e).any()
        regions = [keep,a,b,*sectors]
        footprints = [set(m.blur[w].indices) for w in regions]
        for k,v in enumerate(footprints):
            assert v and not v.intersection(set().union(*footprints[:k]))


def test_transfer_and_no_validation_peek():
    rng = np.random.default_rng(327)
    h = rng.normal(size=(24,2))
    v = np.arange(24)%4==0
    u = rng.normal(size=(24,7))
    cov = np.eye(24)+u@u.T
    residual = rng.normal(size=24)
    p,g,b = S.learn(h,cov,residual,v)
    L = np.linalg.cholesky(cov[np.ix_(~v,~v)])
    x = np.vstack([np.linalg.solve(L,h[~v]),np.eye(2)])
    y = np.r_[np.linalg.solve(L,residual[~v]),np.ones(2)]
    np.testing.assert_allclose(b,np.linalg.lstsq(x,y,rcond=None)[0])
    np.testing.assert_allclose(p,h[v]@b)
    residual[v] = np.nan
    np.testing.assert_array_equal(p,S.learn(h,cov,residual,v)[0])
    t = rng.normal(size=24)
    pp = S.learn(h,cov,residual+t,v)[0]
    np.testing.assert_allclose(pp-p,g@t[~v])
    with pytest.raises(ValueError):
        S.learn(h,cov,residual,~v)


def test_identical_features_revert_to_self_without_training_signal():
    h = np.ones((8,2))
    v = np.arange(8)<3
    np.testing.assert_allclose(S.learn(h,np.eye(8),h.sum(1),v)[0],2.)
