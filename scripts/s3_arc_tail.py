"""D-301. Diagnose archived negative maxima without moving the search direction."""
import argparse
import hashlib
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from lenstronomy.LightModel.light_model import LightModel
from scipy import sparse

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_arc_modes as M
from lenser import provenance
from lenser.arc_tail import selection, lattice, peak_direction, coverage, decompose
from lenser.arc_transfer import remaining, lens_columns
from lenser.hashing import file_sha256
from lenser.results_io import read_results, write_results

A, D, L, S, R, T = M.A, M.D, M.L, M.S, M.R, M.T
PATH = ROOT/'results/p6/s3_arc_tail_v1.json'
GRIDS = ('base', 'wide', 'fine')
RAYS = ('fitted', 'projected', 'exact')


def inputs():
    doc = M.read('cal')
    data = doc['results']
    plan, groups = M.inputs('cal')
    roles = selection(data['rows'], data['cuts'])
    jobs = [(row, ref, roles[row['galaxy']]) for row, ref in
            zip(groups['cal'], data['rows'], strict=True) if row['galaxy'] in roles]
    if not jobs or len(jobs) != len(roles):
        raise ValueError('incomplete tail')
    return dict(parent=plan, calibration=file_sha256(M.path('cal')), cuts=data['cuts'],
                selection=[[row['galaxy'], role] for row, _, role in jobs],
                grids=list(GRIDS), rays=list(RAYS)), jobs


def directions(model, uv, x, obs, w, saved):
    f = L.O.padded
    n, step = model.n, model.step
    null, info, z = L.refit(model, uv, w, obs, return_light=True)
    D.check(info, saved['fit'])
    a = sparse.diags(w) @ (L.blur @ R.hats(*uv, n, step))
    p = T.precision(n, model.cfg['smooth_width'])
    j = lens_columns(f, L.blur, x, z, n, step, w)
    extra = M.angular_columns(f, L.blur, x, z, n, step, w, M.spec['modes'])
    t = w[:, None]*np.stack([L.blur @ T._sample(uv[0]-dx, uv[1]-dy, n, step, z, z, False)-null
                             for dx, dy in M.bank]).T
    q = remaining(a, p, z, t)
    g = remaining(a, p, z, np.column_stack([j, extra]))
    residual = w*(obs-null)
    cols = dict(original=g[:, :j.shape[1]], expanded=g)
    peaks = {k: peak_direction(residual, q, b, saved[k]) for k, b in cols.items()}
    norms = []
    for b in cols.values():
        basis, _ = np.linalg.qr(b, mode='reduced')
        norms.append(np.sum((q-basis@(basis.T@q))**2, axis=0))
    np.testing.assert_allclose(norms[1]/norms[0], saved['fraction'], atol=1.e-8)
    return peaks, null


