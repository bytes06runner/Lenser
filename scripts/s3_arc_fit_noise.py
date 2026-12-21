"""D-366. Freeze each exterior fit on controls and swap only the input counts."""
from pathlib import Path
import hashlib
import sys
import numpy as np
from scipy.linalg import solve_triangular

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_arc_grid_error as M
from lenser import arc_fit_noise as F

D, E = M.D, M.E
PATH = ROOT/'results/p6/s3_arc_fit_noise_v1.json'


def inputs():
    plan, jobs, seed = M.inputs()
    doc = D.read_results(M.PATH)
    if not doc['results']['complete'] or D.B.D.archive(doc, M.__file__, seed) != plan:
        raise ValueError('invalid D-365 archive')
    pairs = {}
    for (((job, _), parent, _), row) in zip(jobs, doc['results']['rows'], strict=True):
        task, site, records = job
        if task[2] != 0:
            continue
        for r in (parent, row):
            record, = r['records']
            if (tuple(r[k] for k in ('galaxy','scene','stream','digest')) !=
                    (task[1]['galaxy'], *task[2:5]) or record['site'] != site):
                raise ValueError('changed control identity')
        key = row['galaxy'], site
        pair = pairs.setdefault(key, {})
        if row['stream'] in pair:
            raise ValueError('duplicate stream')
        pair[row['stream']] = (job, parent['records'][0], row['records'][0])
    if not pairs:
        raise ValueError('empty controls')
    work = []
    for key, pair in sorted(pairs.items()):
        if set(pair) != {0, 1}:
            raise ValueError('incomplete control pair')
        a, b = (pair[i][0][0] for i in (0, 1))
        if a[1] != b[1] or a[4] == b[4]:
            raise ValueError('different recipe or repeated exposure')
        work.append((pair[0], pair[1]))
    plan.update(grid_error_sha256=D.file_sha256(M.PATH), cells=['AA','AB','BA','BB'],
                effects=list(F.LABELS), metric='control mean shot and sky, per held pixel',
                banks='wide cubic, each noncentral minus first')
    return plan, work, seed


def digest(*arrays):
    h = hashlib.sha256()
    for v in arrays:
        x = np.asarray(v)
        h.update(str((x.shape, x.dtype.str)).encode())
        h.update(x.tobytes())
    return h.hexdigest()


def mask(image, keep):
    return np.where(keep.reshape(image.shape), image, 0.)


def frozen(item, *, with_design=False, with_filters=False):
    (task, site, records), ref, old = item
    if task[2] != 0:
        raise ValueError('controls only')
    image, cols, parts = D.scene(task)
    cfg, model = D.B.settings, D.B.S.model
    keep, _, _ = E.R.T.S.layout(model, D.B.grid[site], cfg['widths'], cfg['axes'])
    hidden = np.where(keep.reshape(image.shape), image, np.nan)
    masked = mask(image, keep)
    np.testing.assert_array_equal(masked, mask(hidden, keep))
    x, peak, k, held, var, prior, source, op, cov, _, small = E.exterior(masked, site, records)
    np.testing.assert_array_equal(k, keep)
    grid = np.asarray(records[-1]['grid'])
    F.close(grid[0], D.B.grid[site])
    if (ref['wide_pixels'] != held.sum() or ref['target_pixels'] != small.sum()
            or old['dimension'] != held.sum() or np.any(cols[:, 2])):
        raise ValueError('changed control support or injection')
    _, cubic, fit = E.templates(x, peak, keep, var, masked.ravel(), site, records[-1])
    D.B.D.check(fit, ref['fit'])
    lower = np.linalg.cholesky(cov)
    def white(v):
        return solve_triangular(lower, v, lower=True)
    def residual(v):
        return white(v[held] - op @ v[keep])
    templates = residual(cubic)
    y, mu = cols[:, 0], cols[:, 1]
    observed = residual(y)
    noiseless = white(mu[held] - op @ y[keep])
    native = [float(v @ v) for v in (observed, noiseless)]
    F.close(native, [old[k][0] for k in ('observed','noiseless')])
    bank = ref['maps']['wide_cubic']
    energy = np.sum(templates**2, axis=0)
    F.close(energy, bank['energy'])
    F.close(residual(cols[:, 1:]).T @ templates, bank['terms'])
    F.close(observed @ templates - .5*energy, bank['scores'])
    sky = float(model.f.sky)
    blur = model.blur.tocsr()
    optics = digest(blur.shape, blur.indptr, blur.indices, blur.data)
    bound = (x[:12] <= model.lo[:12]+1e-9) | (x[:12] >= model.hi[:12]-1e-9)
    if bool(bound.any()) != records[1]['fit']['final']['lens_bound']:
        raise ValueError('different fit bounds')
    state = dict(stream=task[3], digest=task[4], fit=records[2]['digest'], peak=float(peak),
                 weights=np.quantile(1/var[keep], [0,.5,1]).tolist(),
                 bound=np.flatnonzero(bound).tolist(), native=native)
    extra = {}
    if with_filters:
        extra.update(cov=cov, raw=cubic[held] - op @ cubic[keep])
    if with_design:
        _, _, jac = E.D.P.C.operators(model,x,peak)
        extra = dict(source=source, peak=peak, var=var, prior=prior, jac=jac, x=x, parts=parts)
    return dict(keep=keep, held=held, mean=mu, sky=sky, grid=grid, optics=optics, op=op, **extra,
                y=y, lower=lower, templates=templates, scores=bank['scores'], state=state)


def measure(pair):
    a, b = (frozen(item) for item in pair)
    F.matched(a, b)
    task, site, _ = pair[0][0]
    e, h, mu = a['keep'], a['held'], a['mean']
    sd = np.sqrt(abs(mu) + a['sky']**2)
    result = F.cross(np.stack([a['op'], b['op']]), np.stack([a['y'][e], b['y'][e]]),
                     mu[e], mu[h], sd[e], sd[h])
    banks = [F.project(s['lower'], s['templates'], sd[h], s['y'][h]-mu[h],
                       result, i, s['scores']) for i, s in enumerate((a, b))]
    z = dict(site=site, states=[a['state'], b['state']], pixels=int(h.sum()), sky=a['sky'],
             support=digest(e, h), optics=a['optics'], grid=digest(a['grid']), mean=digest(mu),
             banks=banks, **result)
    return dict(galaxy=task[1]['galaxy'], records=[z])


if __name__ == '__main__':
    D.run(*inputs(), PATH, __file__, measure, E.R.T.R.P.M.setup)
