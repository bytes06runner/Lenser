"""Matched local projection diagnostics on fixed target and donor pixels."""
import numpy as np
from scipy.linalg import solve_triangular
from lenser.arc_context import predict, condition
from lenser.source_grid import hats, optics


def operator(f, n, size, step, u, v):
    if f.n<n or (f.n-n)%2:
        raise ValueError('incompatible crop')
    k = (f.n-n)//2
    ix = np.arange(f.n**2).reshape(f.n,f.n)[k:k+n,k:k+n].ravel()
    return optics(f)[ix]@hats(u,v,size,step)


def fitted_rays(f,x):
    radius = np.hypot(f.x,f.y)
    factor = 1.-x[2]*((radius/x[2])**(-x[11])-1.)/radius
    return f.x*factor-f.dx@x[:11], f.y*factor-f.dy@x[:11]


def residuals(source,prior,variance,masks,columns,*,full=None):
    """Frozen linear responses. Final columns may contain any number of probes."""
    e,left,right = masks
    held = left|right
    data = columns[:,0]
    within = predict(source,prior,e,held,data,variance)
    mu,cov,op = within if full is None else predict(*full,e,held,data,variance)
    changes = columns[held]-op@columns[e]
    for target,partner in [(left,right),(right,left)]:
        a,b = target[held],partner[held]
        pred,c,gain = condition(mu,cov,a,b,data[partner],within[1])
        r = changes[a]-gain@changes[b]
        np.testing.assert_allclose(r[:,0],data[target]-pred,atol=1.e-6,rtol=1.e-7)
        yield r,c


def summarize(raw,common,actual):
    """Use identical reference whitening and candidate contrast across arms."""
    r,c = raw
    z = solve_triangular(np.linalg.cholesky(common), r,lower=True)
    v = solve_triangular(np.linalg.cholesky(c), r,lower=True)
    return dict(mismatch=float(z[:,0]@z[:,0]/len(z)), energy=float(z[:,1]@z[:,1]),
                adjusted_energy=float(v[:,1]@v[:,1]), gap=float(actual@z[:,0]),
                signal_gap=float(actual@z[:,1]), noise_gap=float(actual@z[:,2]))
