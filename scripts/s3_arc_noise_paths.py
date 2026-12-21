"""D-382. Trace shared exterior noise through fixed-lens and joint predictors."""
from functools import partial
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_exterior_split as X
from lenser import arc_context

D,H,P = X.D,X.H,X.P
PATH = ROOT/'results/p6/s3_arc_noise_paths_v1.json'
PIN = '91fc7fc09f6105bc45e75d0bd487af36d4a24d00'
ARMS = ('local','source','lens','joint')


def inputs():
    plan, jobs, seed = X.inputs()
    parent = D.read_results(X.PATH)
    sha = D.file_sha256(X.PATH)
    if (sha != D.B.D.committed_sha(PIN,str(X.PATH.relative_to(ROOT)))
            or not parent['results']['complete'] or D.B.D.archive(parent,X.__file__,seed)!=plan):
        raise ValueError('invalid split archive')
    plan.update(split_sha256=sha, noise_paths=list(ARMS), extra_check='independent covariance only')
    return plan,list(zip(jobs,parent['results']['rows'],strict=True)),seed


def prepare(source, prior, e, h, data, var, op, cov):
    mu, within, s = arc_context.predict(source,prior,e,h,np.where(e,data,0.),var)
    np.testing.assert_allclose(s@data[e],mu)
    # Independently recompose the within-source predictive covariance:
    # held sensor variance + propagated detector and prior perturbations.
    from scipy import sparse
    from scipy.sparse.linalg import splu
    x = source[e]
    k = (prior+x.T@sparse.diags(1/var[e])@x).tocsc()
    z = splu(k,permc_spec='MMD_AT_PLUS_A').solve(source[h].T.toarray())
    reconstructed = np.diag(var[h])+(s*var[e])@s.T+z.T@(prior@z)
    np.testing.assert_allclose(reconstructed,within,rtol=1e-7,atol=1e-5)
    if np.linalg.eigvalsh(cov-within).min() < -1e-8*max(1.,np.linalg.norm(cov)):
        raise ValueError('negative lens covariance')
    return partial(cross,s)


def cross(s, values, var, e, h, op, projected=None, cov=None):
    if np.any(e&h) or not np.isfinite(var).all() or np.any(var<=0):
        raise ValueError('invalid support or variance')
    lens = op-s
    np.testing.assert_allclose(s+lens,op,atol=1e-12)
    held = np.diag(var[h])
    source_var = (s*var[e])@s.T
    lens_var = (lens*var[e])@lens.T
    shared = (s*var[e])@lens.T
    joint = (op*var[e])@op.T
    np.testing.assert_allclose(source_var+lens_var+shared+shared.T,joint,rtol=1e-7,atol=1e-8)
    u = values[h,:-1]-op@values[e,:-1]
    n = values[h,-1]
    a,b = s@values[e,-1],lens@values[e,-1]
    np.testing.assert_allclose(a+b,op@values[e,-1],rtol=1e-7,atol=1e-8)
    mats = {k:H.gram(np.column_stack((u,y)),v) for k,y,v in zip(
        ARMS,(n,n-a,n-b,n-a-b),(held,held+source_var,held+lens_var,held+joint),strict=True)}
    check(mats)
    mats['independent'] = H.gram(u,held+source_var+lens_var)
    return {k:P.packed(mat) for k,mat in mats.items()}


def check(mats):
    for k in ARMS[1:]:
        X.validate(dict(held=mats['local'],response=mats['local'],noise=mats[k],residual=mats[k]))


def measure(item):
    (job,_),parent = item
    row = H.replay(job,None,prepare=prepare)
    if any(row[k]!=parent[k] for k in ('galaxy','scene','stream','digest')):
        raise ValueError('wrong identity')
    cur, = row['records']
    old, = parent['records']
    if cur['site']!=old['site']:
        raise ValueError('wrong site')
    for bank in P.MATRICES:
        for arm,key in [('local','response'),('joint','residual')]:
            np.testing.assert_allclose(cur['arms'][bank][arm],old['arms'][bank][key],rtol=1e-7,atol=1e-8)
    return row


if __name__=='__main__':
    D.run(*inputs(),PATH,__file__,measure,H.E.R.setup)
