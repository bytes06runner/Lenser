"""Predict a candidate aperture after removing it from all fitting stages."""
import numpy as np
from scipy.ndimage import maximum_filter

from lenser.source_grid import hats


def masks(f, position, widths):
    def pixel(x):
        return x.reshape(f.n, f.sampling, f.n, f.sampling).mean((1, 3))
    x, y = pixel(f.x), pixel(f.y)
    pixel_size = x[0, 1]-x[0, 0]
    radius = widths*np.sqrt(8.*np.log(2))*f.sigma*pixel_size
    core = np.hypot(x-position[0], y-position[1]) <= radius
    # No shared pre-blur pixels under the truncated separable optical model.
    reach = int(3*f.sigma + .5)
    keep = ~maximum_filter(core, size=4*reach+1, mode='constant')
    if not core.any() or not keep.any():
        raise ValueError('empty mask')
    return core, keep


def fit(model, image, keep, *, normalize_mask=False, scale_mask=None):
    """Hidden pixels are zeroed before peak finding, smoothing or optimisation."""
    f, joint = model.f, model.joint
    rigid, flex, obs, sig = f.solve_image(image, mask=keep, normalize_mask=normalize_mask)
    weights = np.where(keep.ravel(), 1./sig, 0.)
    if scale_mask is not None and (scale_mask.dtype != bool or scale_mask.shape != keep.shape
                                   or (scale_mask & ~keep).any() or not scale_mask.any()):
        raise ValueError('invalid scale mask')
    peak = obs.max() if scale_mask is None else obs[scale_mask].max()
    if peak <= 0:
        raise ValueError('no positive exterior scale')
    # Both arms start from the same smooth source family without added knots.
    start = joint.solve(np.r_[flex.x, 0.], obs, np.where(keep.ravel(), sig, np.inf),
                        'source', initial=True)
    x, record = model.solve(model.start(start.x, peak), None, obs.ravel()/peak,
                            weights*peak, model.cfg['initial_steps'])
    if x[12] != 0:
        raise ValueError('nonzero null amplitude')
    status = [int(s.status) for s in (rigid, flex, start)]
    return x, peak, dict(initial=status, final=record,
                         failed=bool(min(status)<=0 or record['status']))


def lights(model, x, peak, field):
    u, v, _, _ = model.rays(x, np.zeros_like(field))
    def source(a, b):
        return hats(a, b, model.n, model.step) @ (x[13:]*peak)
    return np.stack([source(u, v), source(u-field[0], v-field[1])])


def score(data, predicted, sky):
    """One fixed prediction in counts with a variance based on the null alone."""
    base, perturbed = predicted
    sigma = np.sqrt(sky**2 + np.maximum(base, 0.))
    t = (perturbed-base)/sigma
    r = (data-base)/sigma
    return dict(score=float(t @ (r-.5*t)), power=float(t@t), mse=float(np.mean(r*r)))
