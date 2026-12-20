"""D-320. Inner products after eliminating exterior light and lens modes."""
import numpy as np
from scipy import sparse
from scipy.linalg import solve_triangular
from scipy.sparse.linalg import splu
from lenser import arc_fixed as F


def exterior(design, prior, var, columns):
    """Bilinear form of the penalized exterior residual, including penalty cost."""
    wt = 1./var
    normal = (design.T@sparse.diags(wt)@design+prior).tocsc()
    rhs = design.T@(columns*wt[:,None])
    fit = splu(normal,permc_spec='MMD_AT_PLUS_A').solve(rhs)
    res = columns-design@fit
    if np.any(np.linalg.norm(normal@fit-rhs,axis=0) > 1.e-6+1.e-7*np.linalg.norm(rhs,axis=0)):
        raise ValueError('unstable exterior projection')
    gram = res.T@(res*wt[:,None]) + fit.T@(prior@fit)
    np.testing.assert_allclose(gram,columns.T@(res*wt[:,None]),rtol=1.e-6,atol=1.e-6)
    return .5*(gram+gram.T)


def products(src, jac, prior, extra, masks, data, var):
    e,a,d = masks
    held = a|d
    within = F.C.predict(src,prior,e,held,data[:,0],var)[1]
    design = sparse.hstack([src,jac],format='csr')
    reg = sparse.block_diag([prior,sparse.csr_matrix((jac.shape[1],)*2)],format='csc')
    _,cov,op = F.C.predict(design,reg,e,held,data[:,0],var)
    cols = np.column_stack([data,extra])
    out,c = F.residual(op,cov,within,e,a,d,cols)
    l = np.linalg.cholesky(c)
    white = solve_triangular(l,out,lower=True)
    ext = exterior(design[e],reg,var[e],cols[e])
    return dict(exterior=ext.tolist(), target=(white.T@white).tolist(),
                n=len(l), logdet=float(2*np.log(l.diagonal()).sum()))


def transform(ext, target, variance):
    """Apply exterior transfer first, then its predictive variance update.

    The last column is the new lens mode. All other columns are probes.
    """
    if not np.isfinite(variance) or variance < 0:
        raise ValueError('invalid amplitude variance')
    h = variance*ext[-1,:-1]
    transform = np.vstack([np.eye(len(h)), -h])
    transferred = transform.T@target@transform
    q = transform.T@target[:,-1]
    weight = 1.+variance*target[-1,-1]
    return transferred, transferred-variance/weight*np.outer(q,q), np.log(weight)


def cosine(gram, i, j):
    if gram[i,i] == 0 or gram[j,j] == 0:
        return None
    c = gram[i,j]/np.sqrt(gram[i,i]*gram[j,j])
    if not abs(c)<=1.+1.e-8:
        raise ValueError('invalid inner product')
    return float(c)


def verify(z, reference, losses):
    ext, target = (np.asarray(z[k]) for k in ('exterior','target'))
    for mat in (ext,target):
        if mat.shape!=(7,7) or not np.isfinite(mat).all() or np.linalg.eigvalsh(mat).min() < -1.e-7:
            raise ValueError('invalid products')
        np.testing.assert_allclose(mat,mat.T,atol=1.e-8)
        np.testing.assert_allclose(mat[0],mat[1:4].sum(0),rtol=1.e-7,atol=1.e-7)
    scale = 1./(1.+ext[-1,-1])
    np.testing.assert_allclose([scale,scale*ext[-1,0]],[reference['variance'],reference['mean']],
                               rtol=1.e-7,atol=1.e-7)
    _,after,ld = transform(ext,target,scale)
    for name,g,increment,loss in zip(('before','after'),(target[:-1,:-1],after),(0.,ld),losses,strict=True):
        old = reference[name]
        cost = -.5*np.diag(g)[4:]
        values = dict(cost=cost,score=g[0,4:]+cost,smooth=g[1,4:],signal=g[2,4:],
                      noise=g[3,4:],signal_energy=g[2,2],mismatch=g[1,1]/z['n'])
        for k,v in values.items():
            np.testing.assert_allclose(v,old[k],atol=1.e-7,rtol=1.e-7)
        np.testing.assert_allclose((g[0,0]+z['logdet']+increment)/(2*z['n']),loss,atol=1.e-7,rtol=1.e-7)
