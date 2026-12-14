import numpy as np
import pytest
from scipy.optimize import check_grad

from scripts import s3_noise_probe as P


def test_gradient_with_draw_consistency():
    rng = np.random.default_rng(8)
    x = rng.normal(size=(6, 2, 3, 5))
    x[..., -1] = 1.
    w = rng.normal(size=15)
    err = check_grad(lambda v: P.objective(v, x, .7)[0],
                     lambda v: P.objective(v, x, .7)[1], w)
    assert err < 1e-6
    swapped = P.objective(w, x[:, ::-1], .7)
    loss, grad = P.objective(w, x, .7)
    assert swapped[0] == pytest.approx(loss)
    np.testing.assert_allclose(swapped[1], grad)


def test_consistency_only_penalizes_changes_in_relative_scores():
    x = np.ones((3, 2, 3, 2))
    x[:, 1, :, 0] += 1
    same = np.ones(6)
    assert P.objective(same, x, 1.)[0] == P.objective(same, x, 0.)[0]
    same[0] = 0
    assert P.objective(same, x, 1.)[0] > P.objective(same, x, 0.)[0]


def test_fit_learns_single_images_and_guards_against_flat_features():
    x = np.tile(np.eye(3), (8, 2, 1, 1))
    pred, _ = P.fit(x, 1.)
    np.testing.assert_equal(pred(x[0, 0]).argmax(1), np.arange(3))
    with pytest.raises(ValueError, match='invalid training'):
        P.fit(x*0, 1.)


def test_holdout_does_not_change_fit_or_threshold():
    rng = np.random.default_rng(18)
    keys = np.arange(128)
    kinds = np.tile([*P.N.KINDS, 'clean'], 32)
    x = rng.normal(size=(len(keys), 2, 3, 6))
    z = x[..., :3].copy()
    a = P.compare(x, z, keys, keys, kinds, n_boot=5)
    x[~P.split(keys)] += 10
    b = P.compare(x, z, keys, keys, kinds, n_boot=5)
    for k in ('fits', 'train_cuts'):
        assert a[k] == b[k]
    with pytest.raises(ValueError, match='leakage'):
        P.compare(x, z, keys*0, keys, kinds, n_boot=5)


def test_cut_counts_separate_classes_with_ties():
    q = np.array([[[.6, .2, .2], [.5, .3, .2], [.8, .1, .1]]])
    scores = P.measures(q, .5)
    assert scores['fit_cut_cdm'] == 1
    assert scores['fit_cut_axion'] == scores['fit_cut_false_alarm'] == 0
    assert scores['fit_cut_recovery'] == .5