def diagnostic(job):
    row, ref, roles = job
    model, f = S.model, L.O.padded
    seed, parts, stamp = M.source(row)
    names = ['SIE', 'SHEAR', 'MULTIPOLE_ELL', 'MULTIPOLE_ELL']
    pars = parts.lens_kw[:2]+S.A.simulator.angular(parts, 'MULTIPOLE_ELL')
    base = S.sim.render(names, pars, parts.src_list, parts.src_kw, parts.exp_time)
    full = S.observe(base, model.f.sky, seed, M.cfg['noise_stream'])
    if stamp != ref['stamp'] or [hashlib.sha256(full.tobytes()).hexdigest()] != ref['images']:
        raise ValueError('changed stamp or control')
    image = A.crop(full, model.f.n)
    truth = A.crop(base, model.f.n).ravel()/image.max()
    fit = model.joint.measure(image)
    obs, w, x, init, end = model.fit_null(image, fit['source_fit']['params'])
    saved = ref['fits'][0]
    if (min(fit['start_status']+fit['source_fit']['status']) <= 0 or init['status']
            or end['status'] or x[12] != 0 or init['vector_sha256'] != saved['digest']
            or end['vector_sha256'] != saved['continued']):
        raise ValueError('wrong lens fit')
    np.testing.assert_array_equal(obs, image.ravel()/image.max())
    dx, dy = S.sim._lens_model(names, None).alpha(f.x, f.y, pars)
    coef, outside = M.G.bounded(f, model, dx, dy)
    proj = x.copy()
    proj[2:11], proj[11] = coef, 0.
    coords = dict(fitted=R.arc_isolate.fitted_rays(f, x),
                  projected=R.arc_isolate.fitted_rays(f, proj),
                  exact=(f.x-dx-x[0], f.y-dy-x[1]))
    peaks, null = directions(model, coords['fitted'], x, obs, w, saved)
    h = np.column_stack([v for _, v in peaks.values()])
    light = LightModel(parts.src_list)
    factor = S.sim.s.pix_scale**2 * parts.exp_time / image.max()
    intensity = light.surface_brightness(f.x-dx, f.y-dy, parts.src_kw)
    weights = np.maximum(intensity, 0.) * np.asarray(L.blur.sum(axis=0)).ravel()
    np.testing.assert_allclose((L.blur @ intensity)*factor*image.max(),
                               truth*image.max(), rtol=1.e-7, atol=1.e-7)

    def measure(pred):
        r = w*(truth-pred)
        return dict(term=dict(zip(peaks, (r@h).tolist())), mse=float(np.mean(r*r)))

    result = dict(galaxy=row['galaxy'], image=ref['images'][0], roles=roles,
                  projection_outside=outside, peaks={}, maps={})
    clean = {}
    for ray, uv in coords.items():
        # Undo the fitted coordinate origin before evaluating the physical stamp.
        supplied = light.surface_brightness(uv[0]+x[0], uv[1]+x[1], parts.src_kw)
        continuous = (L.blur @ supplied)*factor
        if ray == 'exact':
            np.testing.assert_allclose(continuous, truth, atol=1.e-9)
        clean[ray], check, _ = L.refit(model, uv, w, truth, return_light=True)
        record = dict(continuous=measure(continuous), clean=dict(**measure(clean[ray]), fit=check))
        for name in GRIDS:
            grid = lattice(model, name)
            pred, info, z = L.refit(grid, uv, w, obs, return_light=True)
            if ray == 'fitted' and name == 'base':
                np.testing.assert_array_equal(pred, null)
            record[name] = dict(**measure(pred), fit=info, free=int(np.count_nonzero(z)),
                                missing=coverage(uv, grid, weights))
        result['maps'][ray] = record
    predictions = [clean['exact'], clean['projected'], clean['fitted'], null]
    for k, (j, v) in peaks.items():
        terms = decompose(truth, obs, w, v, predictions)
        score = saved[k][j]
        np.testing.assert_allclose(sum(terms.values()), score, atol=1.e-7)
        result['peaks'][k] = dict(index=j, score=score, terms=terms)
    return result


def run(job):
    try:
        return diagnostic(job)
    except Exception as exc:
        return dict(galaxy=job[0]['galaxy'], failure=type(exc).__name__, reason=str(exc))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--workers', type=int, choices=range(1, 5), default=2)
    args = parser.parse_args()
    if PATH.exists():
        raise FileExistsError(PATH)
    plan, jobs = inputs()
    seed = plan['parent']['meta']['base']['config']['seed']
    stamp = provenance.code_fingerprint(ROOT)
    p = provenance.collect(seed=seed, config=dict(plan, fingerprint=stamp),
        entry_point=__file__, dataset_version='D-298 calibration maxima and cutoff ties',
        repo_root=ROOT, packages=provenance.DEFAULT_PACKAGES+('numba','scipy','astropy'))
    if p['git_dirty']:
        raise ValueError('clean code required')
    start = time.monotonic()
    rows = []
    with ProcessPoolExecutor(args.workers, initializer=M.setup, initargs=(plan['parent'],)) as pool:
        for rec in pool.map(run, jobs):
            rows.append(rec)
            print(rec['galaxy'], rec.get('reason','checked'), round(time.monotonic()-start, 1), flush=True)
    if stamp != provenance.code_fingerprint(ROOT) or inputs()[0] != plan:
        raise ValueError('changed inputs')
    ok = not any('failure' in r for r in rows)
    dest = PATH if ok else PATH.with_suffix(f'.failed_{time.time_ns()}.json')
    write_results(dest, results=dict(rows=rows, complete=ok), provenance=p)
    if not ok:
        raise RuntimeError(dest)


if __name__ == '__main__':
    main()
