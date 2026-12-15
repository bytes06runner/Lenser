import numpy as np
import pytest

from scripts import s3_strength_contrast as C


def test_exclude_within_source_and_recompute_split():
    keys = np.arange(60) // 2
    m = np.zeros((60, 2, 2))
    m[:, :, 0] = 5*keys[:, None]
    m[:, :, 1] = m[:, :, 0] + 1
    out = C.contrast(m, keys, np.arange(60), 7, n_boot=40)
    assert out['paired_win']['upper'] == 1
    # All same-source comparisons win. Only between-source pairs count in AUC.
    assert out['distinct_source_auc']['upper'] == .5
    assert out['distinct_source_auc']['ci95'] == [0., 0.]
    m[30:, :, 1] += 500
    out = C.contrast(m, keys, np.arange(60), 7, n_boot=40)
    assert out['distinct_source_auc']['difference'] == .5
    assert out['distinct_source_auc']['ci95'][0] < .5


def test_ties_and_invalid_split():
    m = np.zeros((80, 2, 2))
    out = C.contrast(m, np.arange(80), np.arange(80), 1, n_boot=10)
    for row in out.values():
        assert row['difference'] == 0 and row['upper'] == .5
    with pytest.raises(ValueError, match='distinct source'):
        C.contrast(m, np.arange(80), np.ones(80), 1)
