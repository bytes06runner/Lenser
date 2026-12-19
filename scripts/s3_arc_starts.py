"""D-303. Image-only smooth refits on the D-301 calibration controls."""
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import hashlib
import sys
import time
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_arc_tail_report as report
from lenser import provenance
from lenser.arc_starts import choose, earlier
from lenser.hashing import file_sha256
from lenser.results_io import write_results

T = report.T
L, M, S = T.L, T.M, T.S
PATH = ROOT/'results/p6/s3_arc_starts_v1.json'


def inputs():
    plan, _ = report.verified()
    meta, jobs = T.inputs()
    if meta != plan:
        raise ValueError('changed calibration')
    return dict(tail=plan, archive=file_sha256(T.PATH),
                starts=['original', 'rigid', 'flexible', 'circular']), jobs


def fit(model, image):
    state = model.joint.measure(image)
    if min(state['start_status']+state['source_fit']['status']) <= 0:
        raise ValueError('failed original fit')
    starts = dict(original=state['source_fit']['params'], **earlier(model.f, image))
    summaries, solutions = {}, {}
    for name, params in starts.items():
        obs, w, x, first, last = model.fit_null(image, np.asarray(params))
        if x[12] != 0. or first['status'] or last['status']:
            raise ValueError(('invalid foreground', name, first, last))
        uv = T.R.arc_isolate.fitted_rays(L.O.padded, x)
        mean, padded, z = L.refit(model, uv, w, obs, return_light=True)
        # Independent evaluation of the same penalized objective on the detector.
        residual = w*(obs-mean)
        penalty = L.gradient(model.n, model.cfg['smooth_width']) @ z
        np.testing.assert_allclose(padded['loss'], .5*(residual@residual+penalty@penalty))
        if solutions:
            for old, new in zip(solutions['original'][:2], (obs, w), strict=True):
                np.testing.assert_array_equal(old, new)
        summaries[name] = dict(initial=first, continued=last, padded=padded,
                               params=x[:12].tolist())
        solutions[name] = obs, w, x
    return choose(summaries), summaries, solutions


def search(image, bank):
    """Return both maps. No scene, reference or supplied geometry enters."""
    selected, info, solutions = fit(S.model, image)
    maps, predictions = {}, {}
    for name in dict.fromkeys(('original', selected)):
        obs, w, x = solutions[name]
        digest = info[name]['initial']['vector_sha256']
        rec, h, weight, mean = M.W.fixed_columns(S.model, bank, obs, w, x, image.max(), digest)
        T.D.check(rec['light'], info[name]['padded'])
        if rec['rank'] != 12 or not np.isfinite(rec['scores']).all():
            raise ValueError('bad projected search')
        maps[name] = rec['scores']
        predictions[name] = weight, mean
    return selected, info, maps, predictions


def measure(job):
    row, ref, roles = job
    seed, parts, stamp = M.source(row)
    names = ['SIE','SHEAR','MULTIPOLE_ELL','MULTIPOLE_ELL']
    pars = parts.lens_kw[:2]+S.A.simulator.angular(parts, 'MULTIPOLE_ELL')
    base = S.sim.render(names, pars, parts.src_list, parts.src_kw, parts.exp_time)
    full = S.observe(base, S.sim.s.background_rms*parts.exp_time, seed, M.cfg['noise_stream'])
    if stamp != ref['stamp'] or [hashlib.sha256(full.tobytes()).hexdigest()] != ref['images']:
        raise ValueError('changed exposure')
    n = S.model.f.n
    selected, info, maps, predictions = search(T.A.crop(full, n), M.bank)
    saved = ref['fits'][0]
    if (info['original']['initial']['vector_sha256'] != saved['digest']
            or info['original']['continued']['vector_sha256'] != saved['continued']):
        raise ValueError('wrong parent lens')
    T.D.check(maps['original'], saved['original'])
    truth = T.A.crop(base, n).ravel()
    mse = {k: float(np.mean((w*(truth-m))**2)) for k, (w, m) in predictions.items()}
    return dict(galaxy=row['galaxy'], image=ref['images'][0], roles=roles,
                selected=selected, fits=info, maps=maps, mse=mse)


def guarded(job):
    try:
        return measure(job)
    except Exception as exc:
        return dict(galaxy=job[0]['galaxy'], failure=type(exc).__name__, reason=str(exc))


def main():
    if PATH.exists():
        raise FileExistsError(PATH)
    config, jobs = inputs()
    parent = config['tail']['parent']
    stamp = provenance.code_fingerprint(ROOT)
    p = provenance.collect(seed=parent['meta']['base']['config']['seed'],
        config=dict(config, fingerprint=stamp), entry_point=__file__,
        dataset_version='D-301 selected negative calibration controls', repo_root=ROOT,
        packages=provenance.DEFAULT_PACKAGES+('numba','scipy','astropy'))
    if p['git_dirty']:
        raise ValueError('clean code required')
    rows = []
    with ProcessPoolExecutor(3, initializer=M.setup, initargs=(parent,)) as pool:
        for rec in pool.map(guarded, jobs):
            print(rec['galaxy'], rec.get('reason', rec.get('selected')), flush=True)
            rows.append(rec)
    if (stamp != provenance.code_fingerprint(ROOT) or file_sha256(T.PATH) != config['archive']
            or file_sha256(M.path('cal')) != config['tail']['calibration']):
        raise ValueError('changed input')
    ok = not any('failure' in r for r in rows)
    dest = PATH if ok else PATH.with_suffix(f'.failed_{time.time_ns()}.json')
    write_results(dest, results=dict(rows=rows, complete=ok), provenance=p)
    if not ok:
        raise RuntimeError(dest)


if __name__ == '__main__':
    main()
