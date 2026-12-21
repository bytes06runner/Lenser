"""D-385. Cross the fitted operators of matched development exposures."""
from hashlib import sha256
from itertools import product
from pathlib import Path
import sys

import numpy as np
from scipy.linalg import solve_triangular

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_arc_paired_regions as B

D, H, P = B.D, B.H, B.A.P
PATH = ROOT/'results/p6/s3_arc_anchor_effects_v1.json'
PIN = '8b1874f793f8403519c3c5b35e6671ac38825616'
ARMS = tuple(map(''.join, product('AB', repeat=3)))
FACTORS = ('O', 'C', 'T')
TERMS = ('smooth', 'signal', 'noise', 'penalty')


def inputs():
    plan, jobs, seed = B.inputs()
    doc = D.read_results(B.PATH)
    sha = D.file_sha256(B.PATH)
    if (sha != D.B.D.committed_sha(PIN, str(B.PATH.relative_to(ROOT)))
            or not doc['results']['complete'] or D.B.D.archive(doc, B.__file__, seed) != plan):
        raise ValueError('invalid paired regions archive')
    pairs = {}
    for ((job, mate), prior), row in zip(jobs, doc['results']['rows'], strict=True):
        g, site, scene, stream = B.A.key(job)
        rec, = row['records']
        if ((g, site, scene, stream) != (row['galaxy'], rec['site'], row['scene'], row['stream'])
                or mate[4] != rec['mate'] or row['digest'] != prior['digest']
                or row['digest'] != job[1]['digest']):
            raise ValueError('changed exposure')
        group = pairs.setdefault((g, site, scene), {})
        if stream in group:
            raise ValueError('duplicate anchor')
        group[stream] = job, row
    work = []
    for group in pairs.values():
        if set(group) != {0, 1}:
            raise ValueError('missing anchor')
        for u in group:
            if group[u][1]['records'][0]['mate'] != group[1-u][1]['digest']:
                raise ValueError('wrong mate')
        work.append((group[0], group[1]))
    plan.update(regions_sha256=sha, factors=list(FACTORS), signs=list(TERMS),
                interventions=list(ARMS), measurement='common arithmetic mean')
    return plan, work, seed


def digest(x):
    return sha256(np.ascontiguousarray(x).tobytes()).hexdigest()


def extract(job, *, recover=None, observe_fit=None):
    task, site, records = job[0][0]
    image, cols, _ = D.scene(task)
    grid = np.asarray(records[-1]['grid'])
    captured = {}

    def prepare(source, prior, e, h, data, var, op, cov):
        np.testing.assert_array_equal(data, image.ravel())
        if recover is not None:
            captured['blocks'] = recover(source, prior, e, h, data, var, cov)

        def save(values, shot, keep, held, prediction, projected, noise):
            np.testing.assert_array_equal(values[:, -2:], cols[:, 2:])
            if len(grid) != values.shape[1]-2:
                raise ValueError('unexpected grid width')
            captured.update(e=e, h=h, O=op, C=cov, T=values[:, :-2].copy(),
                            shot=shot, grid=grid, cols=cols)
            return {}

        return save

    H.replay(job, None, native_only=True, prepare=prepare, observe_fit=observe_fit)
    return captured


def common(a, b):
    for key in ('e', 'h', 'grid', 'shot'):
        np.testing.assert_array_equal(a[key], b[key])
    if np.any(a['e'] & a['h']) or not np.all(a['shot'] > 0):
        raise ValueError('invalid support or variance')
    x, y = a['cols'], b['cols']
    np.testing.assert_array_equal(x[:, 1:3], y[:, 1:3])
    mean = (x[:, 0]+y[:, 0])/2
    np.testing.assert_array_equal(mean, (y[:, 0]+x[:, 0])/2)
    terms = (x[:, 1:]+y[:, 1:])/2
    np.testing.assert_allclose(terms.sum(axis=1), mean, rtol=1e-9, atol=1e-8)
    return mean, terms


def project(op, cov, templates, e, h, mean, terms):
    u = templates[h]-op@templates[e]
    r = mean[h]-op@mean[e]
    lower = np.linalg.cholesky(cov)
    t = solve_triangular(lower, u, lower=True)
    y = solve_triangular(lower, terms[h]-op@terms[e], lower=True)
    parts = np.vstack((y.T@t, -.5*(t*t).sum(axis=0)))
    score = t.T@solve_triangular(lower, r, lower=True)+parts[-1]
    # Independent solve in the original detector coordinates.
    w = np.zeros_like(templates, dtype=float)
    w[h] = np.linalg.solve(cov, u)
    w[e] = -op.T@w[h]
    penalty = -.5*(templates*w).sum(axis=0)
    np.testing.assert_allclose(parts, np.vstack((terms.T@w, penalty)), rtol=1e-7, atol=1e-7)
    np.testing.assert_allclose(score, w.T@mean+penalty, rtol=1e-7, atol=1e-7)
    np.testing.assert_allclose(score, parts.sum(axis=0), rtol=1e-7, atol=1e-7)
    return dict(scores=score.tolist(), terms=parts.tolist()), w


def cross(a, b):
    mean, terms = common(a, b)
    fits = {'A':a, 'B':b}
    arms, ends = {}, {}
    for arm in ARMS:
        op, cov, bank = (fits[u][f] for u, f in zip(arm, FACTORS, strict=True))
        arms[arm], w = project(op, cov, bank, a['e'], a['h'], mean, terms)
        if arm in ('AAA', 'BBB'):
            ends[arm] = w*np.sqrt(a['shot'][:, None]/2)
    x, y = ends['AAA'], ends['BBB']
    delta = (y-x).T@(y-x)
    xy = x.T@y
    np.testing.assert_allclose(delta, x.T@x+y.T@y-xy-xy.T, rtol=1e-7, atol=1e-8)
    identity = {k:digest(a[k]) for k in ('e', 'h', 'grid')}
    return dict(identity=identity, mean=digest(mean), arms=arms, delta=P.packed(delta))


def measure(item):
    a, b = [extract(job) for job, _ in item]
    result = cross(a, b)
    rows = [r for _, r in item]
    for tag, (job, row) in zip(('AAA','BBB'), item, strict=True):
        arm = result['arms'][tag]
        ref = row['records'][0]['scores']['full']
        native = job[1]['records'][0]['arms']['native']
        np.testing.assert_allclose(arm['scores'], ref, rtol=1e-7, atol=1e-7)
        for k in (0,1):
            np.testing.assert_allclose(arm['terms'][k], native['terms'][k][:-1], rtol=1e-7, atol=1e-7)
        np.testing.assert_allclose(arm['terms'][3], -.5*np.array(native['energy'][:-1]), rtol=1e-7, atol=1e-7)
    if not rows[0]['scene']:
        for arm in result['arms'].values():
            np.testing.assert_array_equal(arm['terms'][1], np.zeros(len(a['grid'])))
    result['site'] = rows[0]['records'][0]['site']
    return dict(galaxy=rows[0]['galaxy'], scene=rows[0]['scene'],
                digests=[r['digest'] for r in rows], records=[result])


if __name__ == '__main__':
    D.run(*inputs(), PATH, __file__, measure, H.E.R.setup)
