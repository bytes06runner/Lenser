import numpy as np
from scipy import sparse
from lenser import arc_prediction as A
from lenser.positive_refit import smoothness


def test_grid_penalty_and_constant():
    x = np.random.default_rng(10).normal(size=25)
    h = A.precision(5, .04)
    cost, grad = smoothness(x, 5, .04)
    np.testing.assert_allclose(h@x, grad)
    np.testing.assert_allclose(x@h@x, 2*cost)
    np.testing.assert_allclose(h@np.ones(25), 0., atol=1.e-10)


def test_exterior_matches_independent_augmented_fit_and_conditional_gain():
    rng = np.random.default_rng(62)
    e,p,a = (rng.normal(size=(n,6)) for n in (11,4,8))
    a[:,-1] = 0.  # unpenalised lens coordinate
    change, inside = rng.normal(size=11), rng.normal(size=4)
    cov, absorbed = A.conditional(sparse.csr_matrix(e), sparse.csr_matrix(p),
                                sparse.csr_matrix(a.T@a), change)
    x = np.vstack([e,a])
    pinv = np.linalg.pinv(x)
    np.testing.assert_allclose(cov, (p@pinv)@(p@pinv).T)
    np.testing.assert_allclose(absorbed, p@pinv@np.r_[change, np.zeros(len(a))])
    r = rng.normal(size=4)
    def minimized(design, values):
        beta = np.linalg.lstsq(design, values, rcond=None)[0]
        return np.sum((values-design@beta)**2)/2
    def increment(scale):
        y = np.r_[-scale*change, np.zeros(len(a))]
        return minimized(np.vstack([x,p]), np.r_[y,r-scale*inside])-minimized(x,y)
    out = A.stats(r, inside-absorbed, np.eye(len(r))+cov)
    np.testing.assert_allclose(out['score'], increment(0.)-increment(1.))


def test_two_views_share_information_only_if_they_see_the_same_source():
    # A second image with the same brightness change must not create a new anomaly.
    e = sparse.csr_matrix([[1., 0.]])
    p = sparse.csr_matrix([[1., 0.]])
    cov, leakage = A.conditional(e,p,sparse.eye(2),np.array([2.]))
    other, zero = A.conditional(e,p[:,::-1],sparse.eye(2),np.array([2.]))
    assert cov.item() < other.item() and leakage.item()==1. and zero.item()==0.
    plus = sparse.csr_matrix([[1.,0.],[0.,0.]])
    minus = sparse.csr_matrix([[0.,0.],[1.,0.]])
    assert A.coverage(plus,minus,[0],[1]) == 1.
    assert A.coverage(plus,minus[:,::-1],[0],[1]) == 0.


def test_orientation_on_fold():
    t = np.arange(-2,3)
    x,y = np.meshgrid(t,t)
    orientation = A.parity(x.ravel(),(y*y).ravel(),len(t)).reshape(y.shape)
    np.testing.assert_array_equal(orientation, y>=0)


def test_fold_sharing_before_blur_and_lens_derivatives():
    from test_s3_positive import fixture
    rng, model, x = fixture()
    x[12] = 0.
    peak = 37.
    plus, minus, lens = A.operators(model, x, peak)
    zero = np.zeros_like(model.fields[0])
    def prediction(par):
        u,v,_,_ = model.rays(par,zero)
        unit = A.hats(u,v,model.n,model.step)@par[13:]
        return peak*model.f.project(unit).ravel()
    np.testing.assert_allclose((plus+minus)@x[13:], prediction(x), atol=1.e-10)
    for k in range(12):
        h = np.zeros_like(x)
        h[k] = 1.e-8
        numerical = (prediction(x+h)-prediction(x-h))/(2*h[k])
        np.testing.assert_allclose(lens[:,k].toarray().ravel(),numerical,rtol=1.e-5,atol=3.e-6)


def test_diagonal_covariance_and_likelihood():
    y = np.array([3.,2.,-4.])
    d = np.array([2.,-1.,1.])
    var = np.array([4.,1.,2.])
    stats = A.stats(y,d,np.diag(var))
    np.testing.assert_allclose(stats['loss'],.5*np.mean(y*y/var+np.log(var)))
    np.testing.assert_allclose(stats['score'],.5*np.sum((y*y-(y-d)**2)/var))
