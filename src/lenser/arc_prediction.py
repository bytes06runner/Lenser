"""Local uncertainty of a fixed exterior reconstruction projected onto hidden pixels."""
import numpy as np
from scipy import sparse
from scipy.linalg import solve_triangular
from scipy.sparse.linalg import splu
from scipy.ndimage import gaussian_filter

from lenser.source_grid import hats, negative_gradient


def precision(n, width):
    """Grid gradient penalty in exterior peak units, including its constant null."""
    if n < 2 or width <= 0:
        raise ValueError('invalid source prior')
    d = sparse.diags([-1., 1.], [0, 1], shape=(n-1, n), format='csr')
    return sparse.kronsum(d.T@d, d.T@d, format='csc') / width**2


def conditional(exterior, patch, prior, change):
    """Exterior design is noise-scaled. Patch design is in counts."""
    h = (exterior.T@exterior + prior).tocsc()
    # Solve for patch covariance and template leakage without a dense inverse.
    rhs = np.column_stack([patch.T.toarray(), exterior.T@change])
    x = splu(h, permc_spec='MMD_AT_PLUS_A').solve(rhs)
    if not np.isfinite(x).all() or np.linalg.norm(h@x-rhs) > 1.e-7*np.linalg.norm(rhs):
        raise ValueError('unstable exterior solve')
    z = patch@x
    cov = z[:, :-1]
    np.testing.assert_allclose(cov, cov.T, atol=1.e-6, rtol=1.e-7)
    return (cov+cov.T)*.5, z[:, -1]


def stats(residual, change, cov):
    """Keep the same predictive covariance for null and halo."""
    l = np.linalg.cholesky(cov)
    r, t = solve_triangular(l, np.column_stack([residual, change]), lower=True).T
    d = t@t
    if not d > 0:
        raise ValueError('empty direction')
    return dict(score=float(t@(r-.5*t)), z=float((t@r)/np.sqrt(d)), energy=float(d),
                mse=float(np.mean(r*r)), variance=float(np.trace(cov)/len(r)),
                loss=float(.5*np.mean(r*r)+np.log(np.diag(l)).mean()))


def parity(u, v, side):
    """Orientation from the fitted ray Jacobian on subpixels before blur."""
    uy, ux = np.gradient(u.reshape(side, side))
    vy, vx = np.gradient(v.reshape(side, side))
    return (ux*vy-uy*vx >= 0).ravel()


def operators(model, x, peak):
    f = model.f
    u, v, scale, log = model.rays(x, np.zeros_like(model.fields[0]))
    basis = hats(u, v, model.n, model.step)
    orient = parity(u, v, f.n*f.sampling)
    plus = (model.blur @ basis.multiply(orient[:,None])).tocsr()
    minus = (model.blur @ basis.multiply((~orient)[:,None])).tocsr()
    gx, gy = negative_gradient(u, v, model.n, model.step, x[13:])
    radial = (gx*f.x + gy*f.y)*scale
    j = gx[:,None]*model.dx + gy[:,None]*model.dy
    j[:,2] = radial*(1+x[11])
    lens = model.blur @ np.column_stack([j, -x[2]*radial*log])
    return plus*peak, minus*peak, sparse.csr_matrix(peak*lens)


def coverage(plus, minus, patch, exterior):
    """Fraction of patch ray weight also seen outside with reversed orientation."""
    total = plus[patch].sum()+minus[patch].sum()
    if not total > 0:
        raise ValueError('empty patch')
    def overlap(a, b):
        visible = np.asarray(b[exterior].sum(0)).ravel() > 0
        return a[patch][:, visible].sum()
    return float((overlap(plus, minus)+overlap(minus, plus))/total)


def predict(model, x, peak, patch, keep, data, predicted):
    base, halo = predicted
    variance = model.f.sky**2+np.maximum(base[patch.ravel()], 0.)
    # Exactly the D-240 exterior weights. Never estimate noise from the patch.
    support = gaussian_filter(keep.astype(float), 1.)[keep]
    mean = gaussian_filter(np.where(keep, data, 0.), 1.)[keep]/support
    w = 1./np.sqrt(model.f.sky**2+np.maximum(mean, 0.))
    p, e = patch.ravel(), keep.ravel()
    if (p&e).any():
        raise ValueError('leaking aperture')
    delta = halo-base
    r = data[patch]-base[p]
    plus, minus, lens = operators(model, x, peak)
    a = plus+minus
    np.testing.assert_allclose(a@x[13:], base, atol=1.e-7)
    prior = precision(model.n, model.cfg['smooth_width'])
    free = x[13:] > 1.e-9
    if not free.any():
        raise ValueError('empty fitted source')
    designs = dict(shared=(a, prior),
                   free=(a[:,free], prior[free][:,free]),
                   split=(sparse.hstack([plus, minus], format='csr'),
                          sparse.block_diag([prior, prior])),
                   joint=(sparse.hstack([a, lens], format='csr'),
                          sparse.block_diag([prior, sparse.csc_matrix((lens.shape[1],)*2)])))
    arms = {}
    def add(key, cov, change):
        l = np.linalg.cholesky(cov)
        arms[key] = dict(**stats(r, change, cov), change=change.tolist(),
                         chol=l[np.tril_indices(len(r))].tolist())
    noise = np.diag(variance)
    add('noise', noise, delta[p])
    for key, (design, penalty) in designs.items():
        uncertainty, leakage = conditional(sparse.diags(w)@design[e], design[p], penalty, w*delta[e])
        cov = noise+uncertainty
        add(key, cov, delta[p]-leakage)
        if key == 'shared':
            add('diagonal', np.diag(np.diag(cov)), delta[p]-leakage)
            add('fixed', cov, delta[p])
    return dict(coverage=coverage(plus, minus, p, e), arms=arms)
