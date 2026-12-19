"""Expected localization utility under uniform area within each polar cell."""
import numpy as np
from scipy.special import logsumexp
from scipy.integrate import quad_vec


def weights(scan, actions, annulus, tolerance, precision):
    """Return action by label fractions, with cells clipped to injection support."""
    radii = np.asarray(scan['radii'],float)
    n = scan['angles']
    a,b = annulus
    if (not 0<a<b or n<3 or not 0<tolerance or not 0<precision<1 or
            len(radii)<2 or not np.all(np.diff(radii)>0) or radii[0]<=0 or
            actions.ndim!=2 or actions.shape[1]!=2 or not np.isfinite(actions).all()):
        raise ValueError('invalid polar support')
    # Rotate a single angular wedge to each label. Nearest ray is angularly
    # closest. On that ray, assign r*cos(theta) to the closest ring radius.
    angles = np.arange(n)*2*np.pi/n
    ax,ay = actions.T
    x = ax[:,None]*np.cos(angles)+ay[:,None]*np.sin(angles)
    y = ay[:,None]*np.cos(angles)-ax[:,None]*np.sin(angles)
    mids = (radii[1:]+radii[:-1])/2
    def areas(theta):
        edges = np.clip(np.r_[a,mids/np.cos(theta),b],a,b)
        lo,hi = edges[:-1],edges[1:]
        u = x*np.cos(theta)+y*np.sin(theta)
        v = y*np.cos(theta)-x*np.sin(theta)
        span = np.sqrt(np.maximum(0.,tolerance**2-v**2))
        left = np.maximum(lo[:,None],(u-span)[:,None,:])
        right = np.minimum(hi[:,None],(u+span)[:,None,:])
        intersection = np.where(right>left,(right**2-left**2)/2,0.)
        sector = np.broadcast_to((hi**2-lo**2)[:,None]/2,(1,len(lo),n))
        return np.concatenate((sector,intersection))
    area,error = quad_vec(areas,-np.pi/n,np.pi/n,epsabs=precision,epsrel=0.,norm='max')
    if not error<=precision or np.any(area[0]<=0):
        raise ValueError('incomplete quadrature or empty cell')
    np.testing.assert_allclose(area[0].sum(),np.pi*(b*b-a*a),rtol=1.e-9)
    out = (area[1:]/area[0]).reshape(len(actions),-1)
    if not np.all((out>=0)&(out<=1.+1.e-10)) or np.any(out.sum(axis=1)<=0):
        raise ValueError('invalid support')
    return out,area[0].ravel()


def decisions(logits, overlap):
    if not np.isfinite(logits).all() or logits.shape[-1]!=overlap.shape[1]:
        raise ValueError('invalid logits')
    # Mask zero intersections exactly. Rowwise shifts protect the exponential.
    prior = np.full_like(overlap,-np.inf,dtype=float)
    np.log(overlap,out=prior,where=overlap>0)
    local = logsumexp(logits[...,None,:]+prior,axis=-1)
    total = logsumexp(logits,axis=-1)
    if not np.isfinite(local).all() or np.any(local>total[...,None]+1.e-9):
        raise ValueError('invalid disk odds')
    return total,local.max(-1),local.argmax(-1)
