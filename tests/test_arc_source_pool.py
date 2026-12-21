import numpy as np
import pytest
from scripts import s3_arc_source_pool as P


def test_equal_precision_score_and_exchange_symmetry():
    v = np.array([2.,3.])
    h = np.array([[2.,-1.],[0.,4.]])
    x = np.array([[2.,1.],[1.,1.]])
    y = np.diag([3.,1.])
    score = lambda q: np.array([t@q@(v-t/2) for t in h])
    a,b = score(np.linalg.inv(x)), score(np.linalg.inv(y))
    np.testing.assert_allclose(P.pool(a,b),score((np.linalg.inv(x)+np.linalg.inv(y))/2))
    np.testing.assert_array_equal(P.pool(a,b),P.pool(b,a))
    with pytest.raises(ValueError):
        P.pool(a,b[:1])


def test_best_margin_can_be_interior_even_when_both_endpoints_fail():
    best,shared = P.bound([[0.,1.,-3.],[0.,-3.,1.]],0)
    assert best==pytest.approx(1.) and not len(shared)
    for v in (-1.,0.):
        best,shared = P.bound([[v,0.,-3.],[v,0.,-2.]],0)
        assert best==pytest.approx(v) and len(shared)==int(v<0)


def test_signal_loss_or_distant_control_peak_vetoes_nearest_gain():
    base = dict(nearest=False,inside=True,direct=1.,paired=-1.,control=0.)
    row = dict(base=base,pool=dict(base,nearest=True),near=True)
    assert P.screen([row])[1]
    for key in ('paired','direct'):
        assert not P.screen([dict(row,pool=dict(row['pool'],**{key:-2.}))])[1]
    assert not P.screen([row,dict(row,near=False,pool=dict(base,control=1.))])[1]


def test_mixture_can_fail_without_shared_rival():
    from scripts import s3_arc_source_hull as H
    v = np.array([[0.,3.,-1.],[0.,-1.,3.]])
    r = H.bounds(v,0)
    assert r['possible']=='no' and len(r['shared'])==0
    assert r['upper']==1. and r['hi']==pytest.approx(-1.)
    assert H.bounds(-v,0)['possible']=='yes'
    assert H.bounds(v*0,0)['possible']=='uncertain'
    assert H.bounds(v+np.array([[12.],[-4.]]),0)['lo']==pytest.approx(-1.)


def test_simulation_replay_retains_signal_and_cost():
    from scripts import s3_arc_source_terms as T
    cell = dict(scores=[6.,-1.],terms=[[1.,2.],[3.,-1.],[4.,1.],[-2.,-3.]])
    np.testing.assert_array_equal(T.components(cell,True),[[6.,-1.],[5.,-3.],[2.,-2.],[1.,-4.]])
    with pytest.raises(ValueError):
        T.components(cell,False)
    with pytest.raises(AssertionError):
        T.components(dict(cell,scores=[0.,0.]),True)


def test_profile_is_scale_invariant_and_includes_null():
    from scripts.s3_arc_source_alignment import profile
    q,e = np.array([-3.,0.,4.,1.]), np.array([1.,0.,2.,4.])
    np.testing.assert_allclose(profile(q,e),[0.,0.,4.,.125])
    c = np.array([2.,3.,4.,.5])
    np.testing.assert_allclose(profile(c*q,c*c*e),profile(q,e))
    for a,b in ((1,0),(0,-1),(np.nan,2),(1,np.inf)):
        with pytest.raises(ValueError):
            profile([a],[b])


def test_rival_at_every_common_strength_requires_consistent_signs():
    from scripts.s3_arc_source_alignment import dominates
    np.testing.assert_array_equal(dominates(np.array([-1,0,-1,0,1,-1]),
                                            np.array([0,-1,-1,0,-1,1])),
                                  [True,True,True,False,False,False])


def test_exchanging_exposures_preserves_combined_profiles():
    from scripts.s3_arc_source_exchange import combine
    s,c = np.array([[1.,-3.],[-3.,1.]]), -np.ones((2,2))
    individual,symmetric = combine(s,c)
    np.testing.assert_allclose(individual,[[1.,0.],[0.,1.]])
    np.testing.assert_allclose(symmetric,[[-1.,-1.],[.5,.5],[0.,0.]])
    np.testing.assert_array_equal(symmetric,combine(s[::-1],c[::-1])[1])
    np.testing.assert_allclose(combine(3*(s-c)+9*c,9*c)[1][1:],symmetric[1:])
    with pytest.raises(ValueError):
        combine(s[:1],c)


def test_clear_win_needs_both_unique_location_and_strict_control_separation():
    from scripts.s3_arc_source_exchange import evaluate
    c = np.array([0.,2.])
    assert evaluate(np.array([3.,1.]),c,0)==(True,True,1.)
    for v in ([2.,1.],[3.,3.],[0.,-1.]):
        assert not evaluate(np.array(v),c,0)[1]


def test_direct_term_removal_precedes_profiling_and_changes_rival():
    from scripts.s3_arc_source_transfer import replay,outcome
    a = dict(scores=[3.,0.,1.],terms=[[-1.,2.,1.],[5.,-1.,1.],[0.,0.,0.],[-1.,-1.,-1.]])
    b = dict(scores=[3.,0.,1.],terms=[[-1.,2.,1.],[5.,-1.,1.],[0.,0.,0.],[-1.,-1.,-1.]])
    off,on = replay(a,b)
    np.testing.assert_allclose(off,[0.,1.,.25])
    np.testing.assert_allclose(on,[4.,.25,1.])
    c = np.array([0.,3.,0.])
    assert outcome(off,c,0)['rivals']==[1]
    assert outcome(on,c,0)['rivals']==[2]
    assert not outcome(off,c,0)['win'] and outcome(on,c,0)['clear']
    with pytest.raises(AssertionError):
        replay(a,dict(b,scores=[1.,1.,1.]))


def test_fixed_assignment_and_vetoes():
    from scripts.s3_arc_source_crossfit import ARMS,key_for,screen
    assert key_for(ARMS['Cross'])=='ABAAAAB'
    with pytest.raises(ValueError):
        key_for({'Z'})
    base = dict(clear=False,win=False,inside=True,control=1.,direct=-1.,paired=-1.)
    candidate = dict(base,clear=True,win=True)
    row = dict(near=True,Native=base,Cross=candidate)
    assert screen([row])[1]
    for k,v in [('clear',False),('paired',-2.),('direct',-2.),('inside',False)]:
        assert not screen([dict(row,Cross=dict(candidate,**{k:v}))])[1]
    assert not screen([row,dict(row,near=False,Cross=dict(candidate,control=2.))])[1]
