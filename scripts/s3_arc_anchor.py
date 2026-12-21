"""D-367. Signed source refits at two frozen geometries with anchored weights."""
from pathlib import Path
import sys
import numpy as np
from scipy import sparse
from scipy.linalg import solve_triangular
from scipy.sparse.linalg import spsolve

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_arc_fit_noise as M
from lenser import arc_context

D, E, F = M.D, M.E, M.F
PATH = ROOT/'results/p6/s3_arc_anchor_v1.json'


def inputs():
    plan, pairs, seed = M.inputs()
    doc = D.read_results(M.PATH)
    if not doc['results']['complete'] or D.B.D.archive(doc,M.__file__,seed)!=plan:
        raise ValueError('invalid D-366')
    work = []
    for pair,row in zip(pairs,doc['results']['rows'],strict=True):
        z, = row['records']
        for state,item in zip(z['states'],pair,strict=True):
            task,site,_ = item[0]
            if ((row['galaxy'],z['site'],state['stream'],state['digest']) !=
                    (task[1]['galaxy'],site,task[3],task[4]) or task[2]!=0):
                raise ValueError('changed pair')
        work.append((pair,z))
    plan.update(fit_noise_sha256=D.file_sha256(M.PATH), anchors=['A','B'],
                source_model='signed, fixed gradient penalty and anchored peak')
    return plan, work, seed


def light(design, prior, keep, held, var, mu, counts):
    """Compare held-to-source dual solve to independent primal solves."""
    _, _, op = arc_context.predict(design, prior, keep, held, np.where(keep,mu,0.), var)
    e = design[keep]
    weighted = e.T @ sparse.diags(1./var[keep])
    y = np.column_stack([mu[keep], counts.T])
    coeff = spsolve((prior+weighted@e).tocsc(),weighted@y)
    F.close(design[held]@coeff.reshape(design.shape[1], y.shape[1]), op@y)
    return op


def joint_predictions(design, jac, prior, keep, held, var, rhs):
    """Primal joint replay, equilibrated to handle unlike coefficient scales."""
    full = sparse.hstack([design,jac],format='csr')
    penalty = sparse.block_diag([prior,sparse.csc_matrix((jac.shape[1],)*2)])
    wt = full[keep].T @ sparse.diags(1./var[keep])
    normal = (penalty + wt @ full[keep]).tocsc()
    scale = sparse.diags(1./np.sqrt(normal.diagonal()))
    target = wt @ rhs
    coeff = scale @ spsolve((scale@normal@scale).tocsc(),scale@target)
    if not np.isfinite(coeff).all() or np.linalg.norm(normal@coeff-target)>1e-7*np.linalg.norm(target):
        raise ValueError('unstable joint prediction')
    return full[held] @ coeff


def anchor(a, states, native, common):
    keep, held, mu = a['keep'],a['held'],a['mean']
    sd, counts = common
    ops = []
    for g in states:
        design = g['source']*(a['peak']/g['peak'])
        op = light(design, a['prior'], keep, held, a['var'], mu, counts)
        ops.append(op)
        if g is a:
            fitted = joint_predictions(design,a['jac'],a['prior'],keep,held,a['var'],
                                       np.column_stack([counts.T,mu[keep]]))
            for t,v in enumerate([*counts,mu[keep]]):
                idx = a['state']['stream']
                target = native['bias'][idx] if t==2 else native['cells'][2*idx+t]
                F.close(fitted[:,t],a['op'] @ v)
                F.close((mu[held]-fitted[:,t])/sd[held],target)
    cross = F.cross(np.stack(ops),counts,mu[keep],mu[held],sd[keep],sd[held])
    def project(s):
        w = s['templates']
        diff = w[:,1:]-w[:,:1]
        def apply(v):
            return solve_triangular(s['lower'],(np.asarray(v)*sd[held]).T,lower=True).T @ diff
        cells = apply(cross['cells'])
        coef = F.effects(cells)
        F.close(coef,apply(cross['effects']))
        F.close(apply(native['cells']),native['banks'][s['state']['stream']]['cells'])
        return dict(cells=cells.tolist(),effects=coef.tolist(),bias=apply(cross['bias']).tolist(),
                    native_bias=apply(native['bias']).tolist())
    return dict(cells=cross['cells'],effects=cross['effects'],bias=cross['bias'],
                banks=[project(s) for s in states])


def measure(job):
    pair, native = job
    states = [M.frozen(item, with_design=True) for item in pair]
    a,b = states
    F.matched(a,b)
    e,h,mu = a['keep'],a['held'],a['mean']
    sd = np.sqrt(abs(mu)+a['sky']**2)
    counts = np.stack([s['y'][e] for s in states])
    D.B.D.check([s['state'] for s in states],native['states'])
    replay = F.cross(np.stack([s['op'] for s in states]),counts,mu[e],mu[h],sd[e],sd[h])
    D.B.D.check(replay,{k:native[k] for k in replay})
    for i,s in enumerate(states):
        proj = F.project(s['lower'],s['templates'],sd[h],s['y'][h]-mu[h],replay,i,s['scores'])
        D.B.D.check(proj,native['banks'][i])
    z = dict(site=native['site'],digests=[s['state']['digest'] for s in states],
             anchors=[anchor(s,states,native,(sd,counts)) for s in states])
    return dict(galaxy=pair[0][0][0][1]['galaxy'], records=[z])


if __name__=='__main__':
    D.run(*inputs(),PATH,__file__,measure,E.R.T.R.P.M.setup)
