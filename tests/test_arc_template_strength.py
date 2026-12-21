from fractions import Fraction as Q

import numpy as np
import pytest

from scripts import s3_arc_template_strength as T


@pytest.mark.parametrize('q, e, expected', [(6, 4, (Q(3, 2), Q(9, 2))), (-4, 4, (0, 0)),
                                            (0, 0, (None, 0)), (0, 4, (0, 0))])
def test_profile(q, e, expected):
    assert T.profile(Q(q), Q(e)) == expected


def test_weak_template_invariance():
    a, p = T.profile(Q(1), Q(2))
    z = Q(1, 10**20)
    assert T.profile(z, 2*z*z) == (a/z, p)
    assert T.alignment(Q(0), Q(0), 1.) == (None, None, None)
    assert T.alignment(Q(0), Q(2), 0.) == (None, None, 0.)


def test_invalid_zero_and_geometry():
    for q, e in [(1, 0), (1, -1)]:
        with pytest.raises(ValueError):
            T.profile(Q(q), Q(e))
    for q, power in [(2, 1.), (1, 0.), (0, -1.)]:
        with pytest.raises(ValueError):
            T.alignment(Q(q), Q(1), power)


def test_exact_observed_sum_and_opposite_sign():
    eps = 2.**-54
    row = dict(terms=[[1.], [eps], [-1.]], energy=[1.])
    assert T.linear(row, 'observed') == [(Q(eps), Q(1))]
    assert T.alignment(Q(-1), Q(1), 1.) == (-1., 1., 0.)
    with pytest.raises(ValueError):
        T.linear(row, 'invalid')


def limits(trials):
    v = [(Q(q), Q(e)) for q, e in trials]
    rs, null = T.constraints(v, 0, 'site')
    return T.interval(rs), T.interval(rs+[null])


def test_open_interval_and_null():
    assert limits([(2, 2), (3, 6), (1, 1)]) == ('(0.5, 2)', '(0.5, 2)')
    assert limits([(1, 1), (2, 2)]) == ('(2, inf)', 'empty')
    assert limits([(1, 2), (1, 2)]) == ('empty', 'empty')
    assert limits([(0, 0), (-1, 2)]) == ('(0, inf)', 'empty')
    assert limits([(1, 2), (2, 4), (.5, 1)]) == ('empty', 'empty')


def test_common_strength_feasibility_differs_from_profiling():
    # Trial 0 wins for small shared amplitudes. Its best score loses to trial 1.
    assert limits([(2, 8), (1, 1)])[1] != 'empty'
    assert T.profile(Q(2), Q(8))[1] < T.profile(Q(1), Q(1))[1]


def test_norm_error_and_orthogonal_residual():
    d = np.array([1., 0.])
    for w in [np.array([3., 0.]), np.array([.5, .5]), np.array([0., 1.])]:
        q, e = Q(d@w), Q(w@w)
        cos, ratio, a = T.alignment(q, e, d@d)
        assert ratio == pytest.approx(np.linalg.norm(w))
        assert cos == pytest.approx(w[0]/ratio)
        assert float(T.profile(q, e)[1]) == pytest.approx((1-np.linalg.norm(d-a*w)**2)/2)


def test_control_ties_and_observed_replay():
    c = dict(terms=[[1., 0.], [0., 0.], [1., -1.]], energy=[2., 2.], scores=[1., -2.])
    np.testing.assert_array_equal(T.curve(c, 'isolated', True)['fit'], [0, 0])
    np.testing.assert_array_equal(T.curve(c, 'observed', True)['fit'], [1, 0])


@pytest.mark.parametrize('field', ['stream', 'scene'])
@pytest.mark.parametrize('bad', [-1, 2, True, False, 0.0])
def test_invalid_scene_ids(field, bad):
    row = dict(galaxy=10, stream=0, scene=1)
    assert T.scene_key(row, 5) == (10, 5, 'A', 1)
    row[field] = bad
    with pytest.raises(ValueError):
        T.scene_key(row, 5)
