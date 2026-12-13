import numpy as np
from scipy.special import softmax

from scripts.s3_signal import offsets, scores


def test_offsets_recover_bias():
    bias = np.array([0., 0.7, -0.4])
    p = softmax(np.eye(3) + bias, axis=1)[None, None]
    np.testing.assert_allclose(offsets(p), -bias, atol=1e-6)


def test_injection_axes_and_ties():
    for p, expected in [(np.eye(3), 1.), (np.ones((3, 3))/3, .5)]:
        s = scores(np.tile(p, (4, 5, 1, 1)))
        for name in ['cdm', 'axion']:
            assert s[name]['auc'] == s[name]['paired_win'] == expected
