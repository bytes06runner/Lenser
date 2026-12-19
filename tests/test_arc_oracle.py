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
