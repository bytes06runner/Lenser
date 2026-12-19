"""Fixed negative-peak diagnostics. Supplied truth is used only after selection."""
from types import SimpleNamespace

import numpy as np

from lenser.arc_transfer import suppress
from lenser.source_grid import hats


def selection(rows, cuts):
    """Union of alarms and cutoff ties, retaining method-specific roles."""
    selected = {}
    for r in rows:
        if len(r['fits']) != 1:
            raise ValueError('calibration controls only')
        status = {}
        for method, cut in cuts.items():
            values = np.asarray(r['fits'][0][method])
            if values.ndim != 1 or not np.isfinite(values).all() or not np.isfinite(cut):
                raise ValueError('invalid selection')
            if values.max() >= cut:
                status[method] = 'alarm' if values.max() > cut else 'boundary'
        if status:
            if r['galaxy'] in selected:
                raise ValueError('repeated control')
            selected[r['galaxy']] = status
    return selected


def lattice(model, scale):
    """Vary the half-width and spacing separately, keeping the central node."""
    if scale not in ('base', 'wide', 'fine') or model.n % 2 != 1:
        raise ValueError('invalid grid')
    return SimpleNamespace(n=model.n if scale == 'base' else 2*model.n-1,
                           step=model.step/(2 if scale == 'fine' else 1), cfg=model.cfg)


def peak_direction(residual, q, g, saved):
    """Reproduce every score, then isolate the winning template by least squares."""
    scores, rank = suppress(residual, q, g)
    if rank != g.shape[1]:
        raise ValueError('rank loss')
    np.testing.assert_allclose(scores, saved, rtol=1.e-7, atol=1.e-7)
    j = int(np.argmax(saved))
    if scores.argmax() != j:
        raise ValueError('changed peak')
    h = q[:, j] - g @ np.linalg.lstsq(g, q[:, j], rcond=None)[0]
    np.testing.assert_allclose(g.T @ h, 0., atol=1.e-7)
    np.testing.assert_allclose(residual @ h - h @ h / 2, scores[j], atol=1.e-7)
    return j, h


def coverage(coord, grid, throughput_light):
    """Fractional loss of partition of unity, weighted by positive true flux."""
    a = hats(*coord, grid.n, grid.step)
    weight = np.asarray(throughput_light)
    unit = a @ np.ones(a.shape[1])
    if (weight.shape != unit.shape or not np.isfinite(weight).all()
            or weight.sum() <= 0 or (weight < 0).any()
            or not ((unit >= 0) & (unit <= 1 + 1.e-10)).all()):
        raise ValueError('invalid brightness or interpolation')
    return float(np.average(np.clip(1.-unit, 0., 1.), weights=weight))


def decompose(truth, obs, w, h, predictions):
    """Ordered signed telescoping sum along the original winning direction."""
    exact, projected, fitted, noisy = predictions
    terms = dict(noise=obs-truth, refit=fitted-noisy, mapping=projected-fitted,
                 family=exact-projected, light=truth-exact)
    out = {k: float((w*v) @ h) for k, v in terms.items()}
    out['cost'] = float(-.5*(h@h))
    np.testing.assert_allclose(sum(terms.values()), obs-noisy, atol=1.e-10)
    np.testing.assert_allclose(sum(out.values()), (w*(obs-noisy))@h+out['cost'], atol=1.e-7)
    return out
