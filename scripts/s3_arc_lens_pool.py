"""D-429. Apply a common covariance to each scene's original Cubic patterns."""
import argparse
from pathlib import Path
import sys

import numpy as np
from scipy.linalg import solve_triangular

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_lens_metric as M

U,X,D = M.U,M.X,M.D
MODES = ('Native','Pool')


def path(batch):
    return ROOT/f'results/p6/s3_arc_lens_pool_v1_{batch}.json'


def inputs(batch):
    part,scene = divmod(batch,2)
    cfg,jobs,seed = U.inputs(part)
    selected = [v for v in jobs if v[1]['scene']==scene]
    if not selected or 2*len(selected)!=len(jobs):
        raise ValueError('wrong roster')
    return dict(cfg,batch429=batch,modes429=list(MODES),
                metric429='mean covariance across exterior exposures within scene'),selected,seed


def pool(matrices):
    k = np.array(matrices)
    if (k.ndim!=3 or len(k)==0 or k.shape[1]!=k.shape[2] or not np.isfinite(k).all()
            or not np.allclose(k,k.transpose(0,2,1),atol=1e-10,rtol=1e-10)):
        raise ValueError('invalid covariances')
    for v in k:
        np.linalg.cholesky(v)
    mean = k.mean(axis=0)
    np.linalg.cholesky(mean)
    U.S.close(mean,k[::-1].mean(axis=0))
    return mean


def score(image,mu,t,cov):
    """Score without consulting a label, a reference image or a target index."""
    residual = image-mu
    lower = np.linalg.cholesky(cov)
    x = solve_triangular(lower,t,lower=True)
    y = solve_triangular(lower,residual,lower=True)
    raw,energy = x.T@y,(x*x).sum(axis=0)
    if not np.isfinite(raw).all() or not np.isfinite(energy).all() or (energy<=0).any():
        raise ValueError('undefined score')
    return raw,energy


def measured(image,held,mu,t,cov):
    raw,energy = score(image,mu,t,cov)
    parts = np.column_stack([held[:,1]-mu,held[:,2],np.zeros_like(image)])
    record = X.T.solve(t,cov,image-mu,parts)
    U.S.close(raw,record['observed'])
    U.S.close(energy,record['energy'])
    return record


def measure(work):
    data = U.scene(work)
    a,mean,_,h,_,light,_ = data
    image = D.B.A.crop(light,D.B.S.model.f.n).ravel()[h]
    U.S.close(image,mean[h,1]+mean[h,2])
    fits = {}
    for n in M.PAIRS:
        if len(a['streams'][n])!=2:
            raise ValueError('wrong pair size')
        for i in range(len(a['streams'][n])):
            fits[n,i] = M.restore(data,n,i)
        print(a['site'],n,'matched',flush=True)
    common = pool([f[2] for f in fits.values()])
    pairs = {n:[] for n in M.PAIRS}
    for (n,i),(mu,t,cov) in fits.items():
        # Match the D-407 baseline before scoring with the common covariance.
        native = measured(image,mean[h],mu,t,cov)
        D.B.D.check(native,a['cells']['CC'][n+n][i])
        alt = measured(image,mean[h],mu,t,common)
        draw = {k:a['streams'][n][i][k] for k in ('key','normals','fit')}
        pairs[n].append(dict(draw=draw,Native=native,Pool=alt))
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
