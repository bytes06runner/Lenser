"""Alternate, image-only initializations for the halo-free lens fit."""
import numpy as np


def earlier(f, image):
    rigid, flex, obs, sigma = f.solve_image(image)
    if min(rigid.status, flex.status) <= 0 or sigma.min() <= 0:
        raise ValueError('invalid initial solution')
    np.testing.assert_array_equal(obs, image)
    light = np.maximum(obs-4*f.sky, 0.)
    if light.sum() <= 0:
        raise ValueError('no bright pixels')
    # Repeat AngularFit's light-weighted starting point without a parametric refit.
    radius = np.clip(np.average(f.radius, weights=light), .6, 1.6)
    circular = np.zeros(16)
    circular[:4] = [np.log(obs.max()), 6., 0., 6.]
    circular[6] = radius
    return dict(rigid=np.r_[rigid.x, np.zeros(5)], flexible=np.r_[flex.x, 0.],
                circular=circular)


def choose(fits):
    """Stable minimum of the common padded objective, before any halo scan."""
    if not fits or next(iter(fits)) != 'original':
        raise ValueError('original must come first')
    for fit in fits.values():
        cost = fit['padded']['loss']
        if (fit['initial']['status'] or fit['continued']['status']
                or fit['initial']['strength'] != 0. or fit['continued']['strength'] != 0.
                or not np.isfinite(cost) or cost < 0.):
            raise ValueError('invalid null fit')
    return min(fits, key=lambda k: fits[k]['padded']['loss'])
