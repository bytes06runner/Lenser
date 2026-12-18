import numpy as np
from scipy import sparse
import pytest

from lenser.local_sensitivity import edge_location, filters
from scripts import s3_sensitivity as s


def test_filter_matches_independent_augmented_least_squares():
    rng = np.random.default_rng(55)
    t, j, b = (rng.normal(size=(37,k)) for k in (7,4,11))
    raw, clean, expected = filters(t, j, sparse.csr_matrix(b))
    for nuisance, direction in ((j,raw),(np.column_stack([j,b]),clean)):
        n = nuisance.shape[1]
        penalty = np.diag(np.arange(n)>=j.shape[1]).astype(float)
        coeff = np.linalg.lstsq(np.vstack([nuisance,penalty]),np.vstack([t,np.zeros((n,t.shape[1]))]),rcond=None)[0]
        target = t-nuisance@coeff
        np.testing.assert_allclose(direction,target/np.linalg.norm(target,axis=0),atol=1.e-12)
        np.testing.assert_allclose(j.T@direction,0,atol=1.e-12)
    np.testing.assert_allclose(expected,(clean*t).sum(0))
    assert np.all(expected>0)


def test_reject_degenerate_template():
    with pytest.raises(ValueError):
        filters(np.zeros((4,1)),np.ones((4,1)),sparse.eye(4))


def test_angular_control_preserves_distance_and_increases_contrast():
    light = np.zeros((41,41))
    light[27:,19:22] = 1
    xy,g = edge_location(light,[7.,0.],1.,80,1.)
    assert g[1]>g[0] and xy[1]>0
    assert np.linalg.norm(xy)==pytest.approx(7.)
    with pytest.raises(ValueError):
        edge_location(light,[70.,0.],1.,80,1.)


def test_noise_repeatable_and_disjoint():
    light = np.ones((9,9))
    seed = np.random.SeedSequence(77,spawn_key=(1,0,1))
    np.testing.assert_array_equal(s.observe(light,2.,seed,5),s.observe(light,2.,seed,5))
    assert not np.array_equal(s.observe(light,2.,seed,5),s.observe(light,2.,seed,6))


def test_lock_uses_negative_maxima_and_refuses_ties():
    rows = [dict(fits=[dict(maps={arm:[0,z] for arm in s.ARMS})]) for z in [1,2,3,4]]
    cfg = dict(cal_groups=4, calibration_flags=1)
    grid = np.array([[0,0],[1,1]])
    assert s.lock(rows,cfg,grid)==dict.fromkeys(s.ARMS,3.)
    with pytest.raises(ValueError):
        s.lock(rows[:-1]+[rows[-2]],cfg,grid)
    rows[0]['fits'] *= 2
    with pytest.raises(ValueError):
        s.lock(rows,cfg,grid)


def test_local_weights_respect_noise_floor_and_blur():
    from lenser.local_sensitivity import local_weights
    r = np.zeros((13,13))
    np.testing.assert_array_equal(local_weights(r,13,1.),np.ones(r.size))
    r[6,6] = 30.
    h = local_weights(r,13,1.).reshape(r.shape)
    assert 0 < h[6,6] < h[6,7] < h[0,0] == 1
    with pytest.raises(ValueError):
        local_weights(r,13,0.)


def test_distinct_split_and_preserved_baseline():
    base = s.plan()['config']
    new = s.plan(True)['config']
    assert new['seed'] != base['seed']
    assert s.methods(base)==s.ARMS
    assert s.methods(new)[:len(s.ARMS)]==s.ARMS
    last = s.read_results(s.PRIOR)['results']['rows']
    assert s.previous(new)[-1]==last


def test_exact_pairs_include_ties_and_refuse_unpaired_inputs():
    from scripts.s3_position_repeat import matched
    a,b = np.array([True,True,True]),np.array([False,True,False])
    assert matched(a,b)==dict(injected=3,control=1,gain=2,loss=0,p=.5)
    assert matched(b,b)['p']==1.
    with pytest.raises(ValueError):
        matched(a,b[:-1])


def test_repeat_uses_original_filters_and_excludes_both_cohorts():
    cfg = s.plan(repeat=True)['config']
    assert s.methods(cfg)==s.ARMS
    assert s.previous(cfg)[-2]==s.read_results(s.SECOND)['results']['rows']
    with pytest.raises(ValueError):
        s.plan(local=True,repeat=True)


def test_repeat_decisions_use_different_evidence():
    from scripts import s3_position_repeat as p
    cfg, run, grid = p.R.replay(p.PATH)
    d = p.R.outcomes(cfg,run,grid)
    table,_,_ = p.analysis(cfg,run,grid)
    arm = cfg['position_repeat']['arm']
    for j,site in enumerate(s.CASES[1:]):
        result = table[site]
        assert result['injected']==d['arms'][arm]['near'][:,j].sum()
        assert result['gain']-result['loss']==result['injected']-result['control']
    for cutoff in run['cuts']:
        run['cuts'][cutoff] = np.inf
    assert p.analysis(cfg,run,grid)[0]==table
    assert not p.R.outcomes(cfg,run,grid)['arms'][arm]['hits'].any()
