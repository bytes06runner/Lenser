from types import SimpleNamespace
import numpy as np
import pytest
from lenser.arc_tail import coverage, decompose, lattice, peak_direction, selection


def test_separate_alarm_and_boundary_membership():
    def row(i, a, b):
        return dict(galaxy=i, fits=[dict(original=[a], expanded=[b])])
    rows = [row(1, 4., 3.), row(2, 3., 0.), row(3, 2., 1.)]
    assert selection(rows, dict(original=3., expanded=2.)) == {
        1: dict(original='alarm', expanded='alarm'), 2: dict(original='boundary')}
    with pytest.raises(ValueError):
        selection([dict(galaxy=1, fits=[{}, {}])], {})


def test_extent_resolution_and_partial_edge():
    m = SimpleNamespace(n=5, step=.5, cfg={})
    uv = np.array([0., 1.25, 1.75]), np.zeros(3)
    w = np.array([1., 2., 1.])
    np.testing.assert_allclose([coverage(uv, lattice(m, k), w) for k in ('base','wide','fine')],
                               [.5, 0., .75])
    with pytest.raises(ValueError):
        coverage(uv, m, -w)


def test_projection_replays_and_rejects_change_off_winner():
    r = np.array([2., 7., -3.])
    g = np.eye(3)[:, 1:2]
    q = np.array([[1.,0.], [5.,2.], [0.,1.]])
    j, h = peak_direction(r, q, g, [1.5, -3.5])
    assert j == 0
    np.testing.assert_allclose(h, [1., 0., 0.])
    with pytest.raises(AssertionError):
        peak_direction(r, q, g, [1.5, -2.])


def test_signed_split_and_closure():
    truth, obs, w, h = np.array([[2., 0.], [3., 1.], [1., 2.], [2., -1.]])
    means = np.array([[1., 1.], [2., 1.], [2., 3.], [1., 3.]])
    t = decompose(truth, obs, w, h, means)
    assert t == dict(noise=0., light=4., family=-2., mapping=4., refit=2., cost=-2.5)
    r = w*(obs-means[-1])
    np.testing.assert_allclose(sum(t.values()), .5*(r@r - (r-h)@(r-h)))


def test_method_specific_ties_and_winners():
    data = [dict(galaxy=i, fits=[dict(original=[a], expanded=[b])])
            for i, (a, b) in enumerate([(0., 2.), (4., 2.), (2., 3.)])]
    assert selection(data, dict(original=3., expanded=2.)) == {
        0: dict(expanded='boundary'), 1: dict(original='alarm', expanded='boundary'),
        2: dict(expanded='alarm')}
    r = np.array([3., 2., 7.])
    q = np.eye(3)[:, :2]
    g = np.eye(3)[:, [2, 0]]
    assert peak_direction(r, q, g[:, :1], [2.5, 1.5])[0] == 0
    assert peak_direction(r, q, g, [0., 1.5])[0] == 1


def test_loss_ranks_keep_ties_and_exclude_only_strict_alarms():
    from scripts.s3_arc_tail_loss import ranks
    z = ranks([3., 3., 1., 2.], [4., 5., 1., 2.], 4.)
    np.testing.assert_array_equal(z['rank'], [1, 1, 4, 3])
    np.testing.assert_array_equal(z['alarms'], [False, True, False, False])
    assert z['others'] == pytest.approx(1.)
    assert ranks([1., 1.], [3., 5.], 3.)['full'] is None
    with pytest.raises(ValueError):
        ranks([1., np.nan], [3., 5.], 3.)
