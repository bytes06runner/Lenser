"""Joint no-halo and spatial likelihood on one exposure's template maps."""
import numpy as np
from scipy.special import logsumexp,softmax
from scipy.optimize import minimize
from lenser.arc_null import scores


def features(f):
    terms = f['terms']
    maps = scores(terms,f['rms'])
    h,b,v,u = [np.asarray(terms[k]) for k in ('energy','bias','variance','robust')]
    # Compress long nuisance tails without estimating any test distribution.
    return np.column_stack([np.arcsinh(maps[k]) for k in ('joint','direction','centered','guarded')]+
                           [np.log(h),np.log(v/h),np.log(u/v),np.arcsinh(b/np.sqrt(u)),
                            np.full_like(h,np.log(f['rms']))])


def objective(beta,x,labels):
    # Unit normal priors on standardized slopes. The intercept is unpenalized.
    s = x@beta[1:]+beta[0]-np.log(x.shape[1])
    logits = np.column_stack([np.zeros(len(x)),s])
    loss = (logsumexp(logits,axis=1)-logits[np.arange(len(x)),labels]).sum()
    delta = softmax(logits,axis=1)
    delta[np.arange(len(x)),labels]-=1.
    grad = np.einsum('ij,ijk->k',delta[:,1:],x)
    return loss+.5*beta[1:]@beta[1:],np.r_[delta[:,1:].sum(),grad+beta[1:]]


def train(pairs,positions,grid):
    if (pairs.ndim!=4 or pairs.shape[1:3]!=(2,len(grid)) or positions.shape!=(len(pairs),2)
            or grid.shape!=(len(grid),2) or not np.isfinite(pairs).all()
            or not np.isfinite(positions).all() or not np.isfinite(grid).all()):
        raise ValueError('invalid paired maps')
    distances = np.linalg.norm(positions[:,None]-grid,axis=-1)
    labels = np.column_stack([np.zeros(len(pairs),int),1+distances.argmin(1)]).ravel()
    x = pairs.reshape(-1,*pairs.shape[2:])
    mu,sd = x.mean((0,1)),x.std((0,1))
    if not np.all(sd>0):
        raise ValueError('constant feature')
    result = minimize(objective,np.zeros(len(mu)+1),args=((x-mu)/sd,labels),jac=True,
                      method='L-BFGS-B',options=dict(ftol=1.e-14,gtol=1.e-8,maxiter=500))
    err = np.linalg.norm(result.jac,np.inf)
    if not result.success or not np.isfinite(result.fun) or not err<1.e-4:
        raise ValueError('unconverged spatial fit')
    return dict(mean=mu.tolist(),scale=sd.tolist(),beta=result.x.tolist(),
                objective=float(result.fun),gradient=float(err))


def apply(model,x):
    """Return log odds per template versus the single no-halo option."""
    beta = np.asarray(model['beta'])
    logits = ((x-model['mean'])/model['scale'])@beta[1:]+beta[0]-np.log(x.shape[-2])
    if not np.isfinite(logits).all():
        raise ValueError('nonfinite odds')
    return logits
