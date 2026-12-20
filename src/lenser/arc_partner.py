"""Geometric selection of partner pixels with a common exterior reconstruction."""
import numpy as np
from scipy import sparse
from scipy.linalg import solve_triangular
from scipy.optimize import linear_sum_assignment

from lenser import arc_context as C
from lenser.arc_prediction import precision, operators


def validate_masks(blur, e, a, b):
    if any(q.dtype != bool or q.shape != (blur.shape[0],) or not q.any() for q in (e,a,b)):
        raise ValueError('bad or empty region')
    support = [(blur[q].sum(axis=0).A1 > 0) for q in (e,a,b)]
    if any((x & y).any() for i,x in enumerate(support) for y in support[:i]):
        raise ValueError('shared optical footprint')


def aperture(model, position, widths, axes):
    """Target disk, opposite annular sector and full blur guard, fixed before fitting."""
    f = model.f
    core, _ = C.patch_prediction.masks(f, position, widths)
    a = core.ravel()
    def centres(x):
        return x.reshape(f.n,f.sampling,f.n,f.sampling).mean((1,3)).ravel()
    x,y = centres(f.x), centres(f.y)
    r = np.hypot(x,y)
    lo,hi = model.cfg['annulus_arcsec']
    b = ((r >= lo) & (r <= hi) &
         (-(x*position[0]+y*position[1]) >= np.cos(np.pi/(2*axes))*r*np.linalg.norm(position)))
    footprint = model.blur[a|b].sum(axis=0).A1 > 0
    e = model.blur @ footprint.astype(float) == 0.
    validate_masks(model.blur, e, a, b)
    return e,a,b


def overlaps(plus, minus, a, b, peak):
    """Intersection of unit-mass ray distributions, reversing orientation."""
    target = np.r_[minus[a].sum(axis=0).A1, plus[a].sum(axis=0).A1]
    donor = sparse.hstack([plus[b],minus[b]], format='csr')
    total = donor.sum(axis=1).A1
    if peak <= 0 or np.any(target < 0.) or np.any(donor.data < 0.):
        raise ValueError('invalid ray weights')
    target_support = float(target.sum()/(a.sum()*peak))
    if target.sum() == 0:
        return np.zeros(len(total)), total/peak, target_support
    target /= target.sum()
    inv = np.divide(1., total, out=np.zeros_like(total), where=total>0)
    d = (sparse.diags(inv) @ donor).tocsr()
    d.sum_duplicates()
    d.data = np.minimum(d.data, target[d.indices])
    return d.sum(axis=1).A1, total/peak, target_support


def match(overlap, support, target_support, brightness, radius, spec, *, budget=None):
    """Maximum-overlap subset against an equal-size, lower-overlap control."""
    arrays = np.asarray([overlap, support, brightness, radius])
    if (arrays.ndim != 2 or not np.isfinite(arrays).all() or
            not np.isfinite(target_support) or not 0 < spec['max_sector_fraction'] <= .5
            or spec['min_overlap_difference'] <= 0):
        raise ValueError('invalid matching inputs')
    ids = np.flatnonzero(support >= spec['min_grid_support'])
    ordered = ids[np.argsort(overlap[ids], kind='stable')]
    half = len(ids)//2
    limit = int(spec['max_sector_fraction']*len(ids))
    if budget is not None:
        if not isinstance(budget, (int, np.integer)) or budget < 0:
            raise ValueError('invalid donor budget')
        limit = min(budget, limit)
    empty = np.array([], dtype=int)
    if target_support < spec['min_grid_support'] or not limit:
        return empty, empty
    pool = ordered[:half]
    high = ids[np.argsort(-overlap[ids], kind='stable')[:limit]]
    high = high[overlap[high] >= overlap[pool[-1]] + spec['min_overlap_difference']]
    if not high.size:
        return empty, empty
    features = np.column_stack([np.log1p(np.maximum(brightness,0.)), radius])
    scale = np.std(features[ids], axis=0)
    diff = (features[high,None]-features[pool])/np.where(scale>1.e-10,scale,1.)
    cost = np.sum(diff**2, axis=-1)
    row, col = linear_sum_assignment(cost)
    if len(row) != len(high):
        raise ValueError('unpaired donor')
    return high[row], pool[col]


