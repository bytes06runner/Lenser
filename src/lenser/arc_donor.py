"""Development diagnostic. Geometry precedes exposures and all injection information."""
import numpy as np
from scipy import sparse
from scipy.linalg import cho_solve

from lenser.arc_prediction import conditional
from lenser.arc_retention import profiled


def split(blur, design, positive):
    """Return two opposite-parity regions and optically separated common context.

    At each node, match the smaller of the two total ray weights. Keep
    detector pixels with at least half a pixel's matched weight. This is
    a geometric screen, not a claim of identical surface-brightness maps.
    """
    if positive.dtype != bool or np.any(blur.data < 0) or np.any(design.data < 0):
        raise ValueError('invalid geometry')
    np.testing.assert_allclose(blur.sum(1).A1, 1.)
    pure = [blur@other.astype(float) == 0 for other in (~positive, positive)]
    mass = [design[q].sum(0).A1 for q in pure]
    matched = np.minimum(*mass)
    regions = []
    for q, w in zip(pure, mass):
        frac = np.divide(matched, w, out=np.zeros_like(w, dtype=float), where=w > 0)
        regions.append(q & (design@frac >= .5))
    # A pixel accepted against the full opposing side can lose its actual
    # partner during selection. Prune to mutual support, never adding rays.
    while True:
        kept = [q & ((design@(design[r].sum(0).A1 > 0)) >= .5)
                for q, r in (regions, regions[::-1])]
        if all(np.array_equal(a, b) for a, b in zip(kept, regions)):
            break
        regions = kept
    footprints = [blur[q].sum(0).A1 > 0 for q in regions]
    shared = footprints[0] | footprints[1]
    context = blur@shared.astype(float) == 0
    if (not all(q.any() for q in [context, *regions]) or
            (footprints[0] & footprints[1]).any() or
            np.intersect1d(blur[context].indices, np.flatnonzero(shared)).size):
        raise ValueError('empty or overlapping regions')
    for target, donor in (regions, regions[::-1]):
        if np.any(design[target]@(design[donor].sum(0).A1 > 0) < .5):
            raise ValueError('missing source correspondence')
    return context, *regions


def fit(design, data, training, target, sky, peak, prior, smooth=None):
    """Fix exterior shot weights from exterior counts. No target data enter."""
    if (training & target).any() or sky <= 0 or peak <= 0:
        raise ValueError('invalid training mask or scale')
    y = data[training]
    w = 1/np.sqrt(sky**2 + np.abs(y if smooth is None else smooth[training]))
    e = sparse.diags(w) @ (design[training]*peak)
    p = design[target]*peak
    cov, mu = conditional(e, p, prior, w*y)
    return e, p, w, mu, cov


def evaluate(model, data, change, training, target, variance, prior):
    """Score only after fitting, with the same observation variance for both arms."""
    e, p, w, mu, uncertainty = model
    cov = uncertainty + np.diag(variance)
    l = np.linalg.cholesky(cov)
    residual = data[target]-mu
    mse = residual@cho_solve((l, True), residual)/len(mu)
    delta = w*change[training]
    _, leak = conditional(e, p, prior, delta)
    t = change[target]-leak
    energy = t@cho_solve((l, True), t)
    # Independent Schur-complement check by two penalized least-squares fits.
    z = variance**-.5
    joint = sparse.vstack((e, sparse.diags(z)@p))
    full = profiled(np.r_[delta, change[target]*z][:, None], joint, prior)[1][0]
    before = profiled(delta[:, None], e, prior)[1][0]
    np.testing.assert_allclose(energy, full-before, atol=1.e-8, rtol=1.e-7)
    return dict(loss=float(mse/2 + np.log(np.diag(l)).mean()), mse=float(mse),
                energy=float(energy), source_variance=float(np.trace(uncertainty)/len(mu)))


def compare(design, data, change, masks, sky, prior, smooth=None):
    context, target, donor = masks
    if (context & donor).any():
        raise ValueError('donor already in context')
    peak = max(sky, float(data[context].max()))
    def train(kept):
        return fit(design, data, kept, target, sky, peak, prior, smooth)
    base, added = train(context), train(context | donor)
    variance = sky**2 + np.abs(base[3] if smooth is None else smooth[target])
    out = [evaluate(m, data, change, kept, target, variance, prior)
           for m, kept in ((base, context), (added, context | donor))]
    if out[1]['source_variance'] > out[0]['source_variance']*(1+1.e-8):
        raise ValueError('conditioning increased posterior variance')
    return dict(context=out[0], with_donor=out[1],
                loss_change=out[1]['loss']-out[0]['loss'],
                energy_change=out[1]['energy']-out[0]['energy'])
