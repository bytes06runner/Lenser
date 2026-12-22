"""Independently whiten every D-404 component, including both hybrid cells."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import sys

import numpy as np
from scipy.linalg import solve_triangular

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_arc_shared_transfer_report as Q

T, S = Q.T, Q.S


def verify(job):
    (item, _), archive = job
    parent, z, _, _, fits, mean, h, e = S.prepare(item)
    record, = archive['records']
    if (any(archive[k] != parent[k] for k in ('scene', 'galaxy', 'digests'))
            or z['site'] != record['site'] or z['identity'] != record['identity']
            or z['mean'] != record['mean'] or S.A.digest(mean[:, 1]) != record['smooth']):
        raise ValueError('inconsistent scene')
    if bool(np.any(mean[:, 2])) != bool(parent['scene']):
        raise ValueError('wrong injection')
    for i, f in enumerate(fits):
        columns = np.column_stack([mean[h, 1]-f['mu'], mean[h, 2], mean[h, 3]])
        for w, name in T.BASES.items():
            chol = np.linalg.cholesky(f['models'][name][1])
            y = solve_triangular(chol, columns, lower=True)
            for a, src in T.BASES.items():
                bank = f['bank']
                x = solve_triangular(chol, bank[h]-f['models'][src][0] @ bank[e], lower=True)
                ref = record['cells'][a+w][i]
                S.close(y.T @ x, ref['q'])
                S.close(np.sum(x*x, axis=0), ref['energy'])
    return (archive['galaxy'], record['site']), archive['scene'], record['smooth']


def run():
    cfg, jobs, seed = T.inputs()
    rows = Q.V.R.X.S.pinned(T, Q.PIN, seed)
    if Q.D.B.D.archive(Q.D.read_results(T.PATH), T.__file__, seed) != cfg:
        raise ValueError('changed producer configuration')
    pairs = {}
    with ProcessPoolExecutor(4, initializer=S.A.H.E.R.setup, initargs=(cfg,)) as pool:
        for key, scene, digest in pool.map(verify, zip(jobs, rows, strict=True)):
            if scene in pairs.setdefault(key, {}):
                raise ValueError('duplicate scene')
            pairs[key][scene] = digest
    if any(set(d) != {0, 1} or d[0] != d[1] for d in pairs.values()):
        raise ValueError('different smooth targets')
    print(f'Whitened components and energies agree on {len(rows)} scenes across '
          f'{len(T.CELLS)} cells. Smooth targets match on {len(pairs)} pairs.')


if __name__ == '__main__':
    run()
