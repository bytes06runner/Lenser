"""D-386. Exchange fitted uncertainty blocks at fixed prediction and halo response."""
from itertools import product
from pathlib import Path
import sys

import numpy as np
from scipy.linalg import solve_triangular

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_arc_anchor_effects as A, s3_arc_covariance as C
from lenser import arc_context

D, H = A.D, A.H
PATH = ROOT/'results/p6/s3_arc_anchor_covariance_v1.json'
PIN = '36b5bd08c64c596a3b3ffd1aafb9a212ea5ea138'
CONTEXTS = tuple(map(''.join,product('AB',repeat=2)))
WEIGHTS = (1/3,1/6,1/6,1/3)


def inputs():
    plan,jobs,seed = A.inputs()
    parent = D.read_results(A.PATH)
    sha = D.file_sha256(A.PATH)
    if (sha!=D.B.D.committed_sha(PIN,str(A.PATH.relative_to(ROOT)))
            or not parent['results']['complete'] or D.B.D.archive(parent,A.__file__,seed)!=plan):
        raise ValueError('invalid D-385 archive')
    plan.update(anchor_sha256=sha, blocks=list(C.BLOCKS), contexts=list(CONTEXTS),
                inner=list(C.CODES), outer_weights=list(WEIGHTS))
    return plan,list(zip(jobs,parent['results']['rows'],strict=True)),seed


def recover(source,prior,e,h,data,var,cov):
    _,within,_ = arc_context.predict(source,prior,e,h,np.where(e,data,0.),var)
    return C.split(cov,within,var[h])


def fixed(a,b,mean,terms):
    """One array per context with residual mean, signed data terms and trial columns."""
    fits = {'A':a,'B':b}
    e,h = a['e'],a['h']
    data = np.column_stack([mean,terms])
    groups = []
    for o,t in CONTEXTS:
        u = np.column_stack((data,fits[t]['T']))
        groups.append(u[h]-fits[o]['O']@u[e])
    return np.stack(groups)


def evaluate(x,cov):
    lower = np.linalg.cholesky(cov)
    eig = np.linalg.eigvalsh(cov)
    if not np.isfinite(eig).all() or eig[0]<=0:
        raise ValueError('invalid mixed covariance')
    np.testing.assert_allclose(lower@lower.T,cov,rtol=1e-7,atol=1e-8)
    flat = np.hstack(x)
    whitened = solve_triangular(lower,flat,lower=True)
    direct = np.linalg.solve(cov,flat)
    outputs,solves = {},{}
    for key,raw,z,p in zip(CONTEXTS,x,np.hsplit(whitened,len(x)),np.hsplit(direct,len(x)),strict=True):
        t = z[:,4:]
        penalty = -.5*(t*t).sum(axis=0)
        terms = np.vstack((z[:,1:4].T@t,penalty))
        scores = z[:,0]@t+penalty
        test = np.vstack((raw[:,1:4].T@p[:,4:],-.5*(raw[:,4:]*p[:,4:]).sum(axis=0)))
        np.testing.assert_allclose(terms,test,rtol=1e-7,atol=1e-7)
        np.testing.assert_allclose(scores,terms.sum(axis=0),rtol=1e-7,atol=1e-7)
        outputs[key] = dict(scores=scores.tolist(),terms=terms.tolist())
        solves[key] = p
    return outputs,solves,float(eig[-1]/eig[0])


def exchange(x,blocks):
    maps = {k:{} for k in CONTEXTS}
    inverse,conditions = {},{}
    for code,idx in zip(C.CODES,C.CELLS,strict=True):
        cov = sum(blocks[a][j] for j,a in enumerate(idx))
        out,inverse[code],conditions[code] = evaluate(x,cov)
        for k in CONTEXTS:
            maps[k][code] = out[k]
    # Resolvent identity. Hold the residuals, trial columns and penalty definition fixed.
    worst = 0.
    for i in range(len(C.BLOCKS)):
        delta = blocks[1][i]-blocks[0][i]
        for left in C.CODES:
            if left[i]=='B':
                continue
            right = left[:i]+'B'+left[i+1:]
            for k in CONTEXTS:
                a,b = inverse[left][k],inverse[right][k]
                diff = -(b[:,4:]*(delta@(a[:,[0]]-.5*a[:,4:]))).sum(axis=0)
                change = np.subtract(maps[k][right]['scores'],maps[k][left]['scores'])
                np.testing.assert_allclose(diff,change,rtol=1e-7,atol=1e-7)
                worst = max(worst,float(np.max(abs(change-diff))))
    return maps,conditions,worst


def measure(item):
    pair,parent = item
    ref, = parent['records']
    if [r['digest'] for job,r in pair]!=parent['digests']:
        raise ValueError('wrong exposures')
    for stream,(job,_) in enumerate(pair):
        if A.B.A.key(job)!=(parent['galaxy'],ref['site'],parent['scene'],stream):
            raise ValueError('wrong site')
    a,b = [A.extract(job,recover=recover) for job,_ in pair]
    mean,terms = A.common(a,b)
    if (ref['mean']!=A.digest(mean) or ref['identity']!={k:A.digest(a[k]) for k in ('e','h','grid')}):
        raise ValueError('changed measurement or support')
    blocks,info = zip(a['blocks'],b['blocks'],strict=True)
    maps,conditions,error = exchange(fixed(a,b,mean,terms),blocks)
    for (o,t),cells in maps.items():
        for v in 'AB':
            prior = ref['arms'][o+v+t]
            for name in ('scores','terms'):
                np.testing.assert_allclose(cells[v*3][name],prior[name],rtol=1e-7,atol=1e-7)
        if not parent['scene']:
            for rec in cells.values():
                np.testing.assert_array_equal(rec['terms'][1],np.zeros(len(a['grid'])))
    z = {k:ref[k] for k in ('site','mean','identity')}
    z.update(maps=maps,conditions=conditions,blocks=list(info),inverse_error=error)
    return dict(galaxy=parent['galaxy'],scene=parent['scene'],digests=parent['digests'],records=[z])


if __name__=='__main__':
    D.run(*inputs(),PATH,__file__,measure,H.E.R.setup)
