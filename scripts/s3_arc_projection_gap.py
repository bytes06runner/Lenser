"""D-359. Pairwise linear contrast after exterior subtraction."""
from pathlib import Path
import sys

import numpy as np
from scipy.linalg import solve_triangular

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_separation as S

D,G,R = S.D,S.G,S.R
PATH = ROOT/'results/p6/s3_arc_projection_gap_v1.json'


def inputs():
    plan,jobs,seed = S.inputs()
    doc = D.read_results(S.PATH)
    if not doc['results']['complete'] or D.B.D.archive(doc,S.__file__,seed)!=plan:
        raise ValueError('wrong separation producer')
    plan.update(separation_sha256=D.file_sha256(S.PATH),measure='fixed projections and common noise')
    return plan,list(zip(jobs,doc['results']['rows'],strict=True)),seed


def optimal(delta,target,keep,op,var,smooth,noise):
    cov = np.diag(var[target])+(op*var[keep])@op.T
    out = S.separation(delta,target,keep,op,cov,var,smooth,noise)
    np.testing.assert_allclose(out['sd'],out['actual'],rtol=1e-8,atol=1e-9)
    # Whiten the original counts. Thin QR of the transpose of the
    # whitened residual operator gives its row space without normal equations.
    root = np.sqrt(var)
    a = np.column_stack([np.diag(root[target]),-op*root[keep]])
    r = np.linalg.qr(a.T,mode='r')
    v = np.vstack([delta[target]/root[target,None],delta[keep]/root[keep,None]])
    coeff = solve_triangular(r.T,a@v,lower=True)
    np.testing.assert_allclose(np.linalg.norm(coeff,axis=0),out['actual'],rtol=1e-8,atol=1e-9)
    return {k:out[k].tolist() for k in ('actual','smooth','noise','sd','margin')}


def measure(item):
    (((job,_),_),old) = item
    task,site,records,index = job
    z, = old['records']
    if (old['galaxy'],old['stream'],old['digest'],z['site'],z['index'])!=(
            task[1]['galaxy'],task[3],task[4],site,index):
        raise ValueError('wrong view')
    image,cols,parts = D.scene(task)
    x,peak,keep,held,masks,cov,ops,_ = R.system(image,site,records)
    mask = masks['none']
    target = np.zeros_like(held)
    target[held] = mask
    m = D.B.S.model
    grid = np.vstack([records[-1]['grid'],task[1]['position']])
    np.testing.assert_allclose(z['distances'],np.linalg.norm(grid[:-1]-grid[-1],axis=1))
    v = next(v for k,v in G.banks(m,x,peak,parts,grid,task[1],cols[:,1]) if k=='true_profile')
    np.testing.assert_allclose(v[:,-1],cols[:,2],atol=1e-6,rtol=1e-7)
    delta = np.column_stack([v[:,[-1]]-v[:,:-1],v[:,-1]])
    var = m.f.sky**2+abs(cols[:,1]+cols[:,2])
    check = S.separation(delta,target,keep,ops['joint'][mask],cov[np.ix_(mask,mask)],var,cols[:,1],cols[:,3])
    D.B.D.check({k:a.tolist() for k,a in check.items()},z['values'])
    arms = {name:optimal(delta,target,keep,op[mask],var,cols[:,1],cols[:,3])
            for name,op in ops.items()}
    if np.any(check['actual']>np.array(arms['joint']['actual'])*(1+1e-8)):
        raise ValueError('weighting violates linear bound')
    return dict(galaxy=old['galaxy'],stream=old['stream'],digest=old['digest'],
                records=[dict(site=site,index=index,arms=arms)])


if __name__=='__main__':
    D.run(*inputs(),PATH,__file__,measure,R.setup)
