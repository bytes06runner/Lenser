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


def test_strict_screen():
    from scripts.s3_arc_sector_error_report import transfer
    x = np.ones((6,3,3))
    x[:,2,:2] -= .01
    assert transfer(x).all()
    x[0,2,1] = 1.
    assert transfer(x).tolist() == [True,False]
    x[2,2,0] = np.nan
    with pytest.raises(ValueError):
        transfer(x)


def test_pipeline_does_not_read_target_before_prediction(monkeypatch):
    from test_s3_positive import fixture
    rng,model,x = fixture()
    x[12] = 0.
    ix = np.arange(model.f.n**2)
    sectors = [(ix>=i)&(ix<i+8) for i in range(0,32,8)]
    keep = ix>=40
    image = rng.uniform(1,20,keep.shape)
    held = np.any(sectors,axis=0)
    def mock_fit(m,arr,k,normalize_mask):
        assert np.array_equal(k.ravel(),keep) and not arr[~k].any()
        return x,10.,dict(failed=False)
    monkeypatch.setattr(S.C.patch_prediction,'fit',mock_fit)
    def predict(y):
        _,pred,cov,op,h = S.fit(model,y.reshape((16,16)),keep,sectors)
        residual = y[held]-pred
        valid = sectors[0][held]
        correction,gain,_ = S.learn(h,cov,residual,valid)
        return correction,gain,op,residual[valid]-correction
    p,g,op,r = predict(image)
    changed = image.copy()
    changed[sectors[0]] = np.nan
    np.testing.assert_array_equal(p,predict(changed)[0])
    delta = rng.normal(size=image.shape)
    raw = delta[held]-op@delta[keep]
    np.testing.assert_allclose(predict(image+delta)[-1]-r,raw[:8]-g@raw[8:],atol=1.e-8)


def test_restoring_unused_sectors_does_not_expose_validation_or_donor():
    from scripts.s3_arc_sector_pairs import pair_layout,subset
    f = AngularFit(.08,.151,32.,28,30)
    m = SimpleNamespace(f=f,blur=optics(f),cfg=dict(annulus_arcsec=[.65,1.55]))
    args = m,np.array([1.,0.]),2,4
    keep,regions,_ = S.layout(*args)
    e,_,_ = S.P.aperture(*args)
    for i in (0,1):
        more = pair_layout(m,e,regions[i::2])
        assert not (more&~e).any() and not (keep&~more).any() and more.sum()>keep.sum()
        assert more[regions[1-i]].all() and more[regions[3-i]].all()
        assert not (more & (regions[i]|regions[i+2])).any()
    j = np.array([True,False,True,False])
    x = np.arange(4.)
    _,y,c,u,h = subset(({},x,np.eye(4),x[:,None],x[:,None]),j)
    np.testing.assert_array_equal(y,[0.,2.])
    np.testing.assert_array_equal(c,np.eye(2))
