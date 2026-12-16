"""Predict light on a disjoint side of a simulated lens with no access to held pixels."""
import numpy as np
from scipy.ndimage import gaussian_filter, maximum_filter
from scipy.optimize import nnls


def masks(fit, gap, reverse=False):
    if not isinstance(gap, int) or gap < int(3*fit.sigma+.5) or gap >= fit.n//2:
        raise ValueError('gap must cover the optical kernel radius on each side')
    x = np.indices((fit.n, fit.n))[1]
    left, right = x < fit.n//2-gap, x >= fit.n//2+gap
    return (right, left) if reverse else (left, right)


def forecast(fit, image, train, test, peak_count, scales):
    """Fit the smooth model and extra knots on one side only, then predict both sides."""
    rigid, flex, obs, sigma = fit.solve_image(image, mask=train)
    pred = fit.forward(flex.x)[0].reshape(obs.shape)
    excess = (obs-pred)/sigma.reshape(obs.shape)
    filtered = gaussian_filter(np.where(train, excess, 0.), 1.)
    peaks = np.flatnonzero(train & (filtered == maximum_filter(filtered, 5)) & (filtered > 0))
    peaks = peaks[np.argsort(-filtered.ravel()[peaks], kind='stable')[:peak_count]]
    if np.any(train & test):
        raise ValueError('overlapping regions')
    extra = np.zeros_like(obs)
    matched = 0
    if len(peaks):
        u, v = fit.x-fit.dx@flex.x[4:], fit.y-fit.dy@flex.x[4:]
        def centre(vec):
            return vec.reshape(fit.n, fit.sampling, fit.n, fit.sampling).mean((1, 3)).ravel()[peaks]
        radius = np.hypot(u[:, None]-centre(u), v[:, None]-centre(v))
        basis = fit.project(np.concatenate([np.exp(-radius/r) for r in scales], axis=1))
        design = (basis/sigma[:, None])[train.ravel()]
        weights, _ = nnls(design, excess[train])
        # Only count active basis centres whose source-plane neighbourhood is
        # also sampled on the far side. No measured far-side intensities enter.
        near = radius.reshape(fit.n, fit.sampling, fit.n, fit.sampling, -1).min((1, 3))
        nearest = near[test].min(axis=0)
        matched = int(np.sum((weights > 0) & np.concatenate([nearest <= r for r in scales])))
        extra = (basis@weights).reshape(obs.shape)
    status = dict(matched=matched, rigid=rigid.status, flexible=flex.status, peaks=len(peaks),
                  bound_hits=int(np.count_nonzero(flex.active_mask)))
    return pred, extra, status


def score(fit, image, gap, reverse, peak_count, scales):
    train, test = masks(fit, gap, reverse)
    y = (np.asarray(image.shape)-fit.n)//2
    obs = image[y[0]:y[0]+fit.n, y[1]:y[1]+fit.n]
    pred, extra, state = forecast(fit, image, train, test, peak_count, scales)
    # Unweighted squared error. Reflection preserves the entire intensity distribution
    # and norm of the held prediction for the extra light, without touching the baseline.
    residual = (obs-pred)[test]
    def mse(addition):
        return np.mean((residual-addition[test])**2)
    return dict(**state, held_pixels=int(test.sum()), baseline=np.mean(residual**2),
                source=mse(extra), reflected=mse(extra[::-1]), power=np.mean(extra[test]**2))



def summary(records, cfg):
    """Relative squared loss summed over both directions per scene, then averaged."""
    n = cfg['groups']
    draws = np.random.default_rng(cfg['seed']+1).integers(n, size=(cfg['bootstrap'], n))
    def interval(x):
        return dict(mean=x.mean(), median=np.median(x), improved=int((x > 0).sum()),
                    ci=np.quantile(x[draws].mean(axis=1), [.025, .975]).tolist())
    if len(cfg['fit_sampling']) != 2 or cfg['fit_sampling'][1] <= cfg['fit_sampling'][0]:
        raise ValueError('expected coarse then fine sampling')
    out, primary = {}, {}
    for name, sides in records.items():
        if len(sides) != 2:
            raise ValueError('need two fit grids')
        effects = []
        for pairs in sides:
            losses = np.array([[[row[k] for k in ('baseline', 'source', 'reflected')]
                                for row in pair] for pair in pairs])
            if losses.shape != (n, 2, 3) or not np.isfinite(losses).all() or (losses[..., 0] <= 0).any():
                raise ValueError('incomplete folds or invalid error')
            b, s, r = losses.sum(1).T
            effects.append(((b-s)/b, (r-s)/b))
        primary[name] = effects[1][0]
        out[name] = dict(boundary_fraction=np.mean([r['bound_hits'] > 0 for pair in sides[1] for r in pair]),
                         supported_folds=sum(r['matched'] > 0 for pair in sides[1] for r in pair),
                         fine=interval(effects[1][0]), coarse=interval(effects[0][0]),
                         over_reflection=interval(effects[1][1]),
                         grid_change=interval(effects[1][0]-effects[0][0]),
                         mean_absolute_grid_change=np.mean(abs(effects[1][0]-effects[0][0])))
    knots = out['knots']
    fails = sum(min(r['rigid'], r['flexible']) <= 0 for sides in records.values()
                for pairs in sides for pair in pairs for r in pair)
    checks = dict(gain=knots['fine']['mean'] >= cfg['min_relative_gain'] and knots['fine']['ci'][0] > 0,
                  registration=knots['over_reflection']['ci'][0] > 0,
                  smooth=out['smooth']['fine']['mean'] >= -cfg['max_smooth_penalty'],
                  grid=all(v['mean_absolute_grid_change'] <= cfg['max_grid_difference'] for v in out.values()),
                  convergence=fails == 0)
    return dict(clump_minus_smooth=interval(primary['knots']-primary['smooth']),
                summary=out, screens=checks, unconverged=fails, promising=all(checks.values()))