def score(mean, cov, within, delta, y, a, b):
    """Hold the posterior over the lens fixed when adding partner counts."""
    if (a & b).any() or not a.any():
        raise ValueError('invalid target')
    if b.any():
        pred, c, gain = C.condition(mean,cov,a,b,y[b],within)
        change = delta[a]-gain@delta[b]
    else:
        pred, c, change = mean[a], cov[np.ix_(a,a)], delta[a]
    result = C.measure(y[a],pred,c,change)
    chol = np.linalg.cholesky(c)
    whitened = solve_triangular(chol, change, lower=True)
    r = solve_triangular(chol, y[a]-pred, lower=True)
    energy = (whitened**2).sum(0)
    np.testing.assert_allclose(result['scores'], .5*(r@r-((r[:,None]-whitened)**2).sum(0)),
                               atol=1.e-7, rtol=1.e-7)
    result['energy'] = energy.tolist()
    return result


def prepare(model, image, masks, fields, *, block=False):
    """Neither target nor prospective donors are visible to the fit or variance proxy."""
    e,a,b = masks
    validate_masks(model.blur,e,a,b)
    k = e.reshape(image.shape)
    external = np.where(k,image,0.)
    x, peak, record = C.patch_prediction.fit(model,external,k,normalize_mask=True)
    if record['failed']:
        raise ValueError(('failed foreground',record))
    p,m,j = operators(model,x,peak)
    src = (p+m).tocsr()
    pred = src@x[13:]
    variance = model.f.sky**2+abs(pred)
    prior = precision(model.n,model.cfg['smooth_width'])
    held = a|b
    if block:
        from lenser import arc_block
        mean,cov,op,within = arc_block.predict(src,j,prior,e,held,external.ravel(),variance)
    else:
        full = sparse.hstack([src,j],format='csr')
        penalty = sparse.block_diag([prior,sparse.csr_matrix((j.shape[1],)*2)])
        within = C.predict(src,prior,e,held,external.ravel(),variance)[1]
        mean,cov,op = C.predict(full,penalty,e,held,external.ravel(),variance)
    d = C.templates(model,x,peak,fields)
    delta = d[held]-op@d[e]
    return dict(fit=record, peak=peak), (p,m,pred), (mean,cov,within,delta)


def direction(state, radius, a, b, spec, *, budget=None):
    record, (p,m,pred), _ = state
    ov, support, ts = overlaps(p,m,a,b,record['peak'])
    bright, r = pred[b], radius[b]
    high,low = match(ov,support,ts,bright,r,spec,budget=budget)
    ids = np.flatnonzero(b)
    log = dict(target_support=ts, n=len(high), pool=len(ids))
    for key, ix in [('high',high),('low',low)]:
        log[key] = dict(ids=ids[ix].tolist(), overlap=ov[ix].tolist(),
                        support=support[ix].tolist(), predicted=bright[ix].tolist(),
                        radius=r[ix].tolist())
    return log


def evaluate(state, image, radius, a, b, spec):
    log = direction(state,radius,a,b,spec)
    held = a|b
    h = np.flatnonzero(held)
    selections = dict(context=np.zeros(len(h),dtype=bool), all=b[held],
                      high=np.isin(h,log['high']['ids']), low=np.isin(h,log['low']['ids']))
    arms = {k:score(*state[2],image.ravel()[held],a[held],q) for k,q in selections.items()}
    return dict(selection=log, arms=arms)


def average(records, arm):
    """One score per candidate before maximizing over position and mass."""
    if not records or any(len(f['directions']) != 2 for f in records):
        raise ValueError('missing sector direction')
    maps = np.asarray([d['arms'][arm]['scores'] for f in records for d in f['directions']])
    if maps.ndim != 2 or not np.isfinite(maps).all():
        raise ValueError('incomplete search')
    return maps.mean(axis=0)
