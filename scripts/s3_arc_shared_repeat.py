"""D-406. Conditional held-noise law after pooling two frozen fit directions."""
from pathlib import Path
import sys

import numpy as np
from scipy.linalg import solve_triangular

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_arc_covariance, s3_arc_shared_transfer_report as Q

T, S, D = Q.T, Q.S, Q.D
PATH = ROOT / 'results/p6/s3_arc_shared_repeat_v1.json'


def inputs():
    cfg, jobs, seed = T.inputs()
    rows = Q.V.R.X.S.pinned(T, Q.PIN, seed)
    if D.B.D.archive(D.read_results(T.PATH), T.__file__, seed) != cfg:
        raise ValueError('changed D-404 configuration')
    cfg = dict(cfg, transfer_parent=D.file_sha256(T.PATH), endpoints=['NN', 'CC'],
               draws=8192, noise='independent held Gaussian, same two-exposure mean per fit',
               stream='PCG64 SeedSequence(seed, spawn_key=(406, galaxy, site, scene, endpoint index))')
    return cfg, list(zip(jobs, rows, strict=True)), seed


def law(weights, energies, variance):
    w = np.asarray(weights)
    en = np.asarray(energies)
    if (w.ndim != 3 or w.shape[0] != 2 or en.shape != (2, w.shape[-1])
            or variance.shape != (w.shape[1],) or not np.isfinite(w).all()
            or not np.isfinite(en).all() or not np.isfinite(variance).all()
            or np.any(en <= 0) or np.any(variance <= 0)):
        raise ValueError('invalid noise model')
    pooled = w.mean(axis=0)/np.sqrt(en.mean(axis=0))
    sigma = pooled*np.sqrt(variance[:, None]/2)
    k = sigma.T @ sigma
    gap = np.diag(k)[:, None]+np.diag(k)[None, :]-2*k
    for j in range(len(k)):
        direct = ((pooled-pooled[:, [j]])**2).T @ (variance/2)
        np.testing.assert_allclose(gap[j], direct, atol=1e-10, rtol=1e-9)
    return pooled, k


def measure(job):
    (item, _), ref = job
    parent, z, _, _, fits, mean, h, e = S.prepare(item)
    record, = ref['records']
    if (any(parent[k] != ref[k] for k in ('galaxy', 'scene', 'digests'))
            or any(z[k] != record[k] for k in ('site', 'mean', 'identity'))
            or S.A.digest(mean[:, 1]) != record['smooth']):
        raise ValueError('changed scene or mask')
    clean = mean[h, 1]+mean[h, 2]
    variance = np.abs(clean)+D.B.S.model.f.sky**2
    laws = {}
    for key, name in T.BASES.items():
        pair = record['cells'][key+key]
        vals = T.components(pair)
        weights, energy, projected = [], [], []
        for f, expected in zip(fits, pair, strict=True):
            op, cov = f['models'][name]
            t = f['bank'][h]-op @ f['bank'][e]
            chol = np.linalg.cholesky(cov)
            x = solve_triangular(chol, t, lower=True)
            w = solve_triangular(chol.T, x, lower=False)
            S.close(w, np.linalg.solve(cov, t))
            weights.append(w)
            energy.append((x*x).sum(axis=0))
            S.close(energy[-1], expected['energy'])
            projected.append((clean-f['mu']) @ w)
        p, cov = law(weights, energy, variance)
        q, reverse = law(weights[::-1], energy[::-1], variance)
        np.testing.assert_array_equal(p, q)
        np.testing.assert_array_equal(cov, reverse)
        center = S.E.standardize(np.array(projected), np.array(energy))
        S.close(center, vals[0]+vals[1])
        S.close(mean[h, 3] @ p, vals[2])
        S.close(center+mean[h, 3] @ p, vals.sum(axis=0))
        laws[key+key] = dict(center=center.tolist(), covariance=cov.tolist())
    result = {k: record[k] for k in ('site', 'mean', 'identity', 'smooth')}
    result.update(laws=laws, variance=S.A.digest(variance))
    return dict(galaxy=ref['galaxy'], scene=ref['scene'], digests=ref['digests'], records=[result])


if __name__ == '__main__':
    D.run(*inputs(), PATH, __file__, measure, S.A.H.E.R.setup)
