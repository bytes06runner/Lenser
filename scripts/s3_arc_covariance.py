"""D-370. Exchange additive predictive covariance blocks on frozen controls."""
from itertools import product
from pathlib import Path
import sys

import numpy as np
from scipy.linalg import solve_triangular

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_arc_filter_cross as C
from lenser import arc_context

D, F, M = C.D, C.F, C.M
PATH = ROOT/'results/p6/s3_arc_covariance_v1.json'
BLOCKS = ('M', 'S', 'L')
CELLS = tuple(product(range(2), repeat=3))
CODES = tuple(''.join('AB'[i] for i in cell) for cell in CELLS)
TERMS = ('mean', *BLOCKS, 'MS', 'ML', 'SL', 'MSL')
SIGNS = np.array([[1 if term == 'mean' else (-1)**sum(cell[BLOCKS.index(k)] for k in term)
                   for term in TERMS] for cell in CELLS], dtype=float)


def inputs():
    plan, jobs, seed = C.inputs()
    doc = D.read_results(C.PATH)
    if not doc['results']['complete'] or D.B.D.archive(doc, C.__file__, seed) != plan:
        raise ValueError('invalid D-369')
    work = []
    for (pair, native, ref), row in zip(jobs, doc['results']['rows'], strict=True):
        z, = row['records']
        if (row['galaxy'] != pair[0][0][0][1]['galaxy']
                or any(z[k] != native[k] for k in ('site','grid','support'))):
            raise ValueError('changed control')
        D.B.D.check([v['state'] for v in z['filters']],native['states'])
        for old, arm in zip(z['anchors'],ref['anchors'],strict=True):
            F.close(old['effects'], C.validate(np.asarray(old['cells']),arm))
        work.append((pair, native, ref, z))
    plan.update(filter_sha256=D.file_sha256(C.PATH), covariance_cells=list(CODES),
                covariance_effects=list(TERMS), block_order='measurement, source, lens')
    return plan, work, seed


def split(total, within, variance):
    """Use a joint-scale tolerance for subtraction, without altering any block."""
    n = len(variance)
    if (not n or variance.shape != (n,) or not np.all(variance > 0)
            or total.shape != (n,n) or within.shape != (n,n)
            or not np.isfinite([total,within]).all() or not np.isfinite(variance).all()):
        raise ValueError('invalid block inputs')
    measurement = np.diag(variance)
    blocks = (measurement, within-measurement, total-within)
    eig = np.linalg.eigvalsh(total)
    tol = 100*np.finfo(float).eps*n*max(1., abs(eig).max())
    info = []
    for name, block in zip(BLOCKS,blocks,strict=True):
        asymmetry = float(abs(block-block.T).max())
        low = float(np.linalg.eigvalsh(block)[0])
        if asymmetry > tol or low < -tol:
            raise ValueError(('invalid block', name, asymmetry, low, tol))
        info.append(dict(block=name, digest=M.digest(block), minimum=low,
                         asymmetry=asymmetry, trace=float(np.trace(block))))
    F.close(sum(blocks),total)
    return blocks, dict(tolerance=float(tol), components=info)


def recover(state, old):
    if (M.digest(state['cov']) != old['covariance'] or M.digest(state['raw']) != old['raw']):
        raise ValueError('changed covariance or raw template')
    keep, held = state['keep'], state['held']
    _, within, _ = arc_context.predict(state['source'],state['prior'],keep,held,
                                       np.where(keep,state['y'],0.),state['var'])
    return split(state['cov'], within, state['var'][held])


def project(blocks, contrasts, residuals):
    """Return cells by pattern, anchor, arm and offset, using the full covariance."""
    if (len(blocks)!=2 or any(len(b)!=3 for b in blocks)
            or contrasts.ndim!=3 or contrasts.shape[0]!=2 or not contrasts.shape[-1]
            or residuals.ndim!=3 or residuals.shape[0]!=2
            or contrasts.shape[1]!=residuals.shape[-1]):
        raise ValueError('incomplete crossover')
    r = residuals.reshape(-1,residuals.shape[-1]).T
    u = np.hstack(contrasts)
    projections, conditions = [], []
    for cell in CELLS:
        cov = sum(blocks[i][k] for k,i in enumerate(cell))
        low = np.linalg.cholesky(cov)
        F.close(low@low.T,cov)
        eig = np.linalg.eigvalsh(cov)
        if eig[0]<=0 or not np.isfinite(eig).all():
            raise ValueError('invalid total covariance')
        conditions.append(float(eig[-1]/eig[0]))
        wr = solve_triangular(low,r,lower=True)
        wu = solve_triangular(low,u,lower=True)
        q = wr.T @ wu
        F.close(q,np.linalg.solve(cov,r).T @ u)
        projections.append(np.stack(np.hsplit(q,2)).reshape(2,*residuals.shape[:2],-1))
    return np.stack(projections), conditions


def effects(cells):
    if cells.shape[0]!=len(CELLS) or not cells.size or not np.isfinite(cells).all():
        raise ValueError('invalid signed projections')
    q = cells.reshape(len(CELLS),-1)
    v = SIGNS.T @ q / len(CELLS)
    F.close(SIGNS@v,q)
    F.close(np.sum(v*v,axis=0),np.mean(q*q,axis=0))
    F.close(q[0]-q[-1],2*(v[1]+v[2]+v[3]+v[7]))
    return v.reshape(cells.shape)


def validate(cells, old):
    ref = np.stack([v['cells'] for v in old['anchors']])
    if cells.shape!=(len(CELLS),2,2,len(C.S.ARMS),ref.shape[-1]):
        raise ValueError('wrong projection dimensions')
    for p in range(2):
        F.close(cells[0,p],ref[:,2*p])
        F.close(cells[-1,p],ref[:,2*p+1])
    return effects(cells)


def measure(job):
    pair, native, ref, old = job
    states = [M.frozen(item,with_filters=True,with_design=True) for item in pair]
    F.matched(*states)
    D.B.D.check([s['state'] for s in states],native['states'])
    a = states[0]
    h = a['held']
    if (M.digest(a['keep'],h)!=native['support'] or M.digest(a['grid'])!=native['grid']
            or M.digest(a['mean'])!=native['mean'] or a['optics']!=native['optics']
            or a['sky']!=native['sky']):
        raise ValueError('changed reference')
    blocks, info = zip(*(recover(s,v) for s,v in zip(states,old['filters'],strict=True)))
    sd = np.sqrt(abs(a['mean'][h])+a['sky']**2)
    residuals = np.stack([v['pixel'] for v in ref['anchors']])*sd
    cells, cond = project(blocks,np.stack([C.patterns(s) for s in states]),residuals)
    validate(cells,old)
    row = dict(site=old['site'], grid=old['grid'], support=old['support'],
               digests=ref['digests'], blocks=list(info), conditions=cond, cells=cells.tolist())
    return dict(galaxy=pair[0][0][0][1]['galaxy'], records=[row])


if __name__=='__main__':
    D.run(*inputs(),PATH,__file__,measure,C.S.A.E.R.T.R.P.M.setup)
