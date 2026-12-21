import numpy as np
import pytest

from scripts import s3_arc_wide_rerank as W


def sample():
    return dict(scores=[1., 3., 4.], energy=[2., 4., 2.],
                terms=[[0., 5., 0.], [2., 0., 0.], [0., 0., 5.]])


def test_rival_switch_creates_interaction_only_when_reranked():
    arms = W.scores(sample())
    np.testing.assert_array_equal(arms, [[1, 3, 4], [1, -2, 4], [1, 3, -1], [1, -2, -1]])
    rows = [W.measure(v, np.array([.1, .2, .5]), 0, .1) for v in arms]
    assert [v['winners'] for v in rows] == [[2], [2], [1], [0]]
    assert W.interaction([v['margin'] for v in rows]) == 4
    for fixed in W.fixed_rivals(arms, 0, [1, 2]).values():
        assert W.interaction(fixed) == 0
    assert rows[-1]['inside'] and rows[-1]['regional'] == 2


def test_cost_only_control():
    m = sample()
    with pytest.raises(ValueError, match='control'):
        W.scores(m, True)
    m['terms'][1][0] = 0
    m['scores'][0] = -1
    np.testing.assert_array_equal(W.scores(m, True)[-1], [-1, -2, -1])


@pytest.mark.parametrize('offset', [0., 1e-15])
def test_ties_and_radius_boundary(offset):
    v = W.measure(np.array([1., 1.+offset, -1.]), np.array([.1, .2, .3]), 0, .1)
    assert v['distance'] is None and v['winners'] == [0, 1] and not v['inside']
    assert v['rank'] == 1


@pytest.mark.parametrize('tol', [.01, .4])
def test_absent_radius_group(tol):
    v = W.measure(np.array([0., 1.]), np.array([.1, .2]), 0, tol)
    assert v['regional'] is None
    assert W.interaction([None]*4) is None


def test_invalid_terms():
    m = sample()
    with pytest.raises(AssertionError):
        W.scores(dict(m, scores=[0., 3., 4.]))
    for e in [[0., 4., 2.], [2., -4., 2.], [np.nan, 4., 2.], [2., 4.]]:
        with pytest.raises(ValueError):
            W.scores(dict(m, energy=e))
    m['energy'][0] = m['terms'][1][0] = m['scores'][0] = 0.
    assert all(v[0] == 0 for v in W.scores(m))


def test_stream_reordering_and_missing_and_duplicate_rows():
    r = dict(galaxy=10, site=5, stream='A', near=True, nearest=1)
    s = dict(r, stream='B', nearest=2)
    pairs = [(W.key(z), None, None, None, z['nearest']) for z in (r, s)]
    assert [v[0] for v in W.join(pairs, [s, r])] == [r, s]
    for rows in ([r], [s, s], [s, dict(r, nearest=2)], [s, r, dict(r, site=7)]):
        with pytest.raises(ValueError):
            list(W.join(pairs, rows))


def test_nearby_contradiction_and_original_rank_replay():
    c = dict(energy=[2., 2., 2.], scores=[-1., -1., -1.], terms=[[0.]*3]*3)
    m = sample()
    d = np.array([0., 1., 2.])
    z = {name: W.I.rank(np.array(a['scores']), 0, d) for name, a in [('control', c), ('injected', m)]}
    r = dict(galaxy=1, site=8, stream='A', nearest=0, distances=d, near=True, arms={'original': z})
    out = W.analyze(r, c, m, [0., 1., -1.], .3)
    assert out['roles'] == dict(observed=[2], lower=[1], upper=[2])
    assert out['rows'][0]['control'] == [0, 1, 2]
    assert not out['rows'][0]['shared']
    with pytest.raises(ValueError, match='contradiction'):
        W.analyze(r, c, m, [0., 1., 1.], .3)
    z['injected']['winners'] = [0]
    with pytest.raises(ValueError):
        W.analyze(r, c, m, [0., 1., -1.], .3)


def test_close_terms_must_not_flip_peak():
    m = dict(scores=[0., 1.e-10], terms=[[0., 0.], [1.+1.e-10, 1.], [0., 0.]], energy=[2., 2.])
    with pytest.raises(ValueError, match='changed peak'):
        W.scores(m)
