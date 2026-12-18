import numpy as np
from scripts import s3_arc_partial as D


def test_calibration_is_independent_by_mode():
    rows = [dict(fits=[dict(estimated=dict(scores=[a,-1]),given=dict(scores=[5*a,0]))])
            for a in range(5)]
    cfg = dict(cal_groups=5, calibration_flags=1)
    assert D.cuts(rows,cfg)==dict(estimated=3.,given=15.)


def test_interleaved_groups_exclude_every_calibration_group():
    rows = list(range(17))
    cfg = dict(cal_groups=4)
    assert D.subset(rows,cfg,0)==rows[:4]
    assert sorted(i for p in range(1,D.PARTS+1) for i in D.subset(rows,cfg,p))==rows[4:]


def test_fixed_light_matches_sparse_reference(monkeypatch):
    from scipy.sparse import eye
    from types import SimpleNamespace
    from lenser.source_grid import hats
    rng = np.random.default_rng(35)
    n = 5
    model = SimpleNamespace(n=n,step=.2,cfg=dict(smooth_width=.1,initial_steps=500))
    u,v = rng.uniform(-.4,.4,(2,45))
    flux = rng.uniform(.1,.8,45)
    w = np.ones_like(flux)*12
    a,b = rng.uniform(-.03,.03,(2,45))
    monkeypatch.setattr(D.S,'model',model,raising=False)
    for mod in (D.K,D.L):
        monkeypatch.setattr(mod,'blur',eye(45),raising=False)
    monkeypatch.setattr(D.K,'fields',[(a,b)],raising=False)
    f,info,z = D.L.refit(model,(u,v),w,flux,return_light=True)
    result = D.scan(u,v,flux,w,10.,2.)
    target = hats(u-a,v-b,n,.2)@z
    ratio = D.K.ratios(10*flux[None,:],np.stack([f,target])*10,2.)
    np.testing.assert_allclose(result['scores'],ratio[0])


def test_recentered_light_solves_original_problem_at_active_boundary():
    from scipy.sparse import csr_matrix
    from scipy.optimize import nnls
    rng = np.random.default_rng(73)
    a = rng.normal(size=(51,12))
    y = a@rng.normal(size=12)
    expected,_ = nnls(a,y)
    x,cost,gap,_ = D.L.refine_light(csr_matrix(a),y,np.ones((12,1)),500)
    assert np.all(x>=0) and np.any(x==0.)
    np.testing.assert_allclose(x[:,0],expected,atol=1.e-5)
    np.testing.assert_allclose(cost[0],np.linalg.norm(a@x[:,0]-y)**2/2)
    assert gap[0]<1.e-7*cost[0]
