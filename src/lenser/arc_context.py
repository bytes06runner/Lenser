"""D-277. Local predictive experiment with fixed, optically separated folds."""
import numpy as np
from scipy import sparse
from scipy.linalg import cho_solve, solve_triangular
from scipy.sparse.linalg import splu

from lenser import patch_prediction
from lenser.arc_prediction import precision, operators, coverage
from lenser.positive_refit import _sample


def folds(model, annulus):
    """Opposite rectangles in detector coordinates, independent of image and fit."""
    f = model.f
    def pixel(z):
        return z.reshape(f.n, f.sampling, f.n, f.sampling).mean((1,3)).ravel()
    x, y = pixel(f.x), pixel(f.y)
    lo, hi = annulus
    half_width = (hi-lo)/2
    for a,b in [(x,y),(y,x)]:
        regions = [(a*s>=lo)&(a*s<=hi)&(abs(b)<=half_width) for s in (1,-1)]
        supports = [model.blur[r].sum(0).A1>0 for r in regions]
        exterior = model.blur@(supports[0]|supports[1]).astype(float)==0
        if (not all(z.any() for z in [exterior,*regions]) or
                (supports[0]&supports[1]).any()):
            raise ValueError('invalid detector folds')
        yield exterior, *regions


def predict(design, prior, training, target, data, var):
    """Integrate signed source coefficients and optional lens increments jointly.

    Return mean, noisy covariance, and the linear propagation of training
    perturbations to the target. The fit at which the design is built is frozen.
    """
    if np.any(training&target) or not (var[training|target]>0).all():
        raise ValueError('overlap or invalid noise model')
    e = design[training]
    p = design[target]
    wt = 1/var[training]
    k = (prior + e.T@sparse.diags(wt)@e).tocsc()
    rhs = p.T.toarray()
    z = splu(k, permc_spec='MMD_AT_PLUS_A').solve(rhs)
    if not np.isfinite(z).all() or np.linalg.norm(k@z-rhs)>1.e-7*np.linalg.norm(rhs):
        raise ValueError('unstable conditional solve')
    uncertainty = p@z
    if not np.allclose(uncertainty, uncertainty.T, atol=1.e-5, rtol=1.e-7):
        # Lens and light coefficients can have very different scales.
        # Solve the same equations in unit-diagonal coordinates, then
        # verify in the original units before any symmetrization.
        diag = k.diagonal()
        if not np.isfinite(diag).all() or np.any(diag<=0):
            raise ValueError('invalid precision diagonal')
        scale = sparse.diags(1/np.sqrt(diag),format='csc')
        solver = splu((scale@k@scale).tocsc(), permc_spec='MMD_AT_PLUS_A')
        z = scale@solver.solve(scale@rhs)
        if not np.isfinite(z).all() or np.linalg.norm(k@z-rhs)>1.e-7*np.linalg.norm(rhs):
            raise ValueError('unstable scaled conditional solve')
        uncertainty = p@z
    transfer = (e@z).T*wt
    np.testing.assert_allclose(uncertainty, uncertainty.T, atol=1.e-5, rtol=1.e-7)
    cov = np.diag(var[target]) + .5*(uncertainty + uncertainty.T)
    np.linalg.cholesky(cov)
    return transfer@data[training], cov, transfer


