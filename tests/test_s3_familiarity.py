import numpy as np
import pytest

from scripts.s3_familiarity import matched_rows, summarize


def test_matching_stratifies_without_replacement():
    flags = np.tile([True, False], 30)
    target = flags[:6]
    rows = matched_rows(flags, target, np.random.default_rng(1), (10, 30, 60))
    assert len(np.unique(rows)) == rows.size
    assert np.all(flags[rows] == target[:, None])
    assert np.all((rows >= [0, 10, 30]) & (rows < [10, 30, 60]))
    with pytest.raises(ValueError):
        matched_rows(flags, flags, np.random.default_rng(1), (10, 30, 60))


def test_interval_uses_paired_rows_and_prefix_weights():
    x = np.arange(10.)[:, None, None] + np.zeros((10, 3, 4))
    x[:, 1, 1] += 3
    summary = summarize(x)
    middle = summary['15000']
    assert middle['training_minus_validation']['ci95'] == [2, 2]
    assert middle['shared_minus_validation']['mean'] == 0
    assert middle['new_band_minus_validation_relative_to_smaller_model']['mean'] == 3
    assert summary['30000']['training_minus_validation']['mean'] == 0


def test_weighted_review_resamples_same_lens_together():
    from scripts.s3_familiarity_review import combine, gaps
    clean = np.arange(5.)[:, None]
    # Clean and shifted contributions cancel exactly only with paired resampling.
    r = combine(clean, -clean, np.ones_like(clean), 1/3)
    np.testing.assert_allclose(r['ci95'], [[1/3], [1/3]])
    p = np.zeros((2, 10, 3, 4, 3, 3))
    p[..., 0] = 1
    p[:, :, :, 1] = np.eye(3)
    full, shared = gaps(p)
    np.testing.assert_allclose(full[0], [0, 4/9, 2/9])
    assert not shared.any()
