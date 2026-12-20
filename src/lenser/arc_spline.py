"""Positive cardinal spline source fits for masked finite deflections."""
import numpy as np
from scipy import sparse
from scipy.ndimage import map_coordinates

from lenser.bounded_profile import solve, refine_light
from lenser.source_grid import hats


def basis(u,v,n,step,order):
    if order==1:
        return hats(u,v,n,step)
    if order!=3 or n<3 or n%2!=1 or step<=0 or u.shape!=v.shape or u.ndim!=1:
        raise ValueError('invalid spline grid')
    def axis(a):
        x = a/step+n//2
        knots = np.floor(x).astype(int)[:,None]+np.arange(-1,3)
        d = np.abs(x[:,None]-knots)
        w = np.where(d<=1,(4-6*d*d+3*d**3)/6,np.maximum(2-d,0.)**3/6)
        return knots,w
    i,p = axis(u)
    j,q = axis(v)
    a,b = i[:,None,:],j[:,:,None]
    keep = (a>=0)&(a<n)&(b>=0)&(b<n)
    row = np.nonzero(keep)[0]
    return sparse.csr_matrix(((q[:,:,None]*p[:,None,:])[keep],(row,(b*n+a)[keep])),
                             shape=(u.size,n*n))


def sample(u,v,coeff,n,step,order):
    # Coefficients already represent basis weights, not interpolation samples.
    return map_coordinates(coeff.reshape(n,n),[v/step+n//2,u/step+n//2],
                           order=order,prefilter=False,mode='grid-constant',cval=0.)


def refit(design,gradient,keep,data,var,peak,limit):
    """Only exterior rows enter the constrained least squares problem."""
    if keep.dtype!=bool or not keep.any() or peak<=0:
        raise ValueError('invalid exterior')
    weight = 1/np.sqrt(var[keep])
    matrix = sparse.vstack((sparse.diags(peak*weight)@design[keep],gradient),format='csr')
    rhs = np.r_[weight*data[keep],np.zeros(gradient.shape[0])]
    size = matrix.shape[1]
    x,cost,gap,nit = solve(matrix,rhs[:,None],np.zeros(size),np.full(size,np.inf),limit)
    steps = nit[0]
    for _ in range(2):
        if gap[0]<=1e-7*max(1.,cost[0]):
            break
        x,cost,gap,nit = refine_light(matrix,rhs,x,limit)
        steps += nit[0]
    if gap[0]>1e-7*max(1.,cost[0]) or np.any(x<0):
        raise ValueError('imprecise brightness fit')
    return peak*x[:,0], dict(loss=float(cost[0]),gap=float(gap[0]),steps=int(steps))


def templates(model,x,peak,keep,data,var,fields,gradient,order):
    u,v,*_ = model.rays(x,np.zeros_like(model.fields[0]))
    n,step = model.n,model.step
    op = basis(u,v,n,step,order)
    coeff,record = refit(model.blur@op,gradient,keep,data,var,peak,model.cfg['initial_steps'])
    base = sample(u,v,coeff,n,step,order)
    np.testing.assert_allclose(base,op@coeff,rtol=1e-8,atol=1e-7)
    out = np.column_stack([sample(u-a,v-b,coeff,n,step,order)-base for a,b in fields])
    a,b = fields[0]
    np.testing.assert_allclose(out[:,0],basis(u-a,v-b,n,step,order)@coeff-base,
                               rtol=1e-8,atol=1e-7)
    return model.blur@out,record
