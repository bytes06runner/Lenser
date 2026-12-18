"""Predict null scores from distant candidates, never from the target score."""
import numpy as np
from sklearn.covariance import LedoitWolf


def predictor(negative, xy, gap):
    """Regularise the covariance before conditioning each coordinate separately."""
    negative, xy = np.asarray(negative), np.asarray(xy)
    n, p = negative.shape
    if n < 2 or xy.shape != (p, 2) or not np.isfinite(xy).all() or not gap > 0:
        raise ValueError('invalid reference maps or exclusion')
    est = LedoitWolf().fit(negative)
    mu, cov = est.location_, est.covariance_
    weights = np.zeros_like(cov)
    for j in range(p):
        use = np.flatnonzero(np.linalg.norm(xy-xy[j], axis=1) > gap)
        if not len(use):
            raise ValueError('no distant positions')
        weights[j, use] = np.linalg.solve(cov[np.ix_(use, use)], cov[use, j])
    if not np.isfinite(weights).all():
        raise ValueError('invalid predictor')
    return mu, weights, float(est.shrinkage_)


def apply(scores, mu, weights):
    x = np.asarray(scores)
    pred = mu + (x - mu) @ weights.T
    return dict(original=x, centered=x-mu, distant=x-pred)
