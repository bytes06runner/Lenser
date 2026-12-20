"""D-363. Profile a common conditional pattern for localization only."""
from pathlib import Path
import sys
import numpy as np
from scipy.linalg import solve_triangular

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_eligible as E

D = E.D
PATH = ROOT/'results/p6/s3_arc_common_mode_v1.json'


def inputs():
    plan,jobs,seed = E.inputs()
    doc = D.read_results(E.PATH)
    if not doc['results']['complete'] or D.B.D.archive(doc,E.__file__,seed)!=plan:
        raise ValueError('invalid eligible archive')
    plan.update(eligible_sha256=D.file_sha256(E.PATH),location='conditional mean removal, cubic')
    return plan,list(zip(jobs,doc['results']['rows'],strict=True)),seed


def location(cov,small,y,templates):
    """Form maps before receiving any diagnostic components."""
    if (small.dtype!=bool or small.shape!=y.shape or y.ndim!=1
            or not small.any() or small.all() or templates.ndim!=2
            or templates.shape[0]!=len(y) or cov.shape!=(len(y),len(y))):
        raise ValueError('invalid partition')
    order = np.r_[np.flatnonzero(small),np.flatnonzero(~small)]
    L = np.linalg.cholesky(cov[np.ix_(order,order)])
    def white(v):
        return solve_triangular(L,v[order],lower=True)
    z = white(templates)
    r = white(y)
    n = int(small.sum())
    mean = z[n:].mean(axis=1)
    length = np.linalg.norm(mean)
    if length<=np.finfo(float).eps*np.linalg.norm(z[n:]):
        raise ValueError('undefined common mode')
    u = mean/length
    def project(v):
        out = v.copy()
        out[n:] -= np.multiply.outer(u,u@v[n:])
        return out
    def blocks(v):
        return v[:n],v,project(v)
    keys = ('cubic','wide_cubic','profile')
    maps = {}
    for k,t,b in zip(keys,blocks(z),blocks(r),strict=True):
        cost = np.sum(t*t,axis=0)
        maps[k] = dict(energy=cost.tolist(),scores=(b@t-.5*cost).tolist())

    def diagnose(parts):
        for k,t,b in zip(keys,blocks(z),blocks(white(parts)),strict=True):
            terms = b.T@t
            a = maps[k]
            np.testing.assert_allclose(terms.sum(0)-.5*np.array(a['energy']),a['scores'],
                                       atol=1e-7,rtol=1e-7)
            a['terms'] = terms.tolist()
    return maps,diagnose


def measure(item):
    (((task,site,records),_),row) = item
    ref, = row['records']
    if ((task[1]['galaxy'],*task[2:5])!=tuple(row[k] for k in ('galaxy','scene','stream','digest'))
            or ref['site']!=site):
        raise ValueError('wrong exposure or site')
    image,cols,_ = D.scene(task)
    cov,_,small,residual,_,cubic,fit,n,m = E.components(image,site,records)
    D.B.D.check(fit,ref['fit'])
    if (n,m)!=(ref['target_pixels'],ref['wide_pixels']):
        raise ValueError('changed footprint')
    maps,diagnose = location(cov,small,residual(image.ravel()),residual(cubic))
    diagnose(residual(cols[:,1:]))
    for k in ('cubic','wide_cubic'):
        D.B.D.check(maps[k],ref['maps'][k])
    return {**row,'records':[dict(site=site,profile=maps['profile'])]}


if __name__=='__main__':
    D.run(*inputs(),PATH,__file__,measure,E.R.T.R.P.M.setup)
