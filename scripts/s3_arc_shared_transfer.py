"""D-404. Cross halo transfer and covariance within each frozen exterior fit."""
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_arc_shared_residual_report as R

S, E, D, V = R.S, R.E, R.D, R.V
PATH = ROOT / 'results/p6/s3_arc_shared_transfer_v1.json'
CELLS = ('NN', 'CN', 'NC', 'CC')
BASES = {'N': 'Native', 'C': 'Cubic'}


def inputs():
    cfg, jobs, seed = S.inputs()
    rows = V.R.X.S.pinned(S, R.PIN, seed)
    if D.B.D.archive(D.read_results(S.PATH), S.__file__, seed) != cfg:
        raise ValueError('changed D-403 configuration')
    cfg = dict(cfg, residual_parent=D.file_sha256(S.PATH), cells=list(CELLS),
               factors='first transferred pattern, second covariance',
               residual='same positive held prediction within each exposure fit')
    return cfg, list(zip(jobs, rows, strict=True)), seed


def solve(template, cov, observed, parts):
    """Project the observation directly, then check the truth decomposition."""
    if (not np.isfinite(cov).all() or not np.isfinite(template).all()
            or not np.isfinite(parts).all() or not np.isfinite(observed).all()
            or not np.allclose(cov, cov.T, rtol=1e-7, atol=1e-7)):
        raise ValueError('invalid products')
    raw, energy = E.project(template, cov, observed)
    w = np.linalg.solve(cov, template)
    q = parts.T @ w
    S.close(q.sum(axis=0), raw)
    return dict(q=q.tolist(), energy=energy.tolist(), observed=raw.tolist())


def cross(fit, held, exterior, mean):
    parts = mean[held, 1:].copy()
    parts[:, 0] -= fit['mu']
    observed = mean[held, 0]-fit['mu']
    bank = fit['bank']
    templates, covs = {}, {}
    for k, name in BASES.items():
        op, covs[k] = fit['models'][name]
        templates[k] = bank[held]-op @ bank[exterior]
    return {a+b: solve(templates[a], covs[b], observed, parts) for a, b in CELLS}


def components(pair):
    q = np.array([p['q'] for p in pair])
    en = np.array([p['energy'] for p in pair])
    raw = np.array([p['observed'] for p in pair])
    if q.ndim != 3 or q.shape[:2] != (2, 3) or q.shape[2] < 2 or en.shape != q[:, 0].shape:
        raise ValueError('invalid fit dimensions')
    if not np.isfinite(q).all() or not np.isfinite(en).all() or np.any(en <= 0):
        raise ValueError('invalid fit terms')
    S.close(q.sum(axis=1), raw)
    vals = q.mean(axis=0)/np.sqrt(en.mean(axis=0))
    S.close(vals.sum(axis=0), E.standardize(raw, en))
    return vals


def measure(job):
    item, ref = job
    parent, z, old, frozen, fits, mean, h, e = S.prepare(item)
    record, = ref['records']
    if (any(parent[k] != ref[k] for k in ('galaxy', 'scene', 'digests')) or
            any(z[k] != record[k] for k in ('site', 'mean', 'identity'))):
        raise ValueError('changed reference')
    cells = {k: [] for k in CELLS}
    for i, f in enumerate(fits):
        row = cross(f, h, e, mean)
        for k, name in BASES.items():
            signed = z['scores'][name][i]['terms']
            for field in ('projection', 'energy', 'warning'):
                S.close(frozen[name][field], old['arms'][name][field])
            end = row[k+k]
            S.close(end['q'], record['arms'][name]['held_terms'][i])
            S.close(end['energy'], -2*np.array(signed[-1]))
            S.close(end['observed'], np.sum(signed[:3], axis=0)-np.array(frozen[name]['projection'][i]))
        for key in cells:
            cells[key].append(row[key])
    for pair in cells.values():
        vals = components(pair)
        np.testing.assert_array_equal(vals, components(pair[::-1]))
        if not parent['scene']:
            np.testing.assert_array_equal(vals[1], 0.)
    out = dict(site=z['site'], identity=z['identity'], mean=z['mean'],
               smooth=S.A.digest(mean[:, 1]), cells=cells)
    return dict(galaxy=ref['galaxy'], scene=ref['scene'], digests=ref['digests'], records=[out])


if __name__ == '__main__':
    D.run(*inputs(), PATH, __file__, measure, S.A.H.E.R.setup)
