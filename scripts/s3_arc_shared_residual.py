"""D-403. Attribute signed disagreements on the existing development disks."""
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_arc_exterior_warning_report as V

E, D, A = V.E, V.D, V.E.A
PATH = ROOT / 'results/p6/s3_arc_shared_residual_v1.json'


def inputs():
    cfg, jobs, seed = E.inputs()
    rows = V.R.X.S.pinned(E, V.PIN, seed)
    if D.B.D.archive(D.read_results(E.PATH), E.__file__, seed) != cfg:
        raise ValueError('changed warning configuration')
    cfg = dict(cfg, warning_parent=D.file_sha256(E.PATH),
               decomposition='positive held smooth residual, direct injection, direct held noise',
               agreement='uncentered cosine, pooled held pixels of both fits')
    return cfg, list(zip(jobs, rows, strict=True)), seed


def cosine(left, right):
    u, v = np.asarray(left), np.asarray(right)
    if u.shape != v.shape or not u.size or not np.isfinite([u, v]).all():
        raise ValueError('invalid pixel residual')
    norm = np.linalg.norm(u)*np.linalg.norm(v)
    return float(u.ravel() @ v.ravel()/norm) if norm else None


def close(x, y):
    np.testing.assert_allclose(x, y, rtol=1e-7, atol=1e-7, equal_nan=False)


def split(held, exterior, mu, op, cov, template):
    """Columns are observed counts, smooth light, injection and noise."""
    if (held.shape[1] != 4 or exterior.shape[1] != 4 or mu.shape != held[:, 0].shape
            or not np.isfinite(mu).all()):
        raise ValueError('invalid held inputs')
    for block in (held, exterior):
        close(block[:, 0], block[:, 1:].sum(axis=1))
    signed = held[:, 1:] - op @ exterior[:, 1:]
    positive = np.column_stack((held[:, 1]-mu, held[:, 2:]))
    weights = np.linalg.solve(cov, template)
    energy = (weights*template).sum(axis=0)
    if not np.isfinite(energy).all() or np.any(energy <= 0):
        raise ValueError('invalid energy')
    q = positive.T @ weights
    w = (mu - op @ exterior[:, 0]) @ weights
    close(q.sum(axis=0), (held[:, 0]-mu) @ weights)
    close(q.sum(axis=0)+w, (held[:, 0]-op @ exterior[:, 0]) @ weights)
    return signed.T @ weights, q, w, energy, signed[:, 0], positive[:, 0]


def prepare(item, *, include_fields=False):
    ((pair, _), parent), warning = item
    z, = parent['records']
    old, = warning['records']
    site = z['site']
    if (any(parent[k] != warning[k] for k in ('galaxy', 'scene', 'digests')) or
            any(z[k] != old[k] for k in ('identity', 'site', 'mean'))):
        raise ValueError('mismatched parent')
    for i, (job, row) in enumerate(pair):
        if (A.B.A.key(job) != (parent['galaxy'], site, parent['scene'], i)
                or row['digest'] != parent['digests'][i]):
            raise ValueError('changed exposure')
    cfg, m = D.B.settings, D.B.S.model
    meta, center = cfg['meta']['base'], D.B.grid[site]
    grid = E.trial_grid(m, center, meta['config']['localization'])
    e, _, _ = E.arc_sector_error.layout(m, center, cfg['widths'], cfg['axes'])
    h = A.H.E.eligible(m.blur, e)
    A.H.U.support(A.H.L.blur, e, h)
    if z['identity'] != dict(e=A.digest(e), h=A.digest(h), grid=A.digest(grid)):
        raise ValueError('changed grid or mask')
    spec = meta['config']['scan']
    kw = E.arc_scale.halo(D.B.S.S.cosmo, spec['mass']*meta['fraction'],
                          spec['concentration'], spec['truncation'])
    lens = E.arc_scale.TNFW()
    fields = [lens.derivatives(m.f.x, m.f.y, center_x=u, center_y=v, **kw) for u, v in grid]
    images = [D.scene(job[0][0][0]) for job, _ in pair]
    counts = np.stack([E.visible(im, e) for im, _, _ in images])
    frozen, fits = E.predict(m, counts, e, h, fields)
    if A.digest(counts) != old['exterior']:
        raise ValueError('changed exterior')
    for f, (job, _) in zip(fits, pair, strict=True):
        if f['digest'] != job[0][0][2][2]['digest']:
            raise ValueError('changed fit')
        D.B.D.check(f['fit'], job[0][1]['records'][0]['fit'])
    mean = (images[0][1]+images[1][1])/2
    if A.digest(mean[:, 0]) != z['mean']:
        raise ValueError('changed measurements')
    np.testing.assert_array_equal(images[0][1][:, 1:3], images[1][1][:, 1:3])
    prepared = parent, z, old, frozen, fits, mean, h, e
    return (*prepared, fields) if include_fields else prepared


def measure(item):
    parent, z, old, frozen, fits, mean, h, e = prepare(item)
    site = z['site']
    arms = {}
    for a in E.C.ARMS:
        ref = old['arms'][a]
        for k in ('projection', 'energy', 'warning'):
            close(frozen[a][k], ref[k])
        left, right, terms = [], [], []
        for i, f in enumerate(fits):
            op, cov = f['models'][a]
            t = f['bank'][h]-op @ f['bank'][e]
            s, q, w, energy, u, v = split(mean[h], mean[e], f['mu'], op, cov, t)
            signed = np.asarray(z['scores'][a][i]['terms'])
            close(s, signed[:3])
            close(energy, -2*signed[-1])
            close(w, ref['projection'][i])
            close(q.sum(axis=0), signed[:3].sum(axis=0)-w)
            left.append(u)
            right.append(v)
            terms.append(q.tolist())
        arms[a] = dict(held_terms=terms, cosine=cosine(left, right))
    result = dict(site=site, mean=z['mean'], identity=z['identity'], arms=arms)
    return dict(galaxy=parent['galaxy'], scene=parent['scene'], digests=parent['digests'],
                records=[result])


if __name__ == '__main__':
    D.run(*inputs(), PATH, __file__, measure, A.H.E.R.setup)
