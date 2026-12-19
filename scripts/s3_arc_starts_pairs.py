"""D-304. Frozen restart rule on previously examined design pairs only."""
from concurrent.futures import ProcessPoolExecutor
import hashlib
from pathlib import Path
import sys
import time
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_arc_starts as B
from lenser import provenance
from lenser.hashing import file_sha256
from lenser.results_io import read_results, write_results

T, M, S = B.T, B.M, B.S
PATH = ROOT/'results/p6/s3_arc_starts_pairs_v1.json'


def inputs():
    plan, groups = M.inputs('design')
    doc = M.read('design')
    base = read_results(B.PATH)
    seed = plan['meta']['base']['config']['seed']
    prior = T.D.archive(base, B.__file__, seed)
    if (not base['results']['complete'] or prior['tail']['parent']['meta'] != plan['meta']
            or prior['tail']['parent']['selected']['design_record'] != file_sha256(M.path('design'))):
        raise ValueError('changed design')
    for path in (Path(B.__file__), ROOT/'src/lenser/arc_starts.py'):
        if file_sha256(path) != T.D.committed_sha(base['provenance']['git_commit'], path.relative_to(ROOT)):
            raise ValueError('changed restart rule')
    jobs = list(zip(groups['design'], doc['results']['rows'], strict=True))
    return dict(parent=plan, design=file_sha256(M.path('design')), starts=prior['starts'],
                controls=file_sha256(B.PATH)), jobs


def single(image, bank):
    state = S.model.joint.measure(image)
    if min(state['start_status']+state['source_fit']['status']+state['detector_fit']['status']) <= 0:
        raise ValueError('invalid initialization')
    selected, fits, maps, _ = B.search(image, bank)
    return dict(selected=selected, fits=fits, maps=maps)


def pair(job):
    row, ref = job
    seed, parts, stamp = M.source(row)
    if stamp != ref['stamp']:
        raise ValueError('different stamp')
    names = ['SIE', 'SHEAR', 'MULTIPOLE_ELL', 'MULTIPOLE_ELL']
    pars = parts.lens_kw[:2]+S.A.simulator.angular(parts, 'MULTIPOLE_ELL')
    out = []
    for i, digest in enumerate(ref['images']):
        if i:
            u, v = row['position']
            names += ['TNFW']
            pars += [dict(row['angular'][0], center_x=u, center_y=v)]
        base = S.sim.render(names, pars, parts.src_list, parts.src_kw, parts.exp_time)
        image = S.observe(base, S.model.f.sky, seed, M.cfg['noise_stream']+i)
        if hashlib.sha256(image.tobytes()).hexdigest() != digest:
            raise ValueError('changed image')
        data = single(T.A.crop(image, S.model.f.n), M.bank)
        verify(data, ref['fits'][i])
        out.append(data)
    return dict(galaxy=row['galaxy'], images=ref['images'], exposures=out)


def verify(data, ref):
    old = data['fits']['original']
    if (old['initial']['vector_sha256'] != ref['digest']
            or old['continued']['vector_sha256'] != ref['continued']):
        raise ValueError('wrong reference fit')
    T.D.check(data['maps']['original'], ref['original'])
    T.D.check(old['padded'], ref['fit'])


def guarded(job):
    try:
        return pair(job)
    except Exception as exc:
        return dict(galaxy=job[0]['galaxy'], failure=type(exc).__name__, reason=str(exc))


def location(control, injected, distances, tolerance):
    a, b, d = map(np.asarray, (control, injected, distances))
    near = d <= tolerance
    if (a.shape != b.shape or a.shape != d.shape or a.ndim != 1 or
            not np.isfinite([a, b, d]).all() or not near.any() or near.all() or (d < 0).any()):
        raise ValueError('invalid paired maps')
    j = np.argmax(np.where(near, b, -np.inf))
    return a.max(), b.max(), d[b.argmax()], b[j]-b[~near].max(), b[j]-a[j]


def report(config, jobs):
    doc = read_results(PATH)
    meta = config['parent']['meta']
    cfg = meta['base']['config']
    if not doc['results']['complete'] or T.D.archive(doc, __file__, cfg['seed']) != config:
        raise ValueError('incorrect protocol')
    print('# Does restarting the lens fit preserve location information?\n')
    print('D-304 · [Design archive](../../results/p6/s3_arc_modes_v1_design.json) · '
          '[Restart pairs](../../results/p6/s3_arc_starts_pairs_v1.json). '
          'Previously examined development simulations. No calibrated detections.\n')
    print('COSMOS | Method | Control start | Injected start | Control peak | Injected peak | Error (″) | Near gap | Companion difference')
    print('---|---|---|---|---:|---:|---:|---:|---:')
    for (row, ref), r in zip(jobs, doc['results']['rows'], strict=True):
        if r['images'] != ref['images'] or r['galaxy'] != row['galaxy'] or len(r['exposures']) != 2:
            raise ValueError('wrong pair')
        for z, old in zip(r['exposures'], ref['fits'], strict=True):
            verify(z, old)
            if B.choose({k:z['fits'][k] for k in config['starts']}) != z['selected']:
                raise ValueError('wrong selection')
        distances = np.tile(np.linalg.norm(np.asarray(meta['grid'])-row['position'], axis=1), 2)
        for method in ('original', 'restart'):
            names = [z['selected'] if method == 'restart' else 'original' for z in r['exposures']]
            maps = [z['maps'][k] for z, k in zip(r['exposures'], names, strict=True)]
            values = location(*maps, distances, cfg['localization'])
            print(f"{r['galaxy']} | {method} | "+' | '.join(names)+' | '+' | '.join(f'{x:.5f}' for x in values))
    print(f"\nNear means within {cfg['localization']} arcseconds. Gap is the best nearby score minus "
          "the best distant one. Difference subtracts the control at the same mass and site as the "
          "best nearby injected candidate. It includes different noise and separate fits. The "
          "detector receives only one image. Positions and companions enter the readout after the search.")


def main():
    config, jobs = inputs()
    if sys.argv[1:] == ['--report']:
        return report(config, jobs)
    if sys.argv[1:] or PATH.exists():
        raise ValueError('expected no arguments and new output')
    stamp = provenance.code_fingerprint(ROOT)
    parent = config['parent']
    p = provenance.collect(seed=parent['meta']['base']['config']['seed'],
        config=dict(config, fingerprint=stamp), entry_point=__file__,
        dataset_version='D-298 design pairs', repo_root=ROOT,
        packages=provenance.DEFAULT_PACKAGES+('numba','scipy','astropy'))
    if p['git_dirty']:
        raise ValueError('dirty code')
    with ProcessPoolExecutor(3, initializer=M.setup, initargs=(parent,)) as pool:
        rows = list(pool.map(guarded, jobs))
    if stamp != provenance.code_fingerprint(ROOT) or inputs()[0] != config:
        raise ValueError('changed inputs')
    ok = not any('failure' in r for r in rows)
    dest = PATH if ok else PATH.with_suffix(f'.failed_{time.time_ns()}.json')
    write_results(dest, results=dict(rows=rows, complete=ok), provenance=p)
    if not ok:
        raise RuntimeError(dest)


if __name__ == '__main__':
    main()
