import numpy as np
import pytest
from scripts import s3_arc_oracle as O


def test_all_draws_and_expected_scores_match_direct():
    rng = np.random.default_rng(27)
    means = rng.normal(5.,4.,(11,20))
    images = rng.normal(5.,2.,(23,20))
    truth = np.stack([means[0],means[4]])
    actual,expected = O.likelihood(images,truth,means,1.5)
    np.testing.assert_allclose(actual,O.K.ratios(images,means,1.5))
    assert expected[1].argmax()==3 and expected[0].max()<0


def test_max_over_masses_is_before_distance_and_near_boundary():
    a = [[0.]*6,[0.,3.,1.,-2.,0.,4.]]
    arm = dict(expected=a,scores=a,repeats=[0,3,1,4,5,2])
    grid = np.array([[0.,0.],[.3,0.],[.4,0.]])
    e,o,n = O.summary(arm,grid,[0,0],.3)
    assert e==o==(.4,4.,-1.) and n==4
    arm['repeats']=[6]
    with pytest.raises(ValueError):
        O.summary(arm,grid,[0,0],.3)


def test_consensus_does_not_use_supplied_geometry_or_choose_individual_maxima():
    from scripts import s3_arc_restore as R
    r = {k:dict(scores=[0.,3.,0.]) for k in R.ARMS[1:]}
    r['given'] = dict(scores=[-100.,-100.,100.])
    r['full']['scores'][0] = 6.
    r['horizontal']['scores'][2] = 6.
    np.testing.assert_allclose(R.consensus(r),[2.,3.,2.])
    r['vertical']['scores'][2] = np.nan
    with pytest.raises(ValueError):
        R.consensus(r)


def test_response_decomposition_perpendicular_and_parallel():
    from scripts.s3_arc_absorb import compare
    signal = np.array([1.,2.])
    w = np.array([2.,1.])
    assert compare(signal,signal,w)==dict(aligned=1.,remaining=0.)
    assert compare(np.array([1.,-2.]),signal,w)==dict(aligned=0.,remaining=2.)
    with pytest.raises(ValueError):
        compare(signal,signal*0,w)


def test_repeat_and_observed_prefer_first_mass_on_exact_tie():
    a = [[0.]*4,[0.,2.,2.,0.]]
    arm = dict(expected=a,scores=a,repeats=[1])
    e,o,n = O.summary(arm,np.array([[0.,0.],[1.,0.]]),[0.,0.],.3)
    assert o==e==(1.,2.,0.) and n==0
