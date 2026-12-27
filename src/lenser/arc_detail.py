"""Reciprocal prediction of isolated views from a common exterior fit."""
import numpy as np
from scipy.linalg import block_diag, cho_factor, cho_solve, solve_triangular
from scipy.spatial.distance import cdist

from lenser import arc_partner, source_grid

MODES = ('Native', 'Unshared', 'Shared')


def layout(model, exterior, hidden, cfg):
    f, blur = model.f, model.blur
    lo, hi = model.cfg['annulus_arcsec']
    width = model.cfg['detector_step_arcsec']*cfg['strip_half_width_detector_steps']
    def pixel(x):
        return x.reshape(f.n,f.sampling,f.n,f.sampling).mean((1,3)).ravel()
    x,y = pixel(f.x),pixel(f.y)
    r = np.hypot(x,y)
    ring = (r>=lo)&(r<=hi)&exterior
    best = (0,0)
    for i,angle in enumerate(np.linspace(0,np.pi,model.cfg['angle_samples'],endpoint=False)):
        c,s = np.cos(angle),np.sin(angle)
        axis = c*f.x+s*f.y
        strip = ring & (abs(c*y-s*x)<=width)
        a = strip & ((blur@(axis<=0).astype(float))==0)
        b = strip & ((blur@(axis>=0).astype(float))==0)
        key = min(a.sum(),b.sum()),a.sum()+b.sum()
        if key>best and key[0]>0:
            best,chosen = key,(i,a,b)
    if not best[0]:
        raise ValueError('no reciprocal views')
    i,a,b = chosen
    reserved = blur[a|b].sum(axis=0).A1>0
    keep = exterior & ((blur@reserved.astype(float))==0)
    arc_partner.validate_masks(blur,keep,a,b)
    if (blur[hidden].sum(axis=0).A1[blur[exterior].sum(axis=0).A1>0]>0).any():
        raise ValueError('exterior overlaps hidden optics')
    return keep,a,b,i


def kernel_factor(uv,blur,length,rms,spacing,cut):
    """Whiten Gaussian process values at deterministic source landmarks."""
    if (length<=0 or spacing<=0 or rms<0 or not 0<cut<1 or
            not np.isfinite(uv).all() or (blur.sum(axis=1).A1<=0).any()):
        raise ValueError('invalid source geometry')
    centers = (blur@uv)/blur.sum(axis=1).A
    dist = np.linalg.norm(centers-centers.mean(axis=0),axis=1)
    ids = []
    while not ids or dist.max()>length*spacing:
        idx = int(dist.argmax())
        d = np.linalg.norm(centers-centers[idx],axis=1)
        dist = np.minimum(dist,d) if ids else d
        ids.append(idx)
    knots = centers[ids]
    def kernel(z):
        return np.exp(-.5*cdist(z,knots,'sqeuclidean')/length**2)
    lam,v = np.linalg.eigh(kernel(knots))
    use = lam>cut*lam.max()
    return rms*(blur@kernel(uv))@(v[:,use]/np.sqrt(lam[use]))


def features(model,u,v,indices,n,cfg):
    op = model.blur[indices]
    used = np.unique(op.indices)
    op = op[:,used]
    uv = np.column_stack([u[used],v[used]])
    length = model.step*cfg['length_source_steps']
    rms = model.f.sky*cfg['detail_rms_sky_units']
    order = np.argsort(indices)
    factor = kernel_factor(uv,op[order],length,rms,cfg['inducing_radius_lengths'],
                           cfg['kernel_relative_cut'])[np.argsort(order)]
    weights = op@source_grid.hats(*uv.T,model.n,model.step)
    # Keep lost mass outside the finite source grid out of the overlap.
    dense = weights.toarray()/op.sum(axis=1).A
    sums = dense.sum(axis=1)
    hits = .5*(sums[:n,None]+sums[None,n:]-cdist(dense[:n],dense[n:],'cityblock'))
    if hits.min() < -1.e-10 or hits.max()>1+1.e-10:
        raise ValueError('invalid overlap')
    return factor,hits


def conditional(k,residual):
    """Direct Gaussian conditioning. Donor rows precede prediction rows."""
    n = len(residual)
    c = cho_factor(k[:n,:n],lower=True)
    gain = cho_solve(c,k[:n,n:]).T
    return gain@residual, k[n:,n:]-gain@k[:n,n:]


def update(k,b,residual,shared):
    """Rank update in feature space, retaining the Native cross-covariance."""
    n = len(residual)
    base,post = conditional(k,residual)
    c = cho_factor(k[:n,:n],lower=True)
    z = cho_solve(c,b[:n])
    a = k[n:,:n]@z
    inv = cho_factor(np.eye(b.shape[1])+b[:n].T@z,lower=True)
    shift = (b[n:] if shared else 0.)-a
    mean = base+shift@cho_solve(inv,z.T@residual)
    var = post+shift@cho_solve(inv,shift.T)
    if not shared:
        var += b[n:]@b[n:].T
    return mean,var


def metrics(errors,cov):
    if not np.isfinite(errors).all() or not np.isfinite(cov).all() or not len(errors):
        raise ValueError('invalid validation data')
    np.testing.assert_allclose(cov,cov.T,atol=1.e-7,rtol=1.e-7)
    lower = np.linalg.cholesky(cov)
    q = solve_triangular(lower,errors,lower=True)
    logdet = 2*np.log(np.diag(lower)).sum()
    return [float(errors@errors/len(q)),
            float(.5*((q@q+logdet)/len(q)+np.log(2*np.pi)))]


def compare(k,b,n,residual):
    if (not 0<n<len(k) or residual.shape!=(len(k),) or k.shape!=(len(b),len(b))
            or not np.isfinite(b).all() or not np.isfinite(k).all()):
        raise ValueError('invalid support')
    np.testing.assert_allclose(k,k.T,rtol=1.e-7,atol=1.e-7)
    factors = [np.empty((len(k),0)),block_diag(b[:n],b[n:]),b]
    risks,df = {},{}
    for mode,l in zip(MODES,factors,strict=True):
        joint = k+l@l.T
        chol = cho_factor(joint,lower=True)
        df[mode] = float((l*cho_solve(chol,l)).sum()) if l.size else 0.
        mu,cov = conditional(joint,residual[:n])
        if l.size:
            check = update(k,b,residual[:n],mode=='Shared')
            for exact,fast in zip((mu,cov),check,strict=True):
                np.testing.assert_allclose(exact,fast,atol=1.e-6,rtol=1.e-7)
        risks[mode] = metrics(residual[n:]-mu,cov)
    return risks,df
