import numpy as np
import pytest
from scripts import s3_spatial_review as R


def fixture():
    ids = np.r_[np.arange(30), np.arange(100)]
    tags = np.repeat(['clean', 'shifted_plain', 'shifted_varied'], [30, 30, 70])
    return np.zeros((len(ids), len(R.NAMES), 3, 3)), ids, ids.copy(), tags


def test_aligned_has_all_three_comparisons():
    z, ids, keys, tags = fixture()
    for j, name in enumerate(R.NAMES):
        if name.startswith('aligned_'):
            z[:, j] = np.eye(3)
    r = R.evaluate(z, ids, keys, tags, n_boot=10)
    assert not set(r['fit_ids']) & set(r['held_ids'])
    held = r['groups']['shifted_varied']
    assert held['scores']['aligned']['accuracy'] == 1
    assert len(held['paired']) == 3
    for comp in held['paired'].values():
        assert comp['any_auc']['delta'] == pytest.approx(.5)


def test_no_threshold_fitting_on_held_lenses():
    z, ids, keys, tags = fixture()
    rng = np.random.default_rng(179)
    z[:] = rng.normal(size=z.shape)
    fit = R.M.grouped(ids, keys, tags)[1]
    expected = R.evaluate(z, ids, keys, tags, n_boot=4)
    z[~fit, :, :, 0] += 5
    actual = R.evaluate(z, ids, keys, tags, n_boot=4)
    assert actual['cuts'] == expected['cuts']
