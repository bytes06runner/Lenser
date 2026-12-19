import numpy as np
import pytest
from scipy import sparse
from lenser import arc_context as C
from test_s3_positive import fixture


def test_cut_retains_lens_variance_and_disallows_lens_feedback():
    rng = np.random.default_rng(31)
    q = rng.normal(size=(8,5))
    within = np.eye(8)+q@q.T
    a = np.arange(8)<3
    b = ~a
    mu, data, lens = rng.normal(size=8), rng.normal(size=5), rng.normal(size=(8,2))
    total = within+lens@lens.T
    pred, var, gain = C.condition(mu,total,a,b,data,within)
    # Symmetric cubature integrates all Gaussian first and second moments exactly.
    shifted = [C.condition(mu+lens@z,within,a,b,data)[:2]
               for z in np.sqrt(2)*np.vstack([np.eye(2),-np.eye(2)])]
    samples = np.stack([m for m,_ in shifted])
    np.testing.assert_allclose(pred, samples.mean(0))
    np.testing.assert_allclose(var, shifted[0][1]+np.cov(samples.T, bias=True))
    no_light = np.eye(8)
    joint = lens@lens.T+no_light
    cut = C.condition(mu,joint,a,b,data,no_light)
    np.testing.assert_allclose(cut[0],mu[a])
    np.testing.assert_allclose(cut[1],joint[:3,:3])
    assert not np.allclose(C.condition(mu,joint,a,b,data)[0],mu[a])


def test_predicts_held_change_like_direct_dense_refit():
    rng = np.random.default_rng(71)
    h = rng.normal(size=(16,6))
    p = np.diag([1.,2.,3.,1.,0.,0.])
    y = rng.normal(size=16)
    v = rng.uniform(.1,3.,16)
    ext = np.arange(16)<10
    a,b = np.arange(6)<2,np.arange(6)>=2
    y0 = y.copy()
    y0[~ext] = np.nan
    mu,cov,op = C.predict(sparse.csr_matrix(h),sparse.csc_matrix(p),ext,~ext,y0,v)
    for z in [y,rng.normal(size=16)]:
        pred,c,_ = C.condition(op@z[ext],cov,a,b,z[~ext][b])
        t = np.isin(np.arange(16), [10,11])
        w = h[~t].T/v[~t]
        k = np.linalg.inv(p+w@h[~t])
        np.testing.assert_allclose(pred,h[t]@k@w@z[~t])
        np.testing.assert_allclose(c,np.diag(v[t])+h[t]@k@h[t].T)
    with pytest.raises(ValueError):
        C.predict(sparse.csr_matrix(h),sparse.csc_matrix(p),ext,ext,y,v)


def test_masks_and_optical_gap():
    _,m,_ = fixture()
    for fold in C.folds(m,[.24,.56]):
        support = [set(m.blur[t].indices) for t in fold]
        assert all(support)
        assert sum(map(len,support)) == len(set.union(*support))


