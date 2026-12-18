"""Local halo scores for one observation, with flexible source-light removal."""
import numpy as np
from scipy import sparse
from scipy.linalg import cho_factor, cho_solve
from scipy.ndimage import gaussian_filter, gaussian_gradient_magnitude, map_coordinates

from lenser.positive_refit import _sample
from lenser.source_grid import hats, negative_gradient


def edge_location(light, position, pixel, count, sigma):
    """Simulation design only. Rotate an offset around the lens centre at fixed radius."""
    if pixel <= 0 or count < 2 or sigma <= 0 or not np.isfinite(light).all():
        raise ValueError('invalid geometry')
    angle = np.arctan2(position[1], position[0]) + np.arange(count)*(2*np.pi/count)
    ring = np.linalg.norm(position)*np.array([np.cos(angle), np.sin(angle)])
    ij = ring[::-1]/pixel + (np.array(light.shape)[:, None]-1)/2
    if np.any(ij < 0) or np.any(ij > np.array(light.shape)[:, None]-1):
        raise ValueError('ring outside field')
    grad = gaussian_gradient_magnitude(light, sigma)
    values = map_coordinates(grad, ij, order=1)
    k = values.argmax()
    return ring[:, k].tolist(), [float(values[i]) for i in (0, k)]


def filters(templates, lens, design, *, include_projection=False):
    """Remove lens derivatives, then downweight directions fitted by source changes.

    Return columns with unit detector noise norm and a template response map.
    For Q the lens projector complement, the new weights before normalization
    are Q T - Q B (I + B' Q B)^-1 B' Q T. B includes a prior scale.
    """
    u, s, _ = np.linalg.svd(lens, full_matrices=False)
    q = u[:, s > s[0]*np.finfo(float).eps*max(lens.shape)]
    t = templates - q@(q.T@templates)
    b = design.T@q
    gram = (design.T@design).toarray() - b@b.T
    gram.flat[::len(gram)+1] += 1.
    coef = cho_solve(cho_factor(gram), design.T@t)
    adjusted = t - design@coef + q@(b.T@coef)

    def unit(a):
        norm = np.linalg.norm(a, axis=0)
        if not np.isfinite(norm).all() or np.any(norm <= np.finfo(float).eps):
            raise ValueError('degenerate response')
        return a/norm
    original, clean = unit(t), unit(adjusted)
    sensitivity = (clean*t).sum(axis=0)
    if (sensitivity <= 0).any():
        raise ValueError('invalid sensitivity')
    if include_projection:
        return original, clean, sensitivity, adjusted
    return original, clean, sensitivity


def local_weights(residual, n, width):
    """Relative precision amplitude under locally inflated variance."""
    if not np.isfinite(width) or width <= 0 or not np.isfinite(residual).all():
        raise ValueError('invalid local uncertainty')
    variance = gaussian_filter(residual.reshape(n, n)**2, width, mode='reflect')
    return 1./np.sqrt(np.maximum(variance.ravel(), 1.))


def measure(model, image):
    """Return single-image maps. No injection data or paired references enter."""
    fit = model.joint.measure(image)
    state = fit['source_fit']
    obs, w, x, initial, continued = model.fit_null(image, state['params'])
    if x[12] != 0:
        raise ValueError('nonzero null')
    cfg, f = model.cfg, model.f
    u, v, scale, log = model.rays(x, np.zeros_like(model.fields[0]))
    light = _sample(u, v, model.n, model.step, x[13:], x[13:], False)
    residual = (obs-model.blur@light)*w
    gx, gy = negative_gradient(u, v, model.n, model.step, x[13:])
    j = gx[:, None]*model.dx + gy[:, None]*model.dy
    radial = (gx*f.x+gy*f.y)*scale
    j[:, 2] = radial*(1+x[11])
    lens = np.column_stack((j, -x[2]*radial*log))
    field = gx[:, None]*model.fields[:, 0].T + gy[:, None]*model.fields[:, 1].T
    blur = sparse.diags(w)@model.blur
    source = (blur@hats(u, v, cfg['grid_nodes'], cfg['step_arcsec']))*cfg['prior_fraction']
    raw, clean, expected = filters(blur@field, blur@lens, source)
    rms = max(1., np.sqrt(np.mean(residual**2)))
    scores = dict(screen=(residual@raw)/rms, adjusted=(residual@clean)/rms)
    # Fixed unit-strength Gaussian template log-ratio surrogate. Calibrate
    # on whole negative images because the noise and fit errors are correlated.
    amp = expected/rms
    scores['weighted'] = amp*(scores['adjusted']-amp/2)
    if 'residual_width_psf' in cfg:
        # Repeat the projection in the new metric. Weighting only the
        # residual would reintroduce sensitivity to lens derivatives.
        h = local_weights(residual, f.n, cfg['residual_width_psf']*f.sigma)
        local = sparse.diags(h)
        simple, flexible, response = filters((local@blur)@field, (local@blur)@lens, local@source)
        scores['local_screen'] = (residual*h)@simple
        scores['local_adjusted'] = (residual*h)@flexible
        scores['local_weighted'] = response*(scores['local_adjusted']-response/2)
    extra = {}
    if 'conjugate' in cfg:
        from lenser.conjugate import scan
        maps, info = scan(f,u,v,w,residual,blur@lens,blur@field,cfg['conjugate'],
                          keep_common=cfg.get('arc_basis',False))
        scores.update(maps)
        extra = dict(arc=info, start_status=fit['start_status'], source_status=state['status'])
    failed = min(fit['start_status']+state['status']) <= 0 or initial['status'] or continued['status']
    return dict(maps={k:z.tolist() for k,z in scores.items()}, expected=expected.tolist(),
                rms=float(rms), failed=bool(failed), initial=initial, continued=continued, **extra)
