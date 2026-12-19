import numpy as np
import pytest

from scripts import s3_arc_background as A
from lenser import arc_background as B
from lenser.hashing import LeakageError


def test_tied_radius_excluded_and_no_local_response_leakage():
    grid = np.column_stack([np.arange(6)*.3,np.zeros(6)])
    weights = B.distant_weights(grid,.3)
    np.testing.assert_allclose(weights.sum(1),1)
    assert np.all(weights[np.abs(np.subtract.outer(np.arange(6),np.arange(6)))<=1]==0)
    rng = np.random.default_rng(52)
    terms = {k:rng.random(6)+1. for k in ('bias','energy','variance','center')}
    terms['robust']=terms['variance']*2
    row = dict(terms=terms,rms=1.)
    x,y = B.features(row,grid,weights)
    terms['center'][2:5]+=5
    changed,target = B.features(row,grid,weights)
    np.testing.assert_allclose(changed[3],x[3])
    assert target[3]!=y[3]
    perm = rng.permutation(len(grid))
    ordered = dict(terms={k:x[perm] for k,x in terms.items()},rms=1.)
    a,b = B.features(ordered,grid[perm],B.distant_weights(grid[perm],.3))
    np.testing.assert_allclose(a,changed[perm])
    np.testing.assert_array_equal(b,target[perm])


def test_group_cv_against_independent_pipeline():
    from sklearn.linear_model import Ridge
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler
    rng = np.random.default_rng(194)
    x = rng.normal(size=(8,7,4))
    x[:,:,1]=1.
    y = rng.normal(size=(8,7))
    penalties = [10.,.01]
    model,best,loss = B.train(x,y,penalties)
    for k,penalty in enumerate(penalties):
        error = []
        for i in range(len(x)):
            train = np.arange(len(x))!=i
            z = x[train].reshape(-1,x.shape[-1])
            ref = make_pipeline(StandardScaler(),Ridge(alpha=len(z)*penalty))
            ref.fit(z,y[train].ravel())
            error.append(np.mean((ref.predict(x[i])-y[i])**2))
        assert loss[k]==pytest.approx(np.mean(error))
    z = x.reshape(-1,x.shape[-1])
    ref = make_pipeline(StandardScaler(),Ridge(alpha=len(z)*penalties[best])).fit(z,y.ravel())
    np.testing.assert_allclose(ref.predict(z),model.predict(z),atol=1.e-11)


def test_no_galaxy_or_image_overlap():
    def make(i):
        return dict(galaxy=i,images=[str(i)],fits=[{}])
    cal = [make(i) for i in range(8)]
    train,cut = A.split(cal,[make(9)])
    assert train==cal[:4] and cut==cal[4:]
    for key in ('images','galaxy'):
        with pytest.raises(LeakageError):
            A.split(cal,[dict(make(9),**{key:cal[0][key]})])
    with pytest.raises(ValueError):
        A.split(cal+[dict(make(10),fits=[{},{}])],[make(9)])


def test_shared_noise_terms_and_resampling():
    s = A.D.S
    seed = np.random.SeedSequence(35,spawn_key=(7,1))
    sky = 1.2
    a,b = np.full((5,4),5.),np.full((5,4),2.)
    shot,background = np.random.default_rng(np.random.SeedSequence(35,spawn_key=(7,1,3))).normal(size=(2,5,4))
    for light in (a,b):
        np.testing.assert_allclose(s.observe(light,sky,seed,3),light+np.sqrt(light)*shot+sky*background)
    raw = np.array([[1.,0.],[2.,0.],[3.,0.]])
    cal = np.array([[1.,0.],[0.,2.],[0.,3.]])
    ev = np.stack([raw,raw[:,::-1],raw],axis=1)
    near = np.array([[False,True]]*3)
    draws = np.array([[0,1,2],[0,0,2]])
    cut,flags,stats = A.R.evaluate(cal,ev,near,1,draws,draws)
    assert cut==2 and flags==1
    np.testing.assert_array_equal(stats[0][1]['hits'],[[False,False,True],[False,False,True]])
    assert not stats[1][1]['hits'].any()
    assert stats[1][1]['wrong_repeat'].all()


def test_parent_mass_recomputes_radius_and_preserves_truncation():
    from scripts.s3_arc_mass import profile,halo
    from lenstronomy.Cosmo.lens_cosmo import LensCosmo
    from astropy.cosmology import Planck18
    cosmo = LensCosmo(z_lens=.3,z_source=1.,cosmo=Planck18)
    original = halo(cosmo,1.e9,13.,3.5)
    smaller = profile(cosmo,original,5.e8,13.)
    assert smaller['Rs']/original['Rs']==pytest.approx(.5**(1/3))
    assert smaller['r_trunc']/smaller['Rs']==pytest.approx(3.5)
    assert smaller['alpha_Rs']<original['alpha_Rs']
