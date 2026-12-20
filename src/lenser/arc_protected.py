"""Linear source conditioning with a protected template in donor space."""
import numpy as np
from scipy.linalg import solve_triangular


def gain(within, target, donor, template=None):
    """Best linear source update constrained by G @ template[donor] = 0."""
    if (target.dtype!=bool or donor.dtype!=bool or (target & donor).any()
            or not target.any() or within.shape!=(target.size,target.size)):
        raise ValueError('invalid masks')
    if not donor.any():
        return np.zeros((target.sum(),0))
    L = np.linalg.cholesky(within[np.ix_(donor,donor)])
    cross = solve_triangular(L,within[np.ix_(donor,target)],lower=True)
    if template is not None:
        t = solve_triangular(L,template[donor],lower=True)
        if np.any(t):
            u = t/np.max(np.abs(t))
            u /= np.linalg.norm(u)
            cross -= np.outer(u,u@cross)
    return solve_triangular(L.T,cross,lower=False).T


def propagate(cov,target,donor,g):
    """Marginal uncertainty of target minus G times donor, including lens uncertainty."""
    c = cov[np.ix_(target,target)]
    cross = g@cov[np.ix_(donor,target)]
    v = c-cross-cross.T+g@cov[np.ix_(donor,donor)]@g.T
    return (v+v.T)/2


def remove(values,target,donor,g):
    return values[target]-g@values[donor]
