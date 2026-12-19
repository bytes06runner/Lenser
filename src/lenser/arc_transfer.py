"""Local response of regularized nonnegative light fits to finite halo templates."""
import numpy as np
from scipy.sparse.linalg import splu


def remaining(design, precision, light, changes, batch=64):
    """Return (I - A_F H_F^-1 A_F.T) changes in weighted pixel coordinates.

    Zero brightness nodes are held at their lower bound. Assumes stable
    active constraints, fixed mapping, fixed brightness scale and weights.
    """
    if (light.shape!=(design.shape[1],) or precision.shape!=(len(light),len(light))
            or changes.ndim!=2 or changes.shape[0]!=design.shape[0] or batch<1
            or not np.isfinite(light).all() or (light<0).any() or not np.isfinite(changes).all()):
        raise ValueError('invalid source response')
    free = light>0
    if not free.any():
        raise ValueError('empty source support')
    a = design.tocsc()[:,free]
    p = precision.tocsc()[free][:,free]
    h = (a.T@a+p).tocsc()
    fac = splu(h,permc_spec='MMD_AT_PLUS_A')
    q = np.empty_like(changes,dtype=float)
    for j in range(0,changes.shape[1],batch):
        s = slice(j,j+batch)
        t = changes[:,s]
        b = a.T@t
        x = fac.solve(b)
        if not np.all(np.linalg.norm(h@x-b,axis=0)<=1.e-7*np.maximum(1.,np.linalg.norm(b,axis=0))):
            raise ValueError('unstable transfer')
        q[:,s] = t-a@x
        energy = np.sum(q[:,s]**2,axis=0)
        np.testing.assert_allclose(energy+np.sum(x*(p@x),axis=0),
                                   np.sum(t*q[:,s],axis=0),rtol=1.e-7,atol=1.e-8)
        if not np.all(energy<=(1.+1.e-7)*np.sum(t*t,axis=0)+1.e-9):
            raise ValueError('noncontracting response')
    return q


def compare(residual,t,q):
    """Matched squared-error gains at fixed weights, without significance units."""
    if (q.shape!=t.shape or residual.shape!=(len(q),) or not np.isfinite(residual).all()
            or not np.isfinite(t).all() or not np.isfinite(q).all()):
        raise ValueError('invalid template')
    def gain(a):
        return residual@a - .5*np.sum(a*a,axis=0)
    return dict(raw=gain(t),transferred=gain(q))


def lens_columns(f,blur,x,light,n,step,w):
    """Local weighted change of fixed light under each smooth deflection parameter."""
    from lenser.arc_isolate import fitted_rays
    from lenser.source_grid import negative_gradient
    u,v = fitted_rays(f,x)
    gx,gy = negative_gradient(u,v,n,step,light)
    radius = np.hypot(f.x,f.y)
    log = np.log(radius/x[2])
    radial = (gx*f.x+gy*f.y)*np.exp(-x[11]*log)/radius
    j = gx[:,None]*f.dx+gy[:,None]*f.dy
    j[:,2] = radial*(1+x[11])
    return w[:,None]*(blur@np.column_stack([j,-x[2]*radial*log]))


def suppress(residual,templates,j):
    """Remove the same lens subspace from residual and candidate responses."""
    u,s,_ = np.linalg.svd(j,full_matrices=False)
    if not len(s) or not s[0]>0:
        raise ValueError('empty nuisance span')
    basis = u[:,s>np.finfo(float).eps*max(j.shape)*s[0]]
    def complement(a):
        z = a-basis@(basis.T@a)
        if np.linalg.norm(basis.T@z)>1.e-9*max(1.,np.linalg.norm(a)):
            raise ValueError('failed nuisance projection')
        return z
    r,t = complement(residual),complement(templates)
    return compare(r,t,t)['transferred'],basis.shape[1]
