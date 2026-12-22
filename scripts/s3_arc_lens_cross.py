"""D-414. Cross control and injection predictions at frozen scene filters."""
import argparse
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_arc_positive_response_report as A

D, U, X = A.D, A.F.U, A.X
PAIRS = ('A', 'B')
METHODS = ('joint', 'signed')


def path(batch):
    return ROOT / f'results/p6/s3_arc_lens_cross_v1_{batch}.json'


def additions(batch):
    if batch not in range(2 * len(PAIRS)):
        raise ValueError('invalid batch')
    return dict(batch414=batch, pair414=PAIRS[batch % len(PAIRS)],
                parent411=[D.file_sha256(A.F.path(i)) for i in range(A.F.BATCHES)],
                labels414=['control prediction','injected prediction','direct injection'],
                methods414=list(METHODS))


def inputs(batch):
    extra = additions(batch)
    refs = {r['site']:r['fits'] for r in A.records()}
    cfg, work, seed = U.inputs(batch // len(PAIRS))
    groups = {}
    for job in work:
        row = job[1]
        rec, = row['records']
        site = f"{row['galaxy']}/{rec['site']}"
        group = groups.setdefault(site, {})
        if row['scene'] in group:
            raise ValueError('duplicate scene')
        group[row['scene']] = job
    jobs = []
    for site, group in groups.items():
        if set(group) != {0,1}:
            raise ValueError('incomplete pair')
        name = extra['pair414']
        jobs.append((site, name, [group[k] for k in (0,1)], [f[name] for f in refs[site]]))
    return dict(cfg, **extra), jobs, seed


def restore(data, name, index):
    fit, _, _, signed = U.restore(data, name, index)
    _, _, e, h, *_ = data
    op, cov = fit['models']['Cubic']
    bank = fit['bank']
    templates = [bank[h] - matrix @ bank[e] for matrix in (op, signed)]
    return fit['mu'], cov, templates


def project(filters, base, signal):
    """Only the subtracted prediction changes across rows of the projection."""
    residuals = [base - f[0] for f in filters]
    if len(filters) != 2 or not np.isfinite([base, signal, *residuals]).all():
        raise ValueError('invalid matched light')
    parts = np.column_stack([*residuals, signal])
    cells = []
    for i, (_, cov, templates) in enumerate(filters):
        observed = residuals[i] + i * signal
        row = {}
        for method, t in zip(METHODS, templates, strict=True):
            # The three columns are alternate inputs, not additive components.
            raw, energy = X.E.project(t, cov, observed)
            q = (np.linalg.solve(cov,t).T @ parts).T
            for col, v in zip(parts.T, q, strict=True):
                alt, norm = X.E.project(t, cov, col)
                A.P.S.close(v, alt)
                A.P.S.close(energy, norm)
            A.P.S.close(raw, q[i] + i*q[2])
            row[method] = dict(q=q.tolist(), energy=energy.tolist(), observed=raw.tolist())
        cells.append(row)
    return cells


def validate(cell, i, old):
    for method in METHODS:
        z = cell[method]
        q = np.array(z['q'])
        if q.shape != (3,len(z['energy'])) or not np.isfinite(q).all():
            raise ValueError('invalid crossed projections')
        own = dict(z, q=[z['q'][i], (i*q[2]).tolist(), np.zeros_like(q[0]).tolist()])
        D.B.D.check(own,old['terms'][method])


def measure(job):
    site, name, jobs, refs = job
    data = [U.scene(j) for j in jobs]
    a, mean, e, h, *_ = data[0]
    b, injected, ei, hi, *_ = data[1]
    if (any(a[k] != b[k] for k in ('identity','site','image_id','smooth'))
            or site != f"{jobs[0][1]['galaxy']}/{a['site']}"):
        raise ValueError('scene mismatch')
    for x,y in ((e,ei),(h,hi),(mean[:,1],injected[:,1])):
        np.testing.assert_array_equal(x,y)
    np.testing.assert_array_equal(mean[:,2],0.)
    records = []
    for k, (u,v) in enumerate(zip(a['streams'][name], b['streams'][name], strict=True)):
        if u['key'] != v['key'] or u['normals'] != v['normals']:
            raise ValueError('different noise')
        fits = [restore(d, name, k) for d in data]
        cells = project(fits,mean[h,1],injected[h,2])
        for i, cell in enumerate(cells):
            validate(cell, i, refs[i][k])
        records.append(dict(key=u['key'], normals=u['normals'], filters=cells))
        del fits
        print(site, name, k, 'checked', flush=True)
    z = dict(site=site, identity=a['identity'], smooth=a['smooth'], exposures=records)
    return dict(galaxy=jobs[0][1]['galaxy'], records=[z])


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('batch',type=int)
    batch = parser.parse_args().batch
    dest = path(batch)
    if dest.exists():
        raise FileExistsError(dest)
    D.run(*inputs(batch),dest,__file__,measure,X.A.H.E.R.setup)
