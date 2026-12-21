import numpy as np
import pytest
from scipy.special import ndtr

from scripts import s3_arc_joint_risk as J


def test_correlated_pair_and_paired_change():
    v = np.array([[1., .5], [.5, 1.]])
    a = np.array([1., 0.])
    r = J.simulate((a, -a), v, np.arange(2), .5, 0, 88)
    assert r['with']['rank'] == pytest.approx(1+ndtr(-1.))
    assert r['with']['nearest'][0] == pytest.approx(ndtr(1.), abs=.015)
    assert r['change']['nearest'][0] == pytest.approx(1-2*ndtr(1.), abs=.015)
    assert r['change']['radius'] == r['change']['nearest']


def test_degenerate_permanent_ties_and_distinct_deterministic_winner():
    v = np.ones((2,2))
    r = J.simulate((np.ones(2), np.arange(2)), v, np.arange(2), 2., 0, 4, 1024)
    assert r['with']['rank'] == 1 and r['without']['rank'] == 2
    assert r['with']['radius'] == r['with']['nearest'] == [0., 0.]
    assert r['change']['radius'] == [1., 0.]


def test_joint_reranking_and_no_signal_control():
    v = np.eye(3)
    means = (np.zeros(3),)*2
    r = J.simulate(means, v, np.arange(3), 1., 0, 68)
    assert r['with']['nearest'][0] == pytest.approx(1/3, abs=.015)
    assert r['with']['radius'][0] == pytest.approx(2/3, abs=.015)
    assert r['change']['radius'] == [0., 0.]
    c = J.simulate(means, v, np.arange(3), 1., None, 68, 1024)
    assert c['change'] == {'peak':[0., 0.]}


def test_exclude_center_and_reject_bad_covariance():
    m = dict(energy=[2.,2.,400.], terms=[[0.]*3, [2.,0.,400.], [0.]*3],
             scores=[1.,-1.,200.], noise=[0.]*6)
    r = J.analyze(([2,3,1,1,0], m, np.arange(2), 0, True), 180, .5)
    assert r['observed']['both']['winners'] == [0]
    assert r['mc']['with']['nearest'] == [1.,0.]
    for v in [[[1.,2.],[2.,1.]], [[1.,1.],[0.,1.]]]:
        with pytest.raises(ValueError):
            J.factor(np.array(v))


def test_duplicate_columns_among_correlated_rivals_and_small_nonzero_contrast():
    u = np.array([[1., .3], [1., .3], [-.3, 1.1]])
    v = u@u.T
    a = J.factor(v)
    np.testing.assert_array_equal(a[0], a[1])
    r = J.simulate((np.zeros(3),)*2, v, np.arange(3), .5, 0, 75, 2048)
    assert r['with']['nearest'] == [0., 0.]
    v = np.array([[1., 1.-1e-9], [1.-1e-9, 1.]])
    r = J.simulate((np.zeros(2),)*2, v, np.arange(2), .5, 0, 75, 8192)
    assert r['with']['nearest'][0] == pytest.approx(.5, abs=.025)
