from types import SimpleNamespace
import numpy as np
import pytest
from scipy import sparse
from lenser import arc_detail as A


def test_prediction_independent_of_validation_and_shared_motion():
    k = np.eye(4)
    b = np.vstack([np.eye(2),np.eye(2)])
    r = np.array([1.,-1.,.5,-.5])
    q,d = A.compare(k,b,2,r)
    assert q['Shared'][0]==pytest.approx(0.)
    assert q['Native'][0]==q['Unshared'][0]>.0
    assert d['Unshared']>d['Shared']>d['Native']
    swapped,_ = A.compare(k,b[[0,1,3,2]],2,r)
    assert swapped['Shared'][0]>q['Native'][0]
    assert swapped['Unshared']==q['Unshared']


def test_joint_cross_term_and_zero_recovery():
    rng = np.random.default_rng(4)
    x = rng.normal(size=(10,6))
    k = np.eye(len(x))+x@x.T
    r = x[:,0]
    A.compare(k,x[:,2:],6,r)
    scores,df = A.compare(k,np.zeros_like(x),6,r)
    for s in scores.values():
        np.testing.assert_allclose(s,scores['Native'])
    assert not any(df.values())
    mu,cov = A.conditional(k,r[:6])
    prec = np.linalg.inv(k)
    np.testing.assert_allclose(cov,np.linalg.inv(prec[6:,6:]))
    np.testing.assert_allclose(mu,-cov@prec[6:,:6]@r[:6])
    for shared in (True,False):
        a,v = A.update(k,0*x,r[:6],shared)
        np.testing.assert_allclose(a,mu)
        np.testing.assert_allclose(v,cov)


def test_kernel_matches_integrated_dense_reference():
    uv = np.array([[0.,0.],[0.,0.],[1.,0.],[1.,0.]])
    o = sparse.csr_matrix([[.5,.5,0.,0.],[0.,0.,.5,.5]])
    b = A.kernel_factor(uv,o,1.,2.,.5,1e-10)
    k = 4*np.exp(-.5*(uv[:,0,None]-uv[None,:,0])**2)
    np.testing.assert_allclose(b@b.T,o@k@o.T)


def test_log_density_and_invalid_support():
    x = np.array([0.,2.])
    assert A.metrics(x,np.diag([1.,4.]))==pytest.approx([2.,.5*np.log(2*np.pi)+.25*(1+np.log(4))])
    with pytest.raises(ValueError):
        A.compare(np.eye(2),np.ones((2,1)),0,x)


def test_fold_optics_and_hidden_mask():
    y,x = np.mgrid[-4:5,-4:5]
    f = SimpleNamespace(n=9,sampling=1,x=x.ravel(),y=y.ravel())
    model = SimpleNamespace(f=f,blur=sparse.eye(x.size,format='csr'),
                             cfg={'annulus_arcsec':[2.,3.],'detector_step_arcsec':1.,'angle_samples':4})
    cfg = {'strip_half_width_detector_steps':1}
    e = (x.ravel()!=0)
    a,b,c,i = A.layout(model,e,~e,cfg)
    assert all(v.any() for v in (a,b,c)) and not (a&b|b&c|a&c).any()
    with pytest.raises(ValueError):
        A.layout(model,e,e,cfg)


def test_partial_support_reciprocity_and_ties():
    m = SimpleNamespace(blur=sparse.eye(4,format='csr'),step=1.,n=3,
                        f=SimpleNamespace(sky=1.))
    u = np.array([0.,1.,1.5,3.])
    v = np.zeros_like(u)
    spec = dict(length_source_steps=1.,detail_rms_sky_units=1.,
                inducing_radius_lengths=.5,kernel_relative_cut=1.e-10)
    a,hits = A.features(m,u,v,np.arange(4),2,spec)
    perm = np.array([2,3,0,1])
    b,rev = A.features(m,u,v,perm,2,spec)
    np.testing.assert_allclose(a[perm],b)
    np.testing.assert_allclose(hits,[[0.,0.],[.5,0.]])
    np.testing.assert_allclose(hits,rev.T)


def test_block_optics_guard():
    from lenser.source_grid import optics
    y,x = np.mgrid[-12:13,-12:13]
    f = SimpleNamespace(n=25,sampling=1,x=x.ravel(),y=y.ravel(),sigma=.6)
    model = SimpleNamespace(f=f,blur=optics(f),
        cfg={'annulus_arcsec':[6.,9.],'detector_step_arcsec':1.,'angle_samples':8})
    e = abs(x.ravel())>4
    keep,a,b,_ = A.layout(model,e,x.ravel()==0,{'strip_half_width_detector_steps':1})
    assert keep.sum() < e.sum()-a.sum()-b.sum()
    A.arc_partner.validate_masks(model.blur,keep,a,b)


def test_fit_boundary_and_validation_invariance(monkeypatch):
    from scripts import s3_arc_detail as J
    f,a,b = np.eye(3,dtype=bool)
    seen = []
    def fake_fit(model,counts,mask,ids,split,cfg):
        seen.append(counts.copy())
        return np.zeros(2),np.eye(2),np.ones((2,1)),np.array([[.1]]),{}
    monkeypatch.setattr(J,'fit',fake_fit)
    def run(x):
        return J.assess(None,np.array([7.,2.,x]),f,a,b,dict(overlap_minimum=.1))
    original,changed = run(3.),run(-1.)
    np.testing.assert_array_equal(seen,[[7.],[7.]])
    assert original['folds'][0]['covered']==1
    # Forward prediction must stay at one when only the validation value changes.
    assert original['folds'][0]['risk']['Shared'][0]==pytest.approx(4.)
    assert changed['folds'][0]['risk']['Shared'][0]==pytest.approx(4.)
