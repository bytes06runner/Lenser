"""D-380. Track template differences through nested fixed measurements."""
from pathlib import Path
import sys

import numpy as np
from scipy.linalg import solve_triangular

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_arc_grid_information as M

J, P, D = M.J, M.P, M.D
E, U, L, arc_spline = P.E, P.U, P.L, P.arc_spline
PATH = ROOT/'results/p6/s3_arc_information_path_v1.json'
STAGES = ('crop','union','residual','grid')


def inputs():
    plan, jobs, seed = P.inputs()
    prior = D.read_results(P.PATH)
    if (not prior['results']['complete'] or D.B.D.archive(prior,P.__file__,seed)!=plan
            or D.file_sha256(P.PATH)!=D.B.D.committed_sha(J.PINS[P],str(P.PATH.relative_to(ROOT)))):
        raise ValueError('invalid parent')
    plan.update(physics_sha256=D.file_sha256(P.PATH), stages=list(STAGES),
                appended=['direct signal','direct noise'])
    return plan, list(zip(jobs,prior['results']['rows'],strict=True)), seed


def gram(x, cov):
    z = solve_triangular(np.linalg.cholesky(cov), x, lower=True)
    return z.T@z


def check(mats):
    np.testing.assert_allclose(mats['union'], mats['held']+mats['exterior'],rtol=1e-7,atol=1e-8)
    for k, name in enumerate(STAGES):
        a = mats[name]
        b = mats[STAGES[k+1]] if k+1 < len(STAGES) else np.zeros_like(a)
        # Normalize by original column lengths to keep the large noise
        # coordinate from hiding a violation in a template direction.
        scale = np.sqrt(np.maximum(np.diag(mats['crop']),1e-12))
        eig = np.linalg.eigvalsh((a-b)/np.outer(scale,scale))
        if not np.isfinite(eig).all() or eig.min() < -1e-7:
            raise ValueError('non-nested measurement '+name)


def path(values, var, e, h, op, projected, cov):
    if np.any(e&h) or np.any(var<=0) or not np.isfinite(var).all():
        raise ValueError('invalid support or variance')
    z = values / np.sqrt(var[:,None])
    held, exterior = z[h], z[e]
    r = values[h]-op@values[e]
    sky = np.diag(var[h])+(op*var[e])@op.T
    mats = dict(crop=z.T@z, held=held.T@held, exterior=exterior.T@exterior,
                union=z[e|h].T@z[e|h], residual=gram(r,sky), grid=gram(projected,cov))
    check(mats)
    return {k:P.packed(v) for k,v in mats.items()}


def measure(item):
    return replay(item, path)


def replay(item, measurement, *, prepare=None, native_only=False, observe_fit=None):
    base, parent = item
    (task, site, records), prior = base
    if any(prior[k]!=parent[k] for k in ('galaxy','scene','stream','digest')):
        raise ValueError('changed exposure identity')
    ref, = parent['records']
    if ref['site']!=site:
        raise ValueError('changed site')
    z, = prior['records']
    image, cols, parts = D.scene(task)
    x, peak, e, h, var, prior_matrix, source, op, cov, _, small = E.exterior(image, site, records)
    if observe_fit is not None:
        observe_fit(x, peak)
    if prepare is not None:
        measurement = prepare(source, prior_matrix, e, h, image.ravel(), var, op, cov)
    m = D.B.S.model
    U.support(L.blur, e, h)
    u, v = m.rays(x, np.zeros_like(m.fields[0]))[:2]
    design = m.blur @ arc_spline.basis(u, v, m.n, m.step, 3)
    gradient = L.gradient(m.n, m.cfg['smooth_width'])
    coeff, fit = arc_spline.refit(design, gradient, e, image.ravel(), var, peak, m.cfg['initial_steps'])
    D.B.D.check(fit, z['fit'])
    if h.sum() != z['wide_pixels'] or small.sum() != z['target_pixels']:
        raise ValueError('support mismatch')
    lower = np.linalg.cholesky(cov)

    def project_columns(values):
        return solve_triangular(lower, values[h]-op @ values[e], lower=True)

    data = project_columns(cols[:, 1:])
    np.testing.assert_allclose(data.sum(1), project_columns(cols[:, 0]), rtol=1e-7, atol=1e-7)
    np.testing.assert_allclose(data[:, 1]@data[:, 1], z['wide'], rtol=1e-7, atol=1e-8)
    grid = np.vstack([records[-1]['grid'], task[1]['position']])
    shot = abs(cols[:, 1]+cols[:, 2])+m.f.sky**2
    arms = {}
    for name, raw in P.banks(m, x, coeff, parts, grid, task[1], cols[:,1], project_columns):
        if name not in P.MATRICES:
            continue
        t = project_columns(raw)
        if name=='SGP' and task[2]:
            np.testing.assert_allclose(raw[:,-1],cols[:,2],rtol=1e-7,atol=1e-6)
        noise = P.noise_matrix(lower,t,op,e,h,shot)
        D.B.D.check(P.statistics(data,t,noise),ref['arms'][name])
        values = np.column_stack((raw[:,:-1],cols[:,2:]))
        projected = t[:,:-1].T@project_columns(values)
        if not native_only or name=='native':
            arms[name] = measurement(values, shot, e, h, op, projected, noise[:-1,:-1])
        else:
            arms[name] = {}
    if tuple(arms)!=P.MATRICES:
        raise ValueError('missing bank')
    return dict(galaxy=parent['galaxy'], scene=parent['scene'], stream=parent['stream'],
                digest=parent['digest'],records=[dict(site=site,arms=arms)])


if __name__=='__main__':
    D.run(*inputs(),PATH,__file__,measure,E.R.setup)
