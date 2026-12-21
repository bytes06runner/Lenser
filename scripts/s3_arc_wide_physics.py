"""D-377. Wide finite halo response under separate physical substitutions."""
from itertools import product
from pathlib import Path
import sys

import numpy as np
from scipy.linalg import solve_triangular
from lenstronomy.LightModel.light_model import LightModel

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_arc_eligible as E, s3_arc_supply as U
from lenser import arc_scale, arc_spline

D, L = E.D, E.R.L
PATH = ROOT/'results/p6/s3_arc_wide_physics_v1.json'
FACTORS = ('S', 'G', 'P')
CUBE = tuple(''.join(k for k, bit in zip(FACTORS, bits) if bit) or 'padded'
             for bits in product((False, True), repeat=len(FACTORS)))
ARMS = ('native', 'fine', *CUBE)
MATRICES = ('native', 'SGP')


def inputs():
    plan, jobs, seed = E.inputs()
    doc = D.read_results(E.PATH)
    if not doc['results']['complete'] or D.B.D.archive(doc, E.__file__, seed) != plan:
        raise ValueError('invalid wide parent')
    work = []
    for ((job, _), prior) in zip(jobs, doc['results']['rows'], strict=True):
        task, site, records = job
        prev, = prior['records']
        if (site != prev['site'] or (task[1]['galaxy'], *task[2:5]) !=
                tuple(prior[k] for k in ('galaxy', 'scene', 'stream', 'digest'))):
            raise ValueError('changed wide site')
        work.append((job, prior))
    plan.update(eligible_sha256=D.file_sha256(E.PATH), physical=list(ARMS),
                matrices=list(MATRICES), extra='last column is unranked supplied position')
    return plan, work, seed


def fitted_rays(f, x):
    radius = np.hypot(f.x, f.y)
    factor = 1.-x[2]*((radius/x[2])**(-x[11])-1.)/radius
    return f.x*factor-f.dx@x[:11], f.y*factor-f.dy@x[:11]


def render(uv, fields, sample, blur):
    u, v = uv
    base = sample(u, v)
    return np.column_stack([blur @ (sample(u-dx, v-dy)-base) for dx, dy in fields])


def banks(m, x, coeff, parts, grid, row, mu, project):
    meta = D.B.settings['meta']['base']
    scan = meta['config']['scan']
    profile = arc_scale.halo(D.B.S.S.cosmo, scan['mass']*meta['fraction'],
                             scan['concentration'], scan['truncation'])
    lens = arc_scale.TNFW()

    def fields(f, kw):
        return [lens.derivatives(f.x, f.y, center_x=u, center_y=v, **kw) for u, v in grid]

    def fitted(u, v):
        return arc_spline.sample(u, v, coeff, m.n, m.step, 3)

    native = m.rays(x, np.zeros_like(m.fields[0]))[:2]
    np.testing.assert_allclose(native, fitted_rays(m.f, x), rtol=1e-8, atol=1e-9)
    yield 'native', render(native, fields(m.f, profile), fitted, m.blur)
    fine = L.O.fine
    yield 'fine', render(fitted_rays(fine, x), fields(fine, profile), fitted, L.optics(fine))
    paths, counts, _ = L.rays(parts, m, x)
    np.testing.assert_allclose(counts, mu, rtol=1e-7, atol=1e-6)
    light = LightModel(parts.src_list)
    scale = D.B.S.sim.s.pix_scale**2 * parts.exp_time

    def supplied(u, v):
        return light.surface_brightness(u+x[0], v+x[1], parts.src_kw)*scale

    smooth = L.blur @ supplied(*paths['translated'])
    np.testing.assert_allclose(smooth, mu, rtol=1e-7, atol=1e-6)
    np.testing.assert_allclose(project(smooth), project(mu), rtol=1e-7, atol=1e-6)
    deflections = {p: fields(L.O.padded, kw) for p, kw in ((False, profile), (True, row['angular'][0]))}
    for arm in CUBE:
        uv = paths['translated' if 'G' in arm else 'fitted']
        yield arm, render(uv, deflections['P' in arm], supplied if 'S' in arm else fitted, L.blur)


