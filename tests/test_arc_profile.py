import numpy as np
import pytest
from scipy import sparse
from scipy.optimize import nnls

from lenser.arc_profile import compare_light


def test_symmetric_light_matches_independent_dense_nonnegative_fits():
    rng = np.random.default_rng(145)
    n = 7
    # Repeated rows represent shared light in multiple images.
    base = np.vstack([np.eye(n),np.eye(n)[::-1]])
    alt = np.vstack([np.eye(n),np.roll(np.eye(n)[::-1],1,axis=0)])
    y = alt@np.arange(n)+rng.normal(size=len(alt))
    w = np.linspace(.8,2,len(y))
    d = np.diff(np.eye(n),axis=0)
    out = compare_light(y,w,sparse.csr_matrix(d),sparse.csr_matrix(base),
                        map(sparse.csr_matrix,[base,alt]),limit=500,tolerance=1.e-7)
    target = np.r_[y*w,np.zeros(n-1)]
    a,b = [np.vstack([w[:,None]*m,d]) for m in (base,alt)]
    x,cost = nnls(a,target)
    _,other = nnls(b,target)
    unchanged,changed = out['candidates']
    np.testing.assert_allclose(unchanged['profiled'],0.,atol=1.e-7)
    np.testing.assert_allclose(unchanged['frozen'],0.,atol=1.e-9)
    np.testing.assert_allclose(changed['profiled'],(cost**2-other**2)/2,atol=1.e-7)
    np.testing.assert_allclose(changed['frozen'],(cost**2-np.linalg.norm(b@x-target)**2)/2,
                               atol=1.e-5)
    assert changed['profiled'] >= changed['frozen']


def test_profile_rejects_changed_support_and_bad_weights():
    a = sparse.eye(4)
    for w,b in [(np.zeros(4),a),(np.ones(4),sparse.eye(5)),(np.ones(4),sparse.eye(4,5))]:
        with pytest.raises(ValueError):
            compare_light(np.ones(4),w,a,a,[b],limit=100,tolerance=1.e-7)


def test_active_set_changes_and_order_does_not_matter():
    d = sparse.eye(3)*.1
    a = sparse.eye(3,format='csr')
    b = a[[1,0,2]]
    c = a[[0,2,1]]
    def run(bank):
        return compare_light(np.array([-2.,3.,1.]),np.ones(3),d,a,bank,
                             limit=500,tolerance=1.e-7)['candidates']
    results = run([b,c,b])
    assert results[0]==results[2]
    assert results[:2]==run([c,b])[::-1]
    assert results[0]['frozen']<0
    np.testing.assert_allclose(results[0]['profiled'],0.,atol=1.e-8)


def test_failed_precision_is_refined_without_relaxing_tolerance(monkeypatch):
    from lenser import arc_profile as ap
    # Simulate early termination at the origin. The independent correction
    # must still solve the original constrained problem.
    def stopped(a,rhs,lo,hi,limit):
        return np.zeros((a.shape[1],1)),np.array([np.sum(rhs**2)/2]),np.ones(1),[1]
    monkeypatch.setattr(ap,'solve',stopped)
    a = sparse.eye(3)
    fitted = ap.compare_light(np.array([1.,-1.,2.]),np.ones(3),a,a,[a],
                              limit=500,tolerance=1.e-7)
    assert fitted['null']['retries']==1
    np.testing.assert_allclose(fitted['null']['loss'],1.75)
    assert fitted['candidates'][0]['retries']==1
    np.testing.assert_allclose(fitted['candidates'][0]['profiled'],0.,atol=1.e-9)
