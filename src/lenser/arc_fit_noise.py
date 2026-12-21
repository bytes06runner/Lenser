"""D-366. Balanced contrasts on a common hidden-pixel scale."""
import numpy as np
from scipy.linalg import solve_triangular

LABELS = ('mean', 'fit', 'counts', 'interaction')
SIGNS = np.array([[1,1,1,1], [1,1,-1,-1], [1,-1,1,-1], [1,-1,-1,1]], float)


def close(a, b):
    np.testing.assert_allclose(a, b, atol=1e-7, rtol=1e-7, equal_nan=False)


def matched(left, right):
    for field in ('keep', 'held', 'grid', 'optics', 'sky', 'mean'):
        if not np.array_equal(left[field], right[field]):
            raise ValueError('different ordered support or scene: '+field)


def effects(cells):
    if cells.ndim != 2 or len(cells) != 4 or not np.isfinite(cells).all():
        raise ValueError('invalid crossed cells')
    result = SIGNS.T @ cells / 4
    close(SIGNS @ result, cells)
    close(np.mean(cells**2), np.sum(np.mean(result**2, axis=1)))
    return result


def cross(ops, counts, mu_e, mu_h, sd_e, sd_h):
    """Return common-scale vectors, energy budgets and independent-input risks."""
    if (ops.shape != (2, len(mu_h), len(mu_e)) or counts.shape != (2, len(mu_e))
            or sd_e.shape != mu_e.shape or sd_h.shape != mu_h.shape
            or not (np.all(sd_e >= 0) and np.all(sd_h > 0))):
        raise ValueError('bad conditional inputs')
    w = ops / sd_h[None, :, None]
    bias = (mu_h - ops @ mu_e) / sd_h
    noise = -(w @ (counts-mu_e).T).transpose(0, 2, 1)
    cells = ((mu_h[:, None] - ops @ counts.T).transpose(0, 2, 1) / sd_h)
    close(cells, bias[:, None, :] + noise)
    b2 = np.mean(bias**2, axis=-1)
    n2 = np.mean(noise**2, axis=-1)
    bn = 2*np.mean(bias[:, None, :]*noise, axis=-1)
    total = np.mean(cells**2, axis=-1)
    close(b2[:, None] + n2 + bn, total)
    energy = np.stack([np.broadcast_to(b2[:, None], n2.shape), n2, bn, total], axis=-1)
    cells = cells.reshape(4, -1)
    coef = effects(cells)
    close(coef[3], -(w[0]-w[1]) @ (counts[0]-counts[1])/4)

    def risk(offset, op):
        a = float(np.mean(offset**2))
        v = float(np.sum((op*sd_e)**2)/len(offset))
        return [a, v, a+v]
    risks = [risk(b, a) for b, a in zip(bias, w, strict=True)]
    risks.append(risk(bias[0]-bias[1], w[0]-w[1]))
    return dict(cells=cells.tolist(), bias=bias.tolist(), effects=coef.tolist(),
                energy=energy.reshape(4, 4).tolist(), risks=risks,
                mean_shift=float(np.mean((coef[0]-bias.mean(0))**2)))


def project(lower, templates, sd_h, held_noise, result, index, scores):
    """The templates are already whitened with the native Cholesky factor."""
    diff = templates[:, 1:] - templates[:, :1]
    def apply(v):
        return solve_triangular(lower, (np.asarray(v)*sd_h).T, lower=True).T @ diff
    cells = apply(result['cells'])
    coef = apply(result['effects'])
    close(effects(cells), coef)
    noise = solve_triangular(lower, held_noise, lower=True) @ diff
    energy = np.sum(templates**2, axis=0)
    cost = -.5*(energy[1:]-energy[0])
    close(cells[3*index] + noise + cost, np.subtract(scores[1:], scores[0]))
    return dict(cells=cells.tolist(), effects=coef.tolist(), noise=noise.tolist(), cost=cost.tolist())


def leader(values):
    a = np.asarray(values, dtype=float)
    if a.shape != (len(LABELS),) or not np.isfinite(a).all() or (a < 0).any():
        raise ValueError('invalid metrics')
    if np.sort(a)[-2] >= a.max() - 100*np.finfo(float).eps*max(1., a.max()):
        return 'tie'
    return LABELS[a.argmax()]


def route(groups):
    if not groups or any(np.shape(v) != (3,len(LABELS)) for v in groups.values()):
        raise ValueError('missing galaxy metrics')
    winners = {leader(metric) for metrics in groups.values() for metric in metrics}
    return next(iter(winners)) if len(winners) == 1 and 'tie' not in winners else 'mixed'
