import numpy as np
import pytest
from scipy import sparse
from scipy.optimize import nnls

from lenser.arc_transfer import remaining,compare


def test_response_matches_explicit_constrained_refits():
    rng = np.random.default_rng(33)
    a = rng.uniform(size=(30,6))
    penalty = np.diff(np.eye(6),axis=0)
    y = a@np.array([3.,4.,-4.,3.,-5.,2.])
    t = rng.normal(size=(30,7))
    def fit(data):
        return nnls(np.vstack([a,penalty]),np.r_[data,np.zeros(len(penalty))])[0]
    z = fit(y)
    assert 0<(z==0).sum()<len(z)
    q = remaining(sparse.csr_matrix(a),sparse.csc_matrix(penalty.T@penalty),z,t,batch=2)
    for delta,approx in zip(t.T,q.T,strict=True):
        updated = fit(y+1.e-4*delta)
        np.testing.assert_array_equal(updated>0,z>0)
        np.testing.assert_allclose(approx,delta-a@(updated-z)/1.e-4,atol=1.e-8)
    r = y-a@z
    for label,v in [('raw',t),('transferred',q)]:
        np.testing.assert_allclose(compare(r,t,q)[label],.5*(r@r-np.sum((r[:,None]-v)**2,axis=0)))


def test_reject_empty_support():
    with pytest.raises(ValueError):
        remaining(sparse.eye(2),sparse.eye(2),np.zeros(2),np.ones((2,3)))


def test_lens_columns_against_padded_ray_finite_differences():
    from lenser.arc_isolate import fitted_rays
    from lenser.arc_transfer import lens_columns
    from lenser.source_grid import hats
    from test_s3_positive import fixture
    rng,m,x = fixture()
    w = rng.uniform(.1,1.,m.f.n**2)
    z = x[13:]
    def render(p):
        uv = fitted_rays(m.f,p)
        return w*(m.blur@hats(*uv,m.n,m.step)@z)
    j = lens_columns(m.f,m.blur,x,z,m.n,m.step,w)
    for i in range(j.shape[1]):
        step = np.zeros_like(x)
        step[i] = 1.e-7
        np.testing.assert_allclose((render(x+step)-render(x-step))/2.e-7,j[:,i],atol=2.e-8)


def test_suppression_is_direct_nuisance_refit_for_rank_deficient_design():
    from lenser.arc_transfer import suppress
    rng = np.random.default_rng(115)
    j = rng.normal(size=(24,6))
    j[:,5] = j[:,0]+j[:,2]
    t = rng.normal(size=(24,7))
    r = rng.normal(size=24)
    def cost(v):
        e = v-j@np.linalg.lstsq(j,v,rcond=None)[0]
        return .5*e@e
    scores,rank = suppress(r,t,j)
    assert rank==5
    np.testing.assert_allclose(scores,[cost(r)-cost(r-d) for d in t.T])


def test_swapped_terms_close_on_arbitrary_fixed_projection():
    from scripts.s3_arc_swap import split
    rng = np.random.default_rng(21)
    h = rng.normal(size=(19,12))
    w = rng.uniform(.3,1.,19)
    b,m,y,p = rng.normal(size=(4,19))
    expected = (w*(y-p))@h-.5*(h*h).sum(0)
    np.testing.assert_allclose(split(h,w,b,m,y,p).sum(0),expected)
    np.testing.assert_array_equal(split(h,w,b,b,y,p)[1],0.)


def test_two_views_rank_the_same_mass_and_location():
    from scripts.s3_arc_agreement import pooled
    values = np.array([[6.,0.,4.],[0.,7.,4.]])
    for name,scores in pooled(values).items():
        assert scores.argmax()==2
        np.testing.assert_array_equal(scores,pooled(values[::-1])[name])
    with pytest.raises(ValueError):
        pooled(values[:1])


def test_physical_rays_unchanged_except_for_grid_offset():
    from scripts.s3_arc_origin_shift import shift,OFFSETS
    from lenser.arc_isolate import fitted_rays
    from test_s3_positive import fixture
    _,m,x = fixture()
    ref = x.copy()
    rays = fitted_rays(m.f,x)
    for offset in OFFSETS:
        p = shift(x,offset,m.step)
        np.testing.assert_array_equal(p[2:],ref[2:])
        for before,after,d in zip(rays,fitted_rays(m.f,p),offset,strict=True):
            np.testing.assert_allclose(before-after,d*m.step,atol=1.e-14)
    np.testing.assert_array_equal(x,ref)


def test_bounded_projection_respects_box_and_recovers_interior():
    from scripts.s3_arc_geometry import bounded
    from test_s3_positive import fixture
    _,m,_ = fixture()
    m.cfg = dict(m.cfg,annulus_arcsec=[.2,.6])
    x = .5*(m.lo[2:11]+m.hi[2:11])
    for bad in (False,True):
        if bad:
            x[1] = m.hi[3]+.1
        coef,outside = bounded(m.f,m,m.f.dx[:,2:]@x,m.f.dy[:,2:]@x)
        assert outside==bad
        assert np.all((coef>=m.lo[2:11])&(coef<=m.hi[2:11]))
        if not bad:
            np.testing.assert_allclose(coef,x,atol=1.e-10)
