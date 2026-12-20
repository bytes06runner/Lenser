"""Predict held-region reconstruction bias from disjoint windows on one image."""
import numpy as np
from scipy import sparse
from scipy.linalg import cho_solve, solve_triangular
from scipy.ndimage import gaussian_filter
from lenser import arc_context as C, arc_partner as P


def layout(model,position,widths,axes):
    e,a,b = P.aperture(model,position,widths,axes)
    f = model.f
    def center(z):
        return z.reshape(f.n,f.sampling,f.n,f.sampling).mean(axis=(1,3)).ravel()
    theta = np.arctan2(center(f.y),center(f.x))-np.arctan2(position[1],position[0])
    lo,hi = model.cfg['annulus_arcsec']
    ring = e & (np.abs(f.radius.ravel()-(lo+hi)/2)<=(hi-lo)/4)
    sectors = [ring & (np.cos(theta-phase)>=np.cos(np.pi/(4*axes)))
               for phase in np.arange(1,8,2)*np.pi/4]
    union = np.any(sectors,axis=0)
    footprint = model.blur[union].sum(axis=0).A1>0
    keep = e & (model.blur@footprint.astype(float)==0.)
    seen = np.zeros(model.blur.shape[1],bool)
    for mask in [a,b,*sectors,keep]:
        support = model.blur[mask].sum(axis=0).A1>0
        if not mask.any() or not support.any() or np.any(seen & support):
            raise ValueError('empty region or shared optical support')
        seen |= support
    return keep,sectors,int(e.sum())


def fit(model,image,keep,sectors):
    """No reserved counts are used for the common reconstruction."""
    k = keep.reshape(image.shape)
    exterior = np.where(k,image,0.)
    x,peak,info = C.patch_prediction.fit(model,exterior,k,normalize_mask=True)
    if info['failed']:
        raise ValueError(('exterior fit failed',info))
    return around(model,exterior,keep,sectors,x,peak,info)


def around(model,exterior,keep,sectors,x,peak,info,variance=None):
    """Build the linear predictive layer at a supplied nonlinear reconstruction."""
    pos,neg,lens = C.operators(model,x,peak)
    src = (pos+neg).tocsr()
    light = x[13:].reshape(model.n,model.n)
    low = gaussian_filter(light,sigma=1.,mode='reflect').ravel()
    basis = src@np.column_stack([low,x[13:]-low])
    mean = src@x[13:]
    np.testing.assert_allclose(mean,basis.sum(1),atol=1.e-7)
    prior = C.precision(model.n,model.cfg['smooth_width'])
    full = sparse.hstack([src,lens],format='csr')
    penalty = sparse.block_diag([prior,sparse.csc_matrix((lens.shape[1],)*2)])
    held = np.any(sectors,axis=0)
    if variance is None:
        variance = model.f.sky**2+abs(mean)
    pred,cov,op = C.predict(full,penalty,keep,held,exterior.ravel(),variance)
    features = basis[held]-op@basis[keep]
    np.testing.assert_allclose(features.sum(1),mean[held]-op@mean[keep],atol=1.e-6,rtol=1.e-7)
    return info,pred,cov,op,features


def learn(features,cov,residual,valid):
    """Return predictions and their derivatives w.r.t. training residuals."""
    train = ~valid
    if (valid.dtype!=bool or not valid.any() or not train.any()
            or not np.isfinite(residual[train]).all()):
        raise ValueError('invalid training data')
    f = features[train]
    invf = cho_solve((np.linalg.cholesky(cov[np.ix_(train,train)]),True),f)
    weights = np.linalg.solve(np.eye(f.shape[1])+f.T@invf,invf.T)
    coeff = 1.+weights@(residual[train]-f.sum(1))
    return features[valid]@coeff,features[valid]@weights,coeff


def white(cov,values):
    return solve_triangular(np.linalg.cholesky(cov),values,lower=True)


def evaluate(model,image,truth,position,widths,axes):
    keep,sectors,available = layout(model,position,widths,axes)
    state = fit(model,image,keep,sectors)
    return assess(state,image,truth,keep,sectors,available)


def assess(state,image,truth,keep,sectors,available):
    info,pred,cov,op,basis = state
    held = np.any(sectors,axis=0)
    observed = image.ravel()[held]-pred
    # Finish every prediction before accessing simulated means.
    folds = []
    for region in sectors:
        valid = region[held]
        correction,gain,coeff = learn(basis,cov,observed,valid)
        folds.append((valid,correction,gain,coeff))
    mu,signal = truth.T
    errors = np.column_stack([observed,mu[held]-pred,mu[held]-op@mu[keep]])
    direct = signal[held]-op@signal[keep]
    results = []
    for q,adjust,gain,coeff in folds:
        c = cov[np.ix_(q,q)]
        ref = basis[q].sum(1)
        raw = white(c,errors[q])
        stats = {}
        for name,p in [('none',np.zeros_like(adjust)),('self',ref),('learned',adjust)]:
            bias = white(c,p)
            diff = raw-bias[:,None]
            stats[name] = dict(mse=np.mean(diff**2,axis=0).tolist(),
                               alignment=np.mean(raw*bias[:,None],axis=0).tolist(),
                               power=float(np.mean(bias*bias)))
        # Keep the original metric for the prediction screen. No score update.
        projected = np.column_stack([direct[q],direct[q]-gain@direct[~q]])
        sig = white(c,projected)
        results.append(dict(count=int(q.sum()),coeff=coeff.tolist(),stats=stats,
                            signal_gram=(sig.T@sig).tolist(),
                            held=np.flatnonzero(held)[q].tolist(),
                            residual=np.column_stack([observed[q],observed[q]-ref,observed[q]-adjust]).tolist(),
                            direct=projected[:,0].tolist()))
    return dict(fit=info,available=available,kept=int(keep.sum()),folds=results)
