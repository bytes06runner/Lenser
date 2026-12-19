"""D-306. Complete the D-304 design crossing using only D-293 noise streams."""
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import hashlib
import sys
import time
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_arc_starts_pairs as P
from lenser import provenance
from lenser.hashing import file_sha256
from lenser.results_io import read_results, write_results

M, W, S, D = P.M, P.M.W, P.S, P.T.D
PATH = ROOT/'results/p6/s3_arc_starts_swap_v1.json'


def inputs():
    plan, pairs = P.inputs()
    doc = read_results(P.PATH)
    meta, rows, old = W.read()
    seed = meta['base']['config']['seed']
    if (not doc['results']['complete'] or meta != plan['parent']['meta']
            or D.archive(doc, P.__file__, seed) != plan
            or D.committed_sha(doc['provenance']['git_commit'], Path(P.__file__).relative_to(ROOT))
            != file_sha256(P.__file__)):
        raise ValueError('changed paired study')
    jobs = []
    for row, z, (src, ref), prev in zip(rows, old, pairs, doc['results']['rows'], strict=True):
        if row != src or prev['images'] != ref['images'] or prev['galaxy'] != row['galaxy']:
            raise ValueError('different parent image')
        for i, k in enumerate(W.KEYS):
            P.verify(prev['exposures'][i], ref['fits'][i])
            D.check(prev['exposures'][i]['maps']['original'], z[k][i]['scores'])
        jobs.append((row, z, prev))
    return dict(parent=plan, pairs=file_sha256(P.PATH),
                swaps=[file_sha256(W.path(i)) for i in range(len(rows))]), jobs


def checked(data, archived, order):
    saved = data['fits']['original']
    if (saved['initial']['vector_sha256'] != archived['digest']
            or P.B.choose({k:data['fits'][k] for k in order}) != data['selected']):
        raise ValueError('changed fit')
    D.check(saved['padded'], archived['light'])
    D.check(data['maps']['original'], archived['scores'])


def run(job):
    row, old, _ = job
    try:
        base, injected, _ = D.R.exposures(row)
        seed = np.random.SeedSequence(M.cfg['seed'], spawn_key=tuple(row['id']))
        out = dict(galaxy=row['galaxy'])
        for i, (k, truth) in enumerate(zip(W.KEYS, (base, injected), strict=True)):
            stream = 1-i
            image = S.observe(truth, S.model.f.sky, seed, M.cfg['noise_stream']+stream)
            rec = P.single(P.T.A.crop(image, S.model.f.n), M.bank)
            checked(rec, old[k][stream], list(rec['fits']))
            out[k] = dict(**rec, stream=stream, image=hashlib.sha256(image.tobytes()).hexdigest())
        return out
    except Exception as exc:
        return dict(galaxy=row['galaxy'], failure=type(exc).__name__, reason=str(exc))


def compare(a, b, grid, pos, tol):
    distance = np.linalg.norm(np.asarray(grid)-pos, axis=1)
    values = P.location(a, b, np.tile(distance, 2), tol)
    i, j = [int(np.argmax(s)) % len(grid) for s in (a, b)]
    return i, j, values


def report(config, jobs):
    doc = read_results(PATH)
    meta = config['parent']['parent']['meta']
    cfg = meta['base']['config']
    if not doc['results']['complete'] or D.archive(doc, __file__, cfg['seed']) != config:
        raise ValueError('wrong swap protocol')
    print('# Which location guesses survive a noise swap?\n')
    print('D-306 · [Original noise swap](P6_arc_swap.md) · [Restart pairs](P6_arc_starts_pairs.md) · '
          '[Complementary fits](../../results/p6/s3_arc_starts_swap_v1.json). '
          'A and B reuse the old standardized noise draws. Shot amplitude varies with mean light. '
          'Each row compares separate fits to a control and an injection at the same stream. '
          'Site indices ignore mass. Gap is best nearby minus best distant on the injection.\n')
    print('COSMOS | Method | Stream | Control site | Injected site | Control peak | Injected peak | Error (″) | Gap | Same site')
    print('---|---|---|---:|---:|---:|---:|---:|---:|---')
    for (row, old, prev), r in zip(jobs, doc['results']['rows'], strict=True):
        if r['galaxy'] != row['galaxy'] or r['control']['stream'] != 1 or r['small']['stream'] != 0:
            raise ValueError('wrong swap')
        for name in ('original', 'restart'):
            for s in (0,1):
                maps = []
                for i,k in enumerate(W.KEYS):
                    z = prev['exposures'][i] if i == s else r[k]
                    checked(z, old[k][s], config['parent']['starts'])
                    maps.append(z['maps'][z['selected'] if name == 'restart' else 'original'])
                a, b, values = compare(*maps, meta['grid'], row['position'], cfg['localization'])
                print(f"{row['galaxy']} | {name} | {'AB'[s]} | {a} | {b} | "
                      +' | '.join(f'{v:.5f}' for v in values[:4])+f' | {a == b}')
    print(f"\nNearby means within {cfg['localization']} arcseconds. Repeats share noise and "
          "galaxy structure. These are forced guesses on the same development galaxies. No threshold was applied.")


def main():
    plan, jobs = inputs()
    if sys.argv[1:] == ['--report']:
        return report(plan, jobs)
    if sys.argv[1:] or PATH.exists():
        raise ValueError('expected new output and no arguments')
    parent = plan['parent']['parent']
    stamp = provenance.code_fingerprint(ROOT)
    p = provenance.collect(seed=parent['meta']['base']['config']['seed'],
        config=dict(plan, fingerprint=stamp), entry_point=__file__,
        dataset_version='D-293 streams and D-304 designs', repo_root=ROOT,
        packages=provenance.DEFAULT_PACKAGES+('numba','scipy','astropy'))
    if p['git_dirty']:
        raise ValueError('dirty code')
    with ProcessPoolExecutor(3, initializer=M.setup, initargs=(parent,)) as pool:
        rows = list(pool.map(run, jobs))
    if (stamp != provenance.code_fingerprint(ROOT) or file_sha256(P.PATH) != plan['pairs'] or
            [file_sha256(W.path(i)) for i in range(len(rows))] != plan['swaps']):
        raise ValueError('changed inputs')
    ok = not any('failure' in r for r in rows)
    dest = PATH if ok else PATH.with_suffix(f'.failed_{time.time_ns()}.json')
    write_results(dest, results=dict(rows=rows, complete=ok), provenance=p)
    if not ok:
        raise RuntimeError(dest)


if __name__ == '__main__':
    main()
