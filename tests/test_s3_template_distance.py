import numpy as np
import pytest

from scripts import s3_template_distance as D


def test_flat_sky_metric_and_rank_deficiency():
    a = np.full((5, 5), 9.)
    b = a.copy()
    b[2, 3] += 5
    # Photon variance 9 plus background variance 16. Only a constant is fitted.
    raw, shift, affine = D.distances(a, b, 4)
    assert raw == pytest.approx(1.)
    assert shift == pytest.approx(np.sqrt(24/25))
    assert affine == pytest.approx(shift)
    with pytest.raises(ValueError):
        D.distances(a, b, 0)


def test_projected_distances_remove_smooth_modes():
    a = np.random.default_rng(1).normal(5, 1, (16, 20))
    gy, gx = np.gradient(a)
    b = 1.02*a + 1 + .3*gx - .2*gy
    raw, shift, affine = D.distances(a, b, 2)
    assert raw > 0 and shift < 1e-10 and affine < 1e-10
    c = b + gx*np.linspace(-1, 1, a.shape[1])
    raw, shift, affine = D.distances(a, c, 2)
    assert raw > shift > .1 and affine < 1e-10


def test_ranking_only_uses_observed_draws_and_cdm():
    z = np.zeros((6, 3, 3, 3))
    z[:, :, 1, 1] = 1
    z[:, 2] = np.nan
    z[:, :, 2] = np.nan
    dist = np.repeat(np.arange(6)[:, None], 3, axis=1)
    result = D.summarize(dist, z, np.array([-2, -2, 3, 4, 5, 6]), 1, n_boot=10)
    assert result['lower']['clusters'] == 2
    assert result['upper']['n'] == 3
    assert result['all']['paired_win'] == result['all']['auc'] == 1
    z[:, :2, 1, 1] = 0
    tied = D.summarize(dist, z, np.arange(6), 1, n_boot=10)
    assert tied['all']['auc'] == tied['all']['paired_win'] == .5


def test_reject_wrong_noise_recipe():
    with pytest.raises(ValueError, match='single-noise'):
        D.native(None, None, 0, {'double_poisson': np.ones(3, bool)}, None, None, 4)