def disrupt(predicted):
    """Roll within equal-count bands of predicted light. No target or donor observations."""
    order = np.argsort(predicted,kind='stable')
    n = len(order)
    if n < 4:
        raise ValueError('insufficient donor')
    perm = np.empty_like(order)
    for band in np.array_split(order, int(np.sqrt(n))):
        perm[band] = np.roll(band,len(band)//2)
    return perm


def condition(mean, cov, a, b, observed_b, within=None):
    """Scores and changes use the identical conditional map."""
    # In the cut arm the donor updates the source at each lens value.
    # Integrate over the unchanged context lens distribution afterwards.
    v = cov if within is None else within
    k = np.linalg.cholesky(v[np.ix_(b,b)])
    gain = cho_solve((k,True),v[np.ix_(b,a)]).T
    pred = mean[a]+gain@(observed_b-mean[b])
    cross = gain@cov[np.ix_(b,a)]
    c = cov[np.ix_(a,a)] - cross - cross.T + gain@cov[np.ix_(b,b)]@gain.T
    return pred, .5*(c+c.T), gain


def measure(y, pred, cov, change=None):
    l = np.linalg.cholesky(cov)
    r = solve_triangular(l, y-pred,lower=True)
    mse = float(r@r/len(y))
    out = dict(mse=mse, loss=mse/2+float(np.log(l.diagonal()).mean()),
               rmse=float(np.sqrt(np.mean((y-pred)**2))),
               variance=float(np.trace(cov)/len(y)))
    if change is not None:
        t = solve_triangular(l,change,lower=True)
        out['scores'] = (r@t-.5*np.sum(t*t,axis=0)).tolist()
    return out


def templates(model, x, peak, fields):
    """Finite change at every candidate using only the context fit."""
    u,v,_,_ = model.rays(x,np.zeros_like(model.fields[0]))
    z = x[13:]
    def sample(a,b):
        return _sample(a,b,model.n,model.step,z,z,False)
    base = sample(u,v)
    t = np.stack([sample(u-a,v-b)-base for a,b in fields])
    return model.blur@(peak*t.T)


def experiment(posterior, y, masks, patterns=None, control=False, within=None):
    outside, left, right = masks
    held = left|right
    mean,cov,transfer = posterior
    if patterns is not None:
        delta = patterns[held]-transfer@patterns[outside]
    out = []
    for target,partner in [(left,right),(right,left)]:
        a,b = target[held], partner[held]
        donor = y[partner]
        pred,c,gain = condition(mean,cov,a,b,donor,within)
        result = dict(
            context=measure(y[target],mean[a],cov[np.ix_(a,a)],
                            None if patterns is None else delta[a]),
            matched=measure(y[target],pred,c,
                            None if patterns is None else delta[a]-gain@delta[b]))
        if control:
            ix = disrupt(mean[b])
            # The entire conditional donor residual is relabelled in predicted
            # noise units, preserving the predicted light at every donor pixel.
            s = np.linalg.cholesky(cov[np.ix_(b,b)])
            scaled = solve_triangular(s,donor-mean[b],lower=True)
            alternative = mean[a]+gain@(s@scaled[ix])
            # Apply the same disruption to the proposed donor perturbation.
            change = None
            if patterns is not None:
                white = solve_triangular(s,delta[b],lower=True)
                change = delta[a]-gain@(s@white[ix])
            result['scrambled'] = measure(y[target], alternative,c,change)
            gap = abs(mean[b][ix]-mean[b])/np.sqrt(cov.diagonal()[b])
            result['brightness_gap'] = float(np.mean(gap))
        out.append(result)
    return out


def infer(model, image, masks, fields):
    """Only the context informs the nonlinear expansion point and shot model."""
    f = model.f
    outside,left,right = masks
    keep = outside.reshape(f.n,f.n)
    x,peak,record = patch_prediction.fit(model,np.where(keep,image,0.),keep,normalize_mask=True)
    if record['failed']:
        return dict(fit=record)
    plus,minus,lens = operators(model,x,peak)
    source = (plus+minus).tocsr()
    y = image.ravel()
    pred = source@x[13:]
    var = f.sky**2+abs(pred)
    prior = precision(model.n, model.cfg['smooth_width'])
    joint = sparse.hstack([source,lens],format='csr')
    penalty = sparse.block_diag([prior,sparse.csr_matrix((lens.shape[1],)*2)])
    patterns = templates(model,x,peak,fields)
    fixed = predict(source,prior,outside,left|right,y,var)
    full = predict(joint,penalty,outside,left|right,y,var)
    return dict(fit=record, variance_proxy=var.tolist(), peak=float(peak), theta=float(x[2]),
                overlap=[coverage(plus,minus,a,b) for a,b in [(left,right),(right,left)]],
                fixed=experiment(fixed,y,masks,patterns),
                joint=experiment(full,y,masks,patterns),
                cut=experiment(full,y,masks,patterns,control=True,within=fixed[1]))
