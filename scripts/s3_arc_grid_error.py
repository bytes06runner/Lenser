"""D-365. Test exterior-only predictions of reconstruction errors on D-361 disks."""
from pathlib import Path
import sys

import numpy as np
from scipy.linalg import solve_triangular

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_arc_eligible as E, s3_arc_origin_shift as O
from lenser import arc_grid_error as G, arc_context as C
from lenser.source_grid import hats

D = E.D
PATH = ROOT / 'results/p6/s3_arc_grid_error_v1.json'
FRAMES = 256


def inputs():
    plan, jobs, seed = E.inputs()
    doc = D.read_results(E.PATH)
    if not doc['results']['complete'] or D.B.D.archive(doc, E.__file__, seed) != plan:
        raise ValueError('invalid eligible archive')
    plan.update(eligible_sha256=D.file_sha256(E.PATH), origins=O.OFFSETS,
                frames=FRAMES, frame_seed='dataset seed, galaxy, disk', fit_grid='signed exterior')
    return plan, [(job, row, seed) for job, row in zip(jobs, doc['results']['rows'], strict=True)], seed


def forecast(image, site, records):
    m = D.B.S.model
    cfg = D.B.settings
    exterior, _, _ = E.R.T.S.layout(m, D.B.grid[site], cfg['widths'], cfg['axes'])
    masked = np.where(exterior.reshape(image.shape), image, 0.)
    x, peak, keep, held, var, prior, src, op, cov, _, small = E.exterior(masked, site, records)
    np.testing.assert_array_equal(exterior, keep)
    lower = np.linalg.cholesky(cov)
    y = masked.ravel()
    designs = []
    for offset in O.OFFSETS:
        shifted = O.shift(x, offset, m.step)
        u, v, *_ = m.rays(shifted, np.zeros_like(m.fields[0]))
        designs.append((m.blur @ hats(u, v, m.n, m.step)).tocsr() * peak)
    operators = [G.light_operator(a, prior, keep, held, var) for a in designs]
    # Check phase zero against the independent source-only covariance solve.
    reference = C.predict(src, prior, keep, held, y, var)[0]
    np.testing.assert_allclose(operators[0](y[keep]), reference, atol=1e-6, rtol=1e-7)
    q, b, response = G.predict(operators, lower, keep, y)
    q2, b2, _ = G.predict(operators, lower, keep, np.where(keep, y, np.nan))
    np.testing.assert_array_equal(b, b2)
    np.testing.assert_array_equal(q, q2)

    def white(v):
        return solve_triangular(lower, v, lower=True)

    def residual(v):
        return white(v[held] - op @ v[keep])

    _, cubic, fit = E.templates(x, peak, keep, var, y, site, records[-1])
    templates = residual(cubic)
    frozen = dict(fit=fit, target_pixels=int(small.sum()), wide_pixels=len(q))

    def diagnose(cols, seed):
        data, smooth, signal, noise = cols.T
        np.testing.assert_array_equal(data[keep], y[keep])
        r = residual(data)
        parts = residual(cols[:, 1:])
        np.testing.assert_allclose(parts.sum(1), r, atol=1e-7, rtol=1e-7)
        energy = (templates**2).sum(0)
        terms = parts.T @ templates
        replay = dict(energy=energy.tolist(), terms=terms.tolist(),
                      scores=(r @ templates - .5 * energy).tolist())
        # Test the operator on the separate pieces only after prediction.
        changes = np.column_stack([response(v[keep]) for v in (smooth, signal, noise)])
        np.testing.assert_allclose(changes.sum(1), b, atol=1e-7, rtol=1e-7)
        labels = ['smooth', 'noise']
        indices = [0, 2]
        out = dict(rank=q.shape[1], dimension=len(q), observed=G.risk(r, b))
        if signal.any():
            labels.append('halo')
            indices.append(1)
            out['fixed_change'] = (-changes[:, 1] @ templates).tolist()
        else:
            out['noiseless'] = G.risk(white(smooth[held] - op @ y[keep]), b)
        value, null = G.alignment(q, parts[:, indices], seed, FRAMES)
        if signal.any():
            labels.append('gap')
            value = np.r_[value, value[0] - value[2]]
            null = np.column_stack([null, null[:, 0] - null[:, 2]])
        out['fraction'] = dict(zip(labels, value.tolist(), strict=True))
        upper = np.quantile(null, .95, axis=0, method='higher')
        out['random_upper'] = dict(zip(labels, upper.tolist(), strict=True))
        return out, replay, frozen

    return diagnose


def measure(item):
    (((task, site, records), _), row, seed) = item
    ref, = row['records']
    if ((task[1]['galaxy'], *task[2:5]) != tuple(row[k] for k in ('galaxy', 'scene', 'stream', 'digest'))
            or ref['site'] != site):
        raise ValueError('wrong exposure')
    image, cols, _ = D.scene(task)
    check = forecast(image, site, records)
    out, replay, frozen = check(cols, [seed, int(row['galaxy']), int(site)])
    D.B.D.check(replay, ref['maps']['wide_cubic'])
    D.B.D.check(frozen, {k: ref[k] for k in frozen})
    if ('fixed_change' in out) != (row['scene'] == 1):
        raise ValueError('unexpected injection')
    return {**row, 'records': [dict(site=site, **out)]}


if __name__ == '__main__':
    D.run(*inputs(), PATH, __file__, measure, E.R.T.R.P.M.setup)