def packed(mat):
    if not np.isfinite(mat).all():
        raise ValueError('nonfinite moment')
    np.testing.assert_allclose(mat, mat.T, rtol=1e-8, atol=1e-8)
    return mat[np.tril_indices(len(mat))].tolist()


def statistics(data, templates, noise=None):
    if data.shape != (templates.shape[0], 3):
        raise ValueError('invalid columns')
    energy = (templates**2).sum(axis=0)
    terms = data.T @ templates
    scores = data.sum(axis=1) @ templates - energy/2
    np.testing.assert_allclose(scores, terms.sum(axis=0)-energy/2, rtol=1e-7, atol=1e-7)
    power = data[:, 1] @ data[:, 1]
    err = ((templates-data[:, 1, None])**2).sum(axis=0)
    np.testing.assert_allclose(terms[1]-energy/2, (power-err)/2, rtol=1e-7, atol=1e-8)
    out = dict(energy=energy.tolist(), terms=terms.tolist(), scores=scores.tolist())
    if noise is not None:
        out.update(gram=packed(templates.T @ templates), noise=packed(noise))
    return out


def grid_only(m):
    return dict(energy=m['energy'][:-1], terms=[v[:-1] for v in m['terms']], scores=m['scores'][:-1])


def noise_matrix(lower, templates, op, e, h, var):
    a = solve_triangular(lower.T, templates, lower=False)
    held = np.sqrt(var[h])[:, None]*a
    exterior = np.sqrt(var[e])[:, None]*(op.T @ a)
    return held.T @ held + exterior.T @ exterior


def measure(item):
    (task, site, records), prior = item
    z, = prior['records']
    image, cols, parts = D.scene(task)
    x, peak, e, h, var, _, _, op, cov, _, small = E.exterior(image, site, records)
    m = D.B.S.model
    U.support(L.blur, e, h)
    u, v = m.rays(x, np.zeros_like(m.fields[0]))[:2]
    design = m.blur @ arc_spline.basis(u, v, m.n, m.step, 3)
    gradient = L.gradient(m.n, m.cfg['smooth_width'])
    coeff, fit = arc_spline.refit(design, gradient, e, image.ravel(), var, peak, m.cfg['initial_steps'])
    D.B.D.check(fit, z['fit'])
    if h.sum() != z['wide_pixels'] or small.sum() != z['target_pixels']:
        raise ValueError('support mismatch')
    lower = np.linalg.cholesky(cov)

    def project_columns(values):
        return solve_triangular(lower, values[h]-op @ values[e], lower=True)

    data = project_columns(cols[:, 1:])
    np.testing.assert_allclose(data.sum(1), project_columns(cols[:, 0]), rtol=1e-7, atol=1e-7)
    np.testing.assert_allclose(data[:, 1]@data[:, 1], z['wide'], rtol=1e-7, atol=1e-8)
    grid = np.vstack([records[-1]['grid'], task[1]['position']])
    shot = abs(cols[:, 1]+cols[:, 2])+m.f.sky**2
    arms = {}
    for name, raw in banks(m, x, coeff, parts, grid, task[1], cols[:, 1], project_columns):
        t = project_columns(raw)
        if name == 'SGP' and task[2]:
            np.testing.assert_allclose(raw[:, -1], cols[:, 2], rtol=1e-7, atol=1e-6)
            np.testing.assert_allclose(t[:, -1], data[:, 1], rtol=1e-7, atol=1e-6)
        noise = noise_matrix(lower, t, op, e, h, shot) if name in MATRICES else None
        arms[name] = statistics(data, t, noise)
    D.B.D.check(grid_only(arms['native']), z['maps']['wide_cubic'])
    if tuple(arms) != ARMS:
        raise ValueError('missing bank')
    return {**prior, 'records': [dict(site=site, wide=z['wide'], arms=arms)]}


if __name__ == '__main__':
    D.run(*inputs(), PATH, __file__, measure, E.R.setup)
