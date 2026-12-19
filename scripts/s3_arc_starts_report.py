"""D-303. Check the fixed starts and count movements after the entire search."""
from pathlib import Path
import sys
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_arc_starts as B
from lenser.results_io import read_results


def verified():
    plan, jobs = B.inputs()
    doc = read_results(B.PATH)
    seed = plan['tail']['parent']['meta']['base']['config']['seed']
    if B.T.D.archive(doc, B.__file__, seed) != plan or not doc['results']['complete']:
        raise ValueError('incomplete run')
    tail = read_results(B.T.PATH)['results']['rows']
    records = doc['results']['rows']
    for r, (_, ref, roles), prev in zip(records, jobs, tail, strict=True):
        if (r['galaxy'] != ref['galaxy'] or r['roles'] != roles or
                [r['image']] != ref['images'] or set(r['fits']) != set(plan['starts'])):
            raise ValueError('changed case or starts')
        old = ref['fits'][0]
        base = r['fits']['original']
        if (base['initial']['vector_sha256'] != old['digest'] or
                base['continued']['vector_sha256'] != old['continued']):
            raise ValueError('wrong reference')
        B.T.D.check(base['padded'], old['fit'])
        B.T.D.check(r['maps']['original'], old['original'])
        B.T.D.check(r['mse']['original'], prev['maps']['fitted']['base']['mse'])
        expected = B.choose({k:r['fits'][k] for k in plan['starts']})
        if r['selected'] != expected or set(r['maps']) != {'original', expected}:
            raise ValueError('selection mismatch')
        for k in r['maps']:
            m = np.asarray(r['maps'][k])
            if (m.shape != (len(old['original']),) or not np.isfinite(m).all()
                    or not 0. <= r['mse'][k] < np.inf):
                raise ValueError('invalid scores')
    return plan, records


def report():
    plan, rows = verified()
    print('# Can an image-only lens restart reduce the false peaks?\n')
    print('D-303 · [Input controls](P6_arc_tail.md) · [Run](../../results/p6/s3_arc_starts_v1.json). '
          'Previously examined controls selected by the earlier search. Choose the smallest '
          'padded objective before scanning for a halo. A boundary case set an earlier cutoff.\n')
    print('COSMOS | Role | Original | Rigid | Flexible | Circular | Selected | Initial lens bound | Selected lens bound')
    print('---|---|---:|---:|---:|---:|---|---|---')
    def role(r):
        return 'alarm' if 'alarm' in r['roles'].values() else 'boundary'
    for r in rows:
        f, k = r['fits'], r['selected']
        objectives = ' | '.join(f"{f[j]['padded']['loss']:.4f}" for j in plan['starts'])
        print(f"{r['galaxy']} | {role(r)} | {objectives} | {k} | "
              f"{f['original']['initial']['lens_bound']} | {f[k]['initial']['lens_bound']}")
    print('\nThe old site column uses the selected fit at the original mass and location. '
          'The new maximum allows any mass and location in the original search. MSE compares '
          'the fitted smooth image with the simulated mean in squared noise units. It does not '
          'enter selection.\n')
    print('COSMOS | Old maximum | Old site | New maximum | Old index | New index | Old MSE | New MSE')
    print('---|---:|---:|---:|---:|---:|---:|---:')
    stats = []
    for r in rows:
        s = r['selected']
        a, b = (np.asarray(r['maps'][k]) for k in ('original', s))
        u, v = r['mse']['original'], r['mse'][s]
        print(f"{r['galaxy']} | {a.max():.4f} | {b[a.argmax()]:.4f} | {b.max():.4f} | "
              f"{a.argmax()} | {b.argmax()} | {u:.5f} | {v:.5f}")
        if role(r) == 'alarm':
            stats.append([a.max(), b.max(), u, v])
    a,b,u,v = np.array(stats).T
    print(f'\nAmong {len(a)} prior alarm controls, {sum(b<a)} have a lower maximum and '
          f'{sum(v<u)} have a lower MSE. Median maximum {np.median(a):.4f} → {np.median(b):.4f}. '
          f'Median MSE {np.median(u):.5f} → {np.median(v):.5f}. '
          'The old thresholds do not apply. No halo recovery or false alarm rate is estimated.')


if __name__ == '__main__':
    report()
