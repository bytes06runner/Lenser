"""D-428. Cross the pattern and covariance of the D-407 control refits."""
import argparse
from itertools import product
from pathlib import Path
import sys

import numpy as np
from scipy.linalg import solve_triangular

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_covariance, s3_arc_positive_pilot as U

X,D = U.X,U.D
PAIRS = X.SETS[1:]
CODES = tuple(map(''.join,product(PAIRS,repeat=3)))


def path(part):
    return ROOT/f'results/p6/s3_arc_lens_metric_v1_{part}.json'


def inputs(part):
    cfg,jobs,seed = U.inputs(part)
    controls = [work for work in jobs if work[1]['scene']==0]
    if len(controls)*2!=len(jobs) or not controls or tuple(cfg['noise']['repeats'])!=PAIRS:
        raise ValueError('unexpected development roster')
    return dict(cfg,codes428=list(CODES),order428='control prediction pattern covariance'),controls,seed


def restore(data,name,i):
    fit,*_ = U.restore(data,name,i)
    e,h = data[2:4]
    op,cov = fit['models']['Cubic']
    bank = fit['bank']
    return fit['mu'],bank[h]-op@bank[e],cov


def project(base,fits):
    if set(fits)!=set(PAIRS):
        raise ValueError('missing fit')
    residual = np.column_stack([base-fits[p][0] for p in PAIRS])
    cells = {}
    for w in PAIRS:
        cov = fits[w][2]
        if not np.isfinite(cov).all() or not np.allclose(cov,cov.T,atol=1e-10,rtol=1e-10):
            raise ValueError('invalid covariance')
        lower = np.linalg.cholesky(cov)
        y = solve_triangular(lower,residual,lower=True)
        for t in PAIRS:
            pattern = fits[t][1]
            x = solve_triangular(lower,pattern,lower=True)
            wt = np.linalg.solve(cov,pattern)
            e = (x*x).sum(axis=0)
            q = (wt.T@residual).T
            if not np.isfinite(e).all() or (e<=0).any() or not np.isfinite(q).all():
                raise ValueError('invalid projections')
            U.S.close(e,(wt*pattern).sum(axis=0))
            U.S.close(q,(x.T@y).T)
            for p,v in zip(PAIRS,q,strict=True):
                cells[p+t+w] = dict(q=v.tolist(),energy=e.tolist())
    return cells


def check(cells,archive,i):
    if set(cells)!=set(CODES):
        raise ValueError('missing projection')
    for p,t in product(PAIRS,repeat=2):
        ref = archive[p+t][i]
        cell = cells[p+t+t]
        U.S.close(cell['energy'],ref['energy'])
        U.S.close(cell['q'],ref['q'][0])
        U.S.close(cell['q'],ref['observed'])


def measure(work):
    data = U.scene(work)
    a,mean,_,h = data[:4]
    if work[1]['scene']!=0 or np.any(mean[:,2]):
        raise ValueError('expected no-halo control')
    out = []
    for i,pair in enumerate(zip(*(a['streams'][n] for n in PAIRS),strict=True)):
        fits = {n:restore(data,n,i) for n in PAIRS}
        cells = project(mean[h,1],fits)
        check(cells,a['cells']['CC'],i)
        draws = [{k:v[k] for k in ('key','normals','fit')} for v in pair]
        out.append(dict(draws=draws,cells=cells))
        print(a['site'],i,'matched',flush=True)
    if len(out)!=2:
        raise ValueError('wrong exposure count')
    return dict(galaxy=work[1]['galaxy'],records=[dict(site=a['site'],exposures=out)])


if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('part',type=int)
    part = parser.parse_args().part
    dest = path(part)
    if dest.exists():
        raise FileExistsError(dest)
    D.run(*inputs(part),dest,__file__,measure,X.A.H.E.R.setup)
