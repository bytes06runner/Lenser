import numpy as np
import pytest
from lenser.arc_factor import compare


def test_reselection_interaction_even_for_additive_maps():
    grid = np.array([[0,0],[2,0],[3,0]])
    terms = dict(signal=[2.,0,0,0,0,0],cost=np.zeros(6),
                 noise=[0.,3,0,0,0,0],baseline=[0.,0,4,0,0,0])
    r = compare(terms,grid,grid[0],.1,(0,2))
    assert r['interaction']['fixed']==0
    assert r['interaction']['margin']==3
    assert [a['index'] for a in r['arms'].values()]==[0,1,2,2]
    with pytest.raises(ValueError):
        compare(terms,grid,grid[0],.1,(1,0))


def test_padded_operator_checks_geometry_and_pixel_integral():
    from lenser.arc_isolate import fitted_rays,operator
    from lenser.source_grid import hats
    from test_s3_positive import fixture
    _,model,x = fixture()
    f = model.f
    uv = fitted_rays(f,x)
    np.testing.assert_allclose(uv,model.rays(x,np.zeros_like(model.fields[0]))[:2],atol=1.e-12)
    flux = hats(*uv,model.n,model.step)@x[13:]
    got = operator(f,f.n-4,model.n,model.step,*uv)@x[13:]
    np.testing.assert_allclose(got.reshape(f.n-4,f.n-4),f.project(flux).reshape(f.n,f.n)[2:-2,2:-2])


def test_isolation_same_reference_whitening_and_direct_prediction():
    from lenser.arc_isolate import residuals,summarize
    from scipy import sparse
    rng = np.random.default_rng(65)
    h = rng.random((15,5))
    cols = rng.normal(size=(15,5))
    var = rng.uniform(.5,2.,15)
    idx = np.arange(15)
    masks = (idx<7, (idx>=7)&(idx<11),idx>=11)
    a = list(residuals(sparse.csr_matrix(h),sparse.eye(5),var,masks,cols))
    for (r,c),target in zip(a,masks[1:],strict=True):
        gram = h@h.T+np.diag(var)
        pred = gram[target][:,~target]@np.linalg.solve(gram[~target][:,~target],cols[~target])
        np.testing.assert_allclose(r,cols[target]-pred)
        d = summarize((r,c),c,np.zeros(len(r)))
        assert d['energy']==pytest.approx(r[:,1]@np.linalg.solve(c,r[:,1]))


def test_restricted_solve_keeps_original_bounds_and_excludes_held_pixels():
    from lenser import arc_slope as s
    from test_s3_positive import fixture
    _,m,_ = fixture()
    alt=s.restricted(m)
    assert alt.lo[11]==alt.hi[11]==0 and m.lo[11]<0<m.hi[11]
    outside=next(s.C.folds(m,[.24,.56]))[0]
    mask=outside.reshape(m.f.n,m.f.n)
    y=10+1000*np.exp(-((m.f.radius-.55)/.2)**2)
    x,peak,_=s.C.patch_prediction.fit(m,y,mask,normalize_mask=True)
    before=s.refit(m,y,outside,x,peak)
    y[~mask]=1.e6
    after=s.refit(m,y,outside,x,peak)
    assert before[0][0][11]==0.
    for (a,r),(b,t) in zip(before,after,strict=True):
        np.testing.assert_array_equal(a,b)
        assert r==t


def test_adaptive_source_limits_and_constant_mode():
    from lenser.arc_adapt import adaptive_precision,C
    n=5
    base=C.precision(n,.08).toarray()
    hi=adaptive_precision(n,.08,np.ones(n*n),2).toarray()
    lo=adaptive_precision(n,.08,np.zeros(n*n),2).toarray()
    np.testing.assert_allclose(lo,base)
    np.testing.assert_allclose(hi,base/4)
    q=adaptive_precision(n,.08,np.arange(n*n),2).toarray()
    for a in (q-hi,lo-q):
        np.testing.assert_allclose(a.sum(1),0.,atol=1.e-10)
        assert np.linalg.eigvalsh(a).min()>=-1.e-10


@pytest.mark.parametrize('width,relax',[(np.nan,2.),(.08,np.inf)])
def test_bad_adaptive_hyperparameters(width,relax):
    from lenser.arc_adapt import adaptive_precision
    with pytest.raises(ValueError):
        adaptive_precision(3,width,np.ones(9),relax)
