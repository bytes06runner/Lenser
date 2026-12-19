from types import SimpleNamespace
import numpy as np
import pytest
from lenser.arc_starts import choose, earlier


def test_no_candidate_or_truth_in_choice():
    def entry(loss):
        valid = dict(status=0, strength=0.)
        return dict(initial=valid, continued=valid, padded=dict(loss=loss))
    assert choose(dict(original=entry(1.), alternative=entry(1.))) == 'original'
    assert choose(dict(original=entry(1.), alternative=entry(.9))) == 'alternative'
    for invalid in (float('nan'), -1.):
        with pytest.raises(ValueError):
            choose(dict(original=entry(2.), alternative=entry(invalid)))
    bad = entry(1.)
    bad['continued']['status'] = 1
    with pytest.raises(ValueError):
        choose(dict(original=entry(0.), alternative=bad))


def test_starts_reset_slope_and_use_light_weighted_radius():
    image = np.array([[0., 2.],[3., 4.]])
    def fit(n):
        return SimpleNamespace(status=1, x=np.arange(n))
    f = SimpleNamespace(sky=.5, radius=np.array([[.2,.5],[.8,1.1]]),
                        solve_image=lambda i: (fit(11), fit(15), i, np.ones(4)))
    p = earlier(f, image)
    assert all(v.shape == (16,) and v[-1] == 0. for v in p.values())
    assert p['circular'][6] == pytest.approx(1.)
    np.testing.assert_array_equal(p['rigid'][11:], 0.)
    np.testing.assert_array_equal(p['flexible'][:15], np.arange(15))


def test_companion_difference_at_same_index_and_strict_grid_validation():
    from scripts.s3_arc_starts_pairs import location
    out = location([1., 8., 10.], [3., 2., 5.], [.3, .1, .4], .3)
    np.testing.assert_allclose(out, [10., 5., .4, -2., 2.])
    with pytest.raises(ValueError):
        location([1., 2.], [3., 4.], [.4, .5], .3)


def test_fixed_comparison_preserves_mass_index_and_order():
    from scripts.s3_arc_starts_gap import pick
    mask = np.array([False, True, False, True])
    assert pick([-1., -2., 0., 3.], mask) == [3, 2]
    assert pick([1., 1., 1., 1.], mask) == [1, 0]
    with pytest.raises(ValueError):
        pick([1., np.inf, 0., 0.], mask)


def test_swapped_repeats_at_same_site_across_mass_blocks():
    from scripts.s3_arc_starts_swap import compare
    i, j, v = compare([1., 0., 0., 0.], [0., 2., 3., 1.],
                      [[0., 0.], [1., 0.]], np.array([1., 0.]), .3)
    assert i == j == 0
    np.testing.assert_allclose(v[:4], [1., 3., 1., -1.])
