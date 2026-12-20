"""Fixed-direction checks on conditional predictions at selected disks."""
import numpy as np
from scipy.linalg import solve_triangular
from lenser import arc_context as C


def residual(op,cov,within,exterior,target,donor,columns):
    """First column is data. Next three are smooth, injection and noise."""
    if (np.any(exterior & (target | donor)) or np.any(target & donor)
            or not target.any() or not exterior.any() or columns.shape[1] < 5):
        raise ValueError('invalid masks or columns')
    held = target | donor
    a,b = target[held],donor[held]
    mu = op@columns[exterior,0]
    change = columns[held]-op@columns[exterior]
    if donor.any():
        pred,c,gain = C.condition(mu,cov,a,b,columns[donor,0],within)
        out = change[a]-gain@change[b]
    else:
        pred,c,out = mu,cov,change
    np.testing.assert_allclose(out[:,0],columns[target,0]-pred,rtol=1.e-7,atol=1.e-6)
    np.testing.assert_allclose(out[:,0],out[:,1:4].sum(1),rtol=1.e-7,atol=1.e-6)
    return out,c


def components(res,anchor):
    """Same reference covariance and transferred template for every intervention."""
    ref,cov = anchor
    chol = np.linalg.cholesky(cov)
    v = solve_triangular(chol,res[:,:4],lower=True)
    t = solve_triangular(chol,ref[:,4:],lower=True)
    terms = (v[:,1:].T@t)
    energy = (t*t).sum(0)
    score = terms.sum(0)-.5*energy
    np.testing.assert_allclose(score,.5*(v[:,0]@v[:,0]-((v[:,0,None]-t)**2).sum(0)),
                               atol=1.e-7,rtol=1.e-7)
    return dict(smooth=terms[0].tolist(),signal=terms[1].tolist(),noise=terms[2].tolist(),
                cost=(-.5*energy).tolist(),score=score.tolist(),
                mismatch=float(np.mean(v[:,1]**2)),signal_energy=float(v[:,2]@v[:,2]))


def coefficients(anchor,op,cov,within,e,a,d):
    """Linear coefficient of each observed pixel for a fixed template."""
    held = a|d
    ref,scale = anchor
    t = np.linalg.solve(scale,ref[:,4:])
    weight = np.zeros((len(e),t.shape[1]))
    weight[a] = t
    if d.any():
        left,right = a[held],d[held]
        weight[d] = -np.linalg.solve(within[np.ix_(right,right)],within[np.ix_(right,left)]@t)
    weight[e] = -op.T@weight[held]
    return weight
