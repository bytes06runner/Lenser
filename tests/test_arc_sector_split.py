import numpy as np
import pytest
from scripts import s3_arc_sector_split as S


def test_signed_increments_and_closure():
    c = dict(held=[1,3],residual=[[0,2,4],[1,2,3]])
    i = dict(held=[1,3],residual=[[2,3,3],[4,7,8]],direct=[2,-1])
    np.testing.assert_array_equal(S.split(c,i),[5,1,-4,-4,-7])
    assert S.ratio(np.zeros(5)) is None
    with pytest.raises(ValueError):
        S.split(c,dict(i,held=[3,1]))


def test_release_freezes_physical_coordinates_and_weights():
    from test_s3_positive import fixture
    from scripts import s3_arc_sector_release as R
    rng,m,x = fixture()
    x[12] = 0.
    y = rng.uniform(10,20,(m.f.n,m.f.n))
    keep = y>12
    w = R.weights(y,keep,20.,m.f.sky)
    np.testing.assert_array_equal(w,R.weights(np.where(keep,y,np.nan),keep,20.,m.f.sky))
    assert not w[~keep.ravel()].any()
    lo,hi = m.lo.copy(),m.hi.copy()
    for mode,fixed in [('lens',slice(13,None)),('light',slice(0,12))]:
        z,info = R.release(m,x,y.ravel()/20.,w,mode)
        np.testing.assert_allclose(z[fixed],x[fixed])
        assert z[12]==0 and not info['status']
    np.testing.assert_array_equal(lo,m.lo)
    np.testing.assert_array_equal(hi,m.hi)


def test_model_weight_direct_density_and_hidden_invariance():
    from scripts import s3_arc_sector_mix as M
    from scipy.stats import multivariate_normal
    h = np.array([3.,1.])
    r = np.array([2.,-1.])
    c = np.array([[1.,.5],[.5,2.]])
    hl = np.linalg.solve(np.linalg.cholesky(c),h)
    rl = np.linalg.solve(np.linalg.cholesky(c),r)
    a,p = hl@rl/len(h),hl@hl/len(h)
    ref = multivariate_normal.pdf(r,h,c)
    w = M.weight(len(h),a,p)
    assert w==pytest.approx(ref/(ref+multivariate_normal.pdf(r,np.zeros_like(h),c)))
    f = dict(count=2,held=[0,2],residual=np.column_stack([r,r-h]),
             stats=dict(none=dict(mse=[rl@rl/2]),self=dict(power=p,alignment=[a])))
    u,err = M.adjusted(f,w)
    np.testing.assert_allclose(u,r-w*h)
    assert err[0]==pytest.approx(u@np.linalg.solve(c,u)/2)
    folds = [dict(f,held=[j,j+4]) for j in range(4)]
    folds[0] = dict(folds[0],stats=dict(self=dict(power=0.,alignment=[0.])))
    assert M.rotate(folds)==pytest.approx([w,w,.5,w])
    with pytest.raises(ValueError):
        M.rotate([f,f])


def test_conditional_release_interaction_and_closure():
    from scripts.s3_arc_sector_release_report import contrast
    z = {k:np.array([v]) for k,v in dict(mean=2,shot=4,lens_fixed=1,light_fixed=5,
                                         joint_fixed=7,joint=9,independent=8).items()}
    np.testing.assert_array_equal(contrast(z).ravel(),[2,2,-3,1,5,2,-1,8])


def test_strict_interval_and_oracle():
    from scripts.s3_arc_sector_limit import bounds
    assert bounds([1.],[.25],[1.])==pytest.approx((0.,.5,1.,.9375))
    assert bounds([1.],[.75],[1.])==pytest.approx((.5,1.,.5,.4375))
    assert bounds([1.],[0.],[0.])==(0.,0.,1.,1.)
    assert bounds([0.,1.],[0.,1.],[1.,1.])==pytest.approx((0.,1.,.5,0.))
    with pytest.raises(ValueError):
        bounds([1.],[1.],[0.])


def test_guidance_matches_enumerating_every_assignment():
    from itertools import permutations
    from scripts.s3_arc_sector_guidance import amplitude,guided
    a = np.ones((3,2))
    b = np.array([[1.,-.2],[.3,.2],[-.1,.4]])
    c = np.array([1.,.5,.8])
    w = np.array([amplitude(2,v,p) for v,p in zip(b[:,0],c)])
    np.testing.assert_allclose(w,[1.,.6,0.])
    assert amplitude(2,0.,0.)==0.
    def loss(x):
        return np.mean(a-2*b*x[:,None]+c[:,None]*x[:,None]**2,axis=0)
    actual,shuffled,best = guided(a,b,c,w)
    np.testing.assert_allclose(actual,loss(w))
    np.testing.assert_allclose(shuffled,np.mean([loss(np.array(q)) for q in permutations(w)],axis=0))
    assert np.all(best<=loss(np.zeros_like(w))) and np.all(best<=loss(np.ones_like(w)))


def test_joint_rays_require_shared_coordinates_and_opposite_orientation():
    from scripts.s3_arc_sector_rays import overlap
    a = [[.6,0.],[0.,.2]]
    assert overlap(a,a)['reverse']==0.
    assert overlap(a,a)['same']==pytest.approx(.8)
    b = [[0.,.4],[.3,0.]]
    assert overlap(a,b)['reverse']==pytest.approx(.5)
    assert overlap(a,b)['same']==0.
    assert overlap(a,b)['any_parity']==pytest.approx(.5)
    assert overlap([[1.,0.],[0.,0.]],[[0.,0.],[0.,1.]])['reverse']==0.
    with pytest.raises(ValueError):
        overlap(a,[[1.,1.],[0.,0.]])
