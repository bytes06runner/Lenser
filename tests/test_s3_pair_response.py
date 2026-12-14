import numpy as np
import pytest

from scripts.s3_pair_response import response


def test_scene_offsets_can_mask_perfect_paired_ranking():
    z = np.zeros((4, 3, 3))
    z[:, :, 1] = np.arange(4)[:, None] * 10
    z[:, 1, 1] += 1
    keys = np.array([-1, -1, 2, 3])
    d = response(z, 1, keys)
    assert d['paired_win'] == 1 and d['paired_ci'] == [1, 1]
    assert d['unpaired_auc'] == pytest.approx(10/16)
    assert d['n_clusters'] == 3
    assert response(z, 2, keys)['paired_win'] == .5
