"""Average over a fixed discrete physical location bank at one target disk."""
import numpy as np
from scipy.special import logsumexp
from scipy import sparse
from scipy.linalg import solve_triangular
from lenser import arc_context as C
from lenser import arc_evidence as E, arc_overlap as O


def centers(grid,site,radius):
    if (grid.ndim!=2 or grid.shape[1]!=2 or not np.isfinite(grid).all() or
            not 0<=site<len(grid) or not np.isfinite(radius) or radius<=0):
        raise ValueError('invalid bank')
    dist = np.linalg.norm(grid-grid[site],axis=1)
    if (dist==0).sum()!=1:
        raise ValueError('duplicate centre')
    tol = 32*np.finfo(float).eps*max(1.,np.abs(grid).max(),radius)
    return np.r_[site,np.flatnonzero((dist>0)&(dist<=radius+tol))]


def combine(scores):
    table = np.asarray(scores)
    if table.ndim!=2 or table.shape[1]!=2 or not len(table) or not np.isfinite(table).all():
        raise ValueError('invalid candidate scores')
    return (logsumexp(table,axis=0)-np.log(len(table))).tolist()


def evaluate(src,jac,prior,extra,masks,image,var,templates):
    # templates alternate large and small within each centre.
    if templates.ndim!=2 or templates.shape[1]%2 or not templates.shape[1]:
        raise ValueError('expected both masses')
    exterior,a,d = masks
    held = a|d
    design = sparse.hstack([src,jac],format='csr')
    reg = sparse.block_diag([prior,sparse.csr_matrix((jac.shape[1],)*2)],format='csc')
    mean,cov,op = C.predict(design,reg,exterior,held,image,var)
    cols = np.column_stack([image,templates,extra])
    e = O.exterior(design[exterior],reg,var[exterior],cols[exterior])
    residual = cols[held]-op@cols[exterior]
    if d.any():
        within = C.predict(src,prior,exterior,held,image,var)[1]
        mean,cov,gain = C.condition(mean,cov,a[held],d[held],image[d],within)
        residual = residual[a[held]]-gain@residual[d[held]]
    np.testing.assert_allclose(residual[:,0],image[a]-mean,atol=1.e-6,rtol=1.e-7)
    chol = np.linalg.cholesky(cov)
    white = solve_triangular(chol,residual,lower=True)
    t = white.T@white
    logdet = float(2*np.log(chol.diagonal()).sum())
    scores = {k:[] for k in ('base','joint_base','joint')}
    for i in range(1,1+templates.shape[1],2):
        pick = np.ix_([0,i,i+1,-1],[0,i,i+1,-1])
        trial = E.score(e[pick],t[pick],len(chol),logdet)
        for k in scores:
            scores[k].append(trial['scores'][k])
    return dict(per_center=scores,scores={k:combine(v) for k,v in scores.items()},loss=trial['loss'])
