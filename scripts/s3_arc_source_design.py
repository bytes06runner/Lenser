"""D-387. Cross source mapping, exterior peak and fitted exterior precision."""
from itertools import product
from pathlib import Path
import sys

import numpy as np
from scipy import sparse
from scipy.sparse.linalg import splu

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_arc_anchor_covariance as X
from lenser import arc_prediction, source_grid

A, D = X.A, X.D
PIN = '2e6fca80870aecdcc9496b0c56a590dcfbf11f6d'
PATH = ROOT/'results/p6/s3_arc_source_design_v1.json'
CODES = tuple(map(''.join, product('AB', repeat=5)))  # M G p W L


def inputs():
    cfg, jobs, seed = X.inputs()
    parent = D.read_results(X.PATH)
    sha = D.file_sha256(X.PATH)
    if (sha != D.B.D.committed_sha(PIN, str(X.PATH.relative_to(ROOT)))
            or not parent['results']['complete'] or D.B.D.archive(parent, X.__file__, seed) != cfg):
        raise ValueError('changed D-386 archive')
    cfg.update(source_parent=sha, source_order='M G peak W L', source_codes=list(CODES),
               grouping='OT / ML / design,W / geometry,peak')
    return cfg, list(zip(jobs, parent['results']['rows'], strict=True)), seed


def check_matrix(actual, expected):
    if actual.shape != expected.shape:
        raise ValueError('matrix dimensions changed')
    np.testing.assert_allclose((actual-expected).data, 0., rtol=0., atol=1e-10)


def fingerprint(matrix):
    m = matrix.tocsr(copy=True)
    m.sum_duplicates()
    m.sort_indices()
    return [A.digest(v) for v in (m.indptr, m.indices, m.data)]


def extract(job):
    info = {}

    def observe(x, peak):
        info.update(x=x.copy(), peak=float(peak))

    def recover(source, prior, e, h, data, var, cov):
        model = D.B.S.model
        x, peak = info['x'], info['peak']
        if peak != data[e].max() or not peak > 0 or x[12] != 0:
            raise ValueError('changed exterior units or non-null fit')
        u, v = model.rays(x, np.zeros_like(model.fields[0]))[:2]
        hats = source_grid.hats(u, v, model.n, model.step)
        check_matrix(source, (model.blur @ hats)*peak)
        check_matrix(prior, arc_prediction.precision(model.n, model.cfg['smooth_width']))
        np.testing.assert_allclose(var, model.f.sky**2+abs(source@x[13:]))
        info.update(axes=dict(nodes=model.n, step=model.step, sky=model.f.sky,
                              optics=fingerprint(model.blur), prior=fingerprint(prior),
                              pixel_xy=[A.digest(z) for z in (model.f.x, model.f.y)]),
                    rays=[A.digest(u), A.digest(v)], variance=A.digest(var[e]))
        blocks, _ = X.recover(source, prior, e, h, data, var, cov)
        return dict(source=source, prior=prior, variance=var[e], peak=peak, blocks=blocks)

    fit = A.extract(job, recover=recover, observe_fit=observe)
    del info['x']
    fit['info'] = info
    return fit


def conditional(design, prior, e, h, variance, peak):
    """The count-coordinate solve uses a rescaled prior and independent covariance sum."""
    if (e.dtype != bool or h.dtype != bool or np.any(e & h) or not e.any() or not h.any()
            or variance.shape != (int(e.sum()),) or not np.all(variance > 0)
            or not np.isfinite(variance).all() or not 0 < peak < np.inf):
        raise ValueError('invalid conditioning')
    x, held = design[e], design[h]
    def solve(x, held, p):
        k = (p + x.T@sparse.diags(1/variance)@x).tocsc()
        rhs = held.T.toarray()
        z = splu(k, permc_spec='MMD_AT_PLUS_A').solve(rhs)
        if not np.isfinite(z).all() or np.linalg.norm(k@z-rhs) > 1e-7*np.linalg.norm(rhs):
            raise ValueError('unstable source solve')
        return z
    s = held @ solve(x, held, prior)
    np.testing.assert_allclose(s, s.T, rtol=1e-7, atol=1e-5)
    s = (s+s.T)*.5
    pc = prior/(peak**2)
    z = solve(x/peak, held/peak, pc)
    noise = (x/peak@z)/np.sqrt(variance[:, None])
    check = noise.T@noise + z.T@(pc@z)
    np.testing.assert_allclose(s, check, rtol=1e-7, atol=1e-5)
    eigen = np.linalg.eigvalsh(s)
    if eigen[0] < -100*np.finfo(float).eps*len(s)*max(1., eigen[-1]):
        raise ValueError('negative source variance')
    return s, float(np.max(abs(s-check)))


def cross(a, b, fixed, parent):
    states = {key: fit['blocks'] for key, fit in zip('AB', (a, b))}
    if a['info']['axes'] != b['info']['axes']:
        raise ValueError('incompatible coordinate systems')
    check_matrix(states['A']['prior'], states['B']['prior'])
    source, errors = {}, {}
    # Both physical endpoints must close before any hybrid is scored.
    for key in sorted(A.ARMS, key=lambda k: len(set(k))):
        g, p, w = (states[i] for i in key)
        design = g['source']*(p['peak']/g['peak'])
        s, errors[key] = conditional(design, g['prior'], a['e'], a['h'], w['variance'], p['peak'])
        if len(set(key)) == 1:
            np.testing.assert_allclose(s, g['blocks'][1], rtol=1e-7, atol=1e-7)
        source[key] = s
    maps = {k: {} for k in X.CONTEXTS}
    cond = {}
    for code in CODES:
        m, g, p, w, l = code
        cov = states[m]['blocks'][0]+source[g+p+w]+states[l]['blocks'][2]
        out, _, cond[code] = X.evaluate(fixed, cov)
        for k, row in out.items():
            if g == p == w:
                old = parent[k][m+g+l]
                for name in ('scores', 'terms'):
                    np.testing.assert_allclose(row[name], old[name], rtol=1e-7, atol=1e-7)
                np.testing.assert_array_equal(np.argsort(row['scores']), np.argsort(old['scores']))
            maps[k][code] = row
    return dict(maps=maps, conditions=cond, errors=errors)


def measure(item):
    (pair, base), parent = item
    z, = parent['records']
    old, = base['records']
    if (any(parent[k] != base[k] for k in ('galaxy','scene','digests'))
            or any(z[k] != old[k] for k in ('site','mean','identity'))):
        raise ValueError('wrong parent')
    for i, (job, row) in enumerate(pair):
        if (row['digest'] != parent['digests'][i] or
                A.B.A.key(job) != (parent['galaxy'], z['site'], parent['scene'], i)):
            raise ValueError('changed exposure')
    a, b = [extract(job) for job, _ in pair]
    mean, terms = A.common(a,b)
    if z['mean'] != A.digest(mean) or z['identity'] != {k:A.digest(a[k]) for k in ('e','h','grid')}:
        raise ValueError('changed measurement or support')
    result = cross(a, b, X.fixed(a,b,mean,terms), z['maps'])
    if not parent['scene']:
        for cells in result['maps'].values():
            for arm in cells.values():
                np.testing.assert_array_equal(arm['terms'][1], np.zeros(len(a['grid'])))
    result.update(site=z['site'], mean=z['mean'], identity=z['identity'], fits=[a['info'],b['info']])
    return dict(galaxy=parent['galaxy'], scene=parent['scene'], digests=parent['digests'], records=[result])


if __name__ == '__main__':
    D.run(*inputs(), PATH, __file__, measure, X.H.E.R.setup)
