"""Local contrast from the exterior and the conditional target under a lens mixture."""
import numpy as np
from lenser.arc_overlap import transform


def image_products(values):
    """Take only the observed exposure, two templates and lens mode."""
    keep = [0,4,5,6]
    return tuple(np.array([[values[name][i][j] for j in keep] for i in keep])
                 for name in ('exterior','target'))


def quadratic(g):
    """Half the residual cost for the null, large and small trial."""
    return np.r_[.5*g[0,0], .5*g[0,0]-g[0,1:3]+.5*np.diag(g)[1:3]]


def integrated(g):
    """Relative log normalizer of the unit Gaussian lens term vs no term."""
    s = 1./(1.+g[-1,-1])
    dot = g[0,-1]-np.r_[0.,g[1:3,-1]]
    return .5*(np.log(s)+s*dot**2)


def contrast(cost):
    return cost[0]-cost[1:]


def score(ext, target, n, logdet):
    for mat in (ext,target):
        if (mat.shape!=(4,4) or not np.isfinite(mat).all()
                or not np.allclose(mat,mat.T) or np.linalg.eigvalsh(mat).min() < -1.e-7):
            raise ValueError('invalid image products')
    if n<=0 or not np.isfinite(logdet):
        raise ValueError('invalid target dimensions')
    # The same rank-one amplitude affects the exterior and target.
    exterior = quadratic(ext)
    base = quadratic(target) + .5*logdet
    exterior_gain = integrated(ext)
    lens_ext = exterior-exterior_gain
    s = 1./(1.+ext[-1,-1])
    _,updated,ld = transform(ext,target,s)
    lens = quadratic(updated)+.5*(logdet+ld)
    # Confirm sequential elimination against one joint quadratic.
    np.testing.assert_allclose(exterior+base-integrated(ext+target),lens_ext+lens,
                               rtol=1.e-10,atol=1.e-8)
    mixture_ext = exterior-np.logaddexp(0.,exterior_gain)+np.log(2.)
    mixture = -np.logaddexp(-exterior-base,-lens_ext-lens)+np.log(2.)
    conditional = mixture-mixture_ext
    np.testing.assert_allclose(contrast(conditional)+contrast(mixture_ext),contrast(mixture),
                               atol=1.e-9)
    costs = dict(base=base,lens=lens,conditional=conditional,
                 exterior=mixture_ext,joint_base=exterior+base,
                 joint_lens=lens_ext+lens,joint=mixture)
    return dict(scores={k:contrast(v).tolist() for k,v in costs.items()},
                loss=dict(base=float(base[0]/n), lens=float(lens[0]/n), mixture=float(conditional[0]/n)),
                exterior_lens_weight=np.exp(-np.logaddexp(0.,-exterior_gain)).tolist())
