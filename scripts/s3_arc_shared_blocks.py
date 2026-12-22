"""D-405. Isolate source and lens contributions to the D-404 weighting change."""
from pathlib import Path
import sys

import numpy as np
from scipy.linalg import solve_triangular

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_arc_covariance as C, s3_arc_shared_transfer_report as Q

T, S, D = Q.T, Q.S, Q.D
PATH = ROOT / 'results/p6/s3_arc_shared_blocks_v1.json'


def inputs():
    cfg, jobs, seed = T.inputs()
    rows = Q.V.R.X.S.pinned(T, Q.PIN, seed)
    if D.B.D.archive(D.read_results(T.PATH), T.__file__, seed) != cfg:
        raise ValueError('changed D-404 configuration')
    cfg = dict(cfg, transfer_parent=D.file_sha256(T.PATH),
               block_order='template, conditional source, lens increment',
               diagonal='shared held measurement variance per fit')
    return cfg, list(zip(jobs, rows, strict=True)), seed


def blocks(fit):
    values, info = {}, {}
    for key, name in T.BASES.items():
        values[key], info[key] = C.split(fit['models'][name][1], fit['within'][name],
                                         fit['variance'])
    np.testing.assert_array_equal(values['N'][0], values['C'][0])
    return values, info


def evaluate(fit, h, e, mean):
    parts = mean[h, 1:].copy()
    parts[:, 0] -= fit['mu']
    observed = mean[h, 0]-fit['mu']
    base, info = blocks(fit)
    ts = {k: fit['bank'][h]-fit['models'][name][0] @ fit['bank'][e]
          for k, name in T.BASES.items()}
    cells, condition = {}, {}
    for source, lens in T.CELLS:
        cov = base['N'][0]+base[source][1]+base[lens][2]
        if source == lens:
            S.close(cov, fit['models'][T.BASES[source]][1])
        chol = np.linalg.cholesky(cov)
        eig = np.linalg.eigvalsh(cov)
        if eig[0] <= 0 or not np.isfinite(eig).all():
            raise ValueError('invalid covariance')
        condition[source+lens] = float(eig[-1]/eig[0])
        y = solve_triangular(chol, parts, lower=True)
        for pat, t in ts.items():
            x = solve_triangular(chol, t, lower=True)
            v = T.solve(t, cov, observed, parts)
            S.close(v['q'], y.T @ x)
            cells[pat+source+lens] = v
    return cells, dict(blocks=info, condition=condition)


def measure(job):
    (item, _), ref = job
    parent, z, old, frozen, fits, mean, h, e = S.prepare(item)
    record, = ref['records']
    if (any(parent[k] != ref[k] for k in ('galaxy', 'scene', 'digests')) or
            any(z[k] != record[k] for k in ('site', 'mean', 'identity'))
            or record['smooth'] != S.A.digest(mean[:, 1])
            or bool(np.any(mean[:, 2])) != bool(parent['scene'])):
        raise ValueError('different scene or mask')
    cells, checks = {}, []
    for i, f in enumerate(fits):
        row, info = evaluate(f, h, e, mean)
        checks.append(info)
        for key, v in row.items():
            pat, source, lens = key
            if source == lens:
                for field in ('q', 'energy', 'observed'):
                    S.close(v[field], record['cells'][pat+source][i][field])
            cells.setdefault(key, []).append(v)
    for pair in cells.values():
        np.testing.assert_array_equal(T.components(pair), T.components(pair[::-1]))
    result = {k: record[k] for k in ('site', 'mean', 'identity', 'smooth')}
    result.update(cells=cells, checks=checks)
    return dict(galaxy=ref['galaxy'], scene=ref['scene'], digests=ref['digests'], records=[result])


if __name__ == '__main__':
    D.run(*inputs(), PATH, __file__, measure, S.A.H.E.R.setup)