def test_permutation_preserves_brightness_bands():
    v = np.arange(144.)[::-1]
    p = C.disrupt(v)
    np.testing.assert_array_equal(sorted(p),np.arange(len(v)))
    assert np.all((v[p]//12==v//12)&(v[p]!=v))


def test_transfer_zero_field_identity_and_donor_exclusion(monkeypatch):
    rng = np.random.default_rng(57)
    h = sparse.csr_matrix(rng.normal(size=(24,4)))
    training = np.arange(24)<8
    a = (np.arange(24)>=8)&(np.arange(24)<16)
    b = np.arange(24)>=16
    y = rng.normal(size=24)
    post = C.predict(h,sparse.eye(4),training,a|b,y,np.ones(24))
    patterns = rng.normal(size=(24,3))
    patterns[:,0]=0.
    monkeypatch.setattr(C,'disrupt',lambda x: np.arange(len(x)))
    def calc(obs):
        return C.experiment(post,obs,(training,a,b),patterns,True)[0]
    before = calc(y)
    y[b] += 100
    after = calc(y)
    assert before['context']==after['context']
    assert before['matched']!=after['matched']
    np.testing.assert_allclose(before['matched']['scores'],before['scrambled']['scores'],atol=1.e-10)
    assert before['matched']['scores'][0]==0.


def test_score_trace_matches_log_density_change():
    from scripts import s3_arc_trace as T
    rng = np.random.default_rng(86)
    tmpl, z, q = (rng.normal(size=(17,n)) for n in [13,3,8])
    cov = np.eye(17)+q@q.T
    values = T.partition(tmpl,z,cov)
    for key,r in zip(['observed','signal_only','without_noise','without_baseline'],
                     [z.sum(1),z[:,0],z[:,0]+z[:,2],z[:,0]+z[:,1]],strict=True):
        def cost(a):
            return a@np.linalg.solve(cov,a)/2
        np.testing.assert_allclose(T.maps(values)[key],[cost(r)-cost(r-t) for t in tmpl.T],atol=1.e-10)


def test_failed_fit_preserves_fold(monkeypatch):
    from scripts import s3_arc_context as A
    def singular(*args):
        raise np.linalg.LinAlgError('singular')
    monkeypatch.setattr(C,'infer',singular)
    out = A.blind(None,None,[None,None],None)
    assert len(out)==2 and all(z['fit']['failed'] for z in out)


def test_sectors_and_multivariate_scale():
    from lenser import arc_ring as ring
    from scipy.stats import multivariate_t
    _,m,_ = fixture()
    windows = ring.sectors(m,[.32,.59],4)
    seen = np.zeros(m.f.n**2)
    for fold in windows:
        footprints = [set(m.blur[t].indices) for t in fold]
        assert sum(map(len,footprints))==len(set.union(*footprints))
        seen += fold[1]|fold[2]
    assert seen.max()==1
    rng = np.random.default_rng(70)
    r,t = rng.normal(size=8),rng.normal(size=(8,14))
    s = r@t-.5*(t*t).sum(0)
    expected = [multivariate_t.logpdf(r-a,shape=np.eye(len(r)),df=4)-multivariate_t.logpdf(r,shape=np.eye(len(r)),df=4) for a in t.T]
    np.testing.assert_allclose(ring.scale_score(s,np.mean(r*r),len(r),4),expected)


def test_margin_keeps_observed_winners_and_both_masses():
    from scripts.s3_arc_attribution import contrast
    grid = np.array([[1.,0.],[-1.,0.]])
    t = dict(signal=[0,0,2,0],cost=[1,1,1,1],baseline=[0,3,0,0],noise=[0,2,0,0],energy=1.)
    q = contrast([dict(matched=t,bound=False)],grid,grid[0],.3)
    assert (q['near'],q['far'])==(2,1)
    assert q['margin']==-3 and q['errors']['signal_only']==0
    assert q['errors']['observed']==2


def test_center_changes_linear_term_but_keeps_cost():
    from scripts.s3_arc_center import project
    rng = np.random.default_rng(25)
    h = rng.normal(size=(9,4))
    t = rng.normal(size=(9,8))
    v = h@h.T+np.eye(9)
    r,b = rng.normal(size=(2,9))
    result = project(r,b,t,v)
    inv = np.linalg.inv(v)
    expected = [(r-b-.5*z)@inv@z for z in t.T]
    np.testing.assert_allclose(result['adjusted'],expected)
    np.testing.assert_allclose(np.array(result['raw'])-result['predicted'],expected)


def test_asymmetric_prediction_retries_in_scaled_coordinates(monkeypatch):
    # Inject a tiny solve error that passes the relative residual check
    # but breaks symmetry in a nearly orthogonal pair of test pixels.
    real = C.splu
    calls = []
    class Perturbed:
        def solve(self, rhs):
            answer = self.base.solve(rhs)
            answer[0,1] += 1.e-6
            return answer
    def perturb_first(k, **kw):
        calls.append(k.diagonal())
        solver = real(k, **kw)
        if len(calls)>1:
            return solver
        bad = Perturbed()
        bad.base = solver
        return bad
    monkeypatch.setattr(C, 'splu', perturb_first)
    design = sparse.csr_matrix(np.diag([1.,2.]).tolist()+np.diag([100.,500.]).tolist())
    train = np.arange(4)<2
    mu,cov,op = C.predict(design, sparse.eye(2), train, ~train, np.ones(4), np.ones(4))
    np.testing.assert_allclose(calls, [[2.,5.],[1.,1.]])
    np.testing.assert_allclose(op, np.diag([50.,200.]))
    np.testing.assert_allclose(mu,[50.,200.])
    np.testing.assert_allclose(cov, np.diag([5001.,50001.]))
