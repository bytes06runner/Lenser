import numpy as np

from scripts import s3_noise_controls as noise


def test_ties_and_source_clusters():
    z = np.zeros((4, 3, 3, 3))
    s = noise.summarize(z, 1, np.array([-1, -1, 1, 2]))
    assert s['n_clusters'] == 3
    for key in ('shared', 'independent', 'smooth_null', 'noiseless'):
        assert s[key] == dict(mean=.5, ci95=[.5, .5])
    assert s['independent_minus_null']['mean'] == 0


def test_shared_draw_can_hide_noise():
    z = np.zeros((6, 3, 3, 3))
    z[:, 1, :, 1] = 10
    z[:, :, 1, 1] += 1
    # Reversing the order of noisy draws leaves both effects unchanged.
    z[::2] = z[::2, [1, 0, 2], :, :]
    keys = np.arange(len(z))
    s = noise.summarize(z, 1, keys)
    assert s['shared']['mean'] == s['noiseless']['mean'] == 1
    assert s['independent']['mean'] == s['smooth_null']['mean'] == .5
    assert s['median_abs_null'] == 10
    assert s['median_abs_shared'] == 1
    assert s == noise.summarize(z, 1, keys)
    assert noise.summarize(z, 2, keys)['shared']['mean'] == .5


def test_margin_invariant_to_image_specific_logit_offset():
    rng = np.random.default_rng(14)
    z = rng.integers(-10, 10, size=(12, 3, 3, 3))
    keys = np.arange(len(z))
    assert noise.summarize(z, 2, keys) == noise.summarize(z + z[..., :1], 2, keys)
