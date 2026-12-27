"""D-431. Null the difference between two predictions from one exterior fit."""
import argparse
from pathlib import Path
import sys

import numpy as np
from scipy.linalg import solve_triangular

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_lens_pool as P

U,M,X,D = P.U,P.M,P.X,P.D
MODES = ('Native','Null')


def path(batch):
    return ROOT/f'results/p6/s3_arc_lens_null_v1_{batch}.json'


def config(cfg,batch):
    return dict(cfg,batch431=batch,modes431=list(MODES),
                nuisance431='positive minus joint Cubic on same exterior draw')


def inputs(batch):
    part,scene = divmod(batch,2)
    cfg,jobs,seed = U.inputs(part)
    selected = [v for v in jobs if v[1]['scene']==scene]
    if not selected or 2*len(selected)!=len(jobs):
        raise ValueError('wrong roster')
    return config(cfg,batch),selected,seed


def project(t,k,d):
    """Project each column in the inverse covariance metric."""
    if (t.ndim!=2 or d.shape!=(len(t),) or k.shape!=(len(t),len(t))
            or not all(np.isfinite(v).all() for v in (t,k,d))
            or not np.allclose(k,k.T,atol=1e-10,rtol=1e-10)):
        raise ValueError('invalid input')
    L = np.linalg.cholesky(k)
    x = solve_triangular(L,t,lower=True)
    base = (x*x).sum(axis=0)
    scale = np.max(abs(d))
    u = t.copy()
    expected = base.copy()
    if scale:
        v = d/scale
        a = solve_triangular(L,v,lower=True)
        inner = a@x
        beta = inner/(a@a)
        u = t-v[:,None]*beta
        expected -= inner*beta
    w = np.linalg.solve(k,u)
    energy = (u*w).sum(axis=0)
    if (not np.isfinite([base,energy]).all()
            or np.any(energy<=np.finfo(float).eps*base)):
        raise ValueError('degenerate template')
    if scale:
        U.S.close(v@w,np.zeros_like(base))
    U.S.close(energy,expected)
    U.S.close(energy,(t*w).sum(axis=0))
    return u


def compare(image,held,fit,counts,e,h):
    op,k = fit['models']['Cubic']
    mu,bank = fit['mu'],fit['bank']
    t = bank[h]-op@bank[e]
    signed = op@counts
    u = project(t,k,mu-signed)
    native = P.measured(image,held,mu,t,k)
    alt = P.measured(image,held,mu,u,k)
    U.S.close(alt['observed'],P.score(image,signed,u,k)[0])
    return dict(Native=native,Null=alt)


def measure(work):
    data = U.scene(work)
    a,mean,e,h,_,light,_ = data
    image = D.B.A.crop(light,D.B.S.model.f.n).ravel()[h]
    U.S.close(image,mean[h,1]+mean[h,2])
    pairs = {n:[] for n in M.PAIRS}
    for n in M.PAIRS:
        if len(a['streams'][n])!=2:
            raise ValueError('wrong pair size')
        for i,stream in enumerate(a['streams'][n]):
            fit,state,_,_ = U.restore(data,n,i)
            cells = compare(image,mean[h],fit,state['data'][e],e,h)
            D.B.D.check(cells['Native'],a['cells']['CC'][n+n][i])
            draw = {k:stream[k] for k in ('key','normals','fit')}
            pairs[n].append(dict(draw=draw,**cells))
        print(a['site'],n,'matched',flush=True)
    row = work[1]
    return dict(galaxy=row['galaxy'],scene=row['scene'],records=[dict(site=a['site'],pairs=pairs)])


if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('batch',type=int)
    batch = parser.parse_args().batch
    dest = path(batch)
    if dest.exists():
        raise FileExistsError(dest)
    D.run(*inputs(batch),dest,__file__,measure,X.A.H.E.R.setup)
