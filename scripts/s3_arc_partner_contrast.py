"""D-311. Does a differential score remove misleading common peaks?"""
from pathlib import Path
import sys
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_arc_partner_report as R


def maps(records):
    """Rank within one exposure. No access to other streams or simulation truth."""
    high, low = (R.B.P.average(records, k) for k in ('high', 'low'))
    raw = np.array([[d['arms'][k]['scores'] for k in ('high', 'low')]
                    for d in R.directions(records)])
    contrast = (raw[:, 0] - raw[:, 1]).mean(axis=0)
    np.testing.assert_allclose(contrast, high - low, atol=1.e-10, rtol=1.e-10)
    if not np.isfinite(contrast).all():
        raise ValueError('nonfinite contrast')
    return dict(high=high, low=low, contrast=contrast)


def report(plan, items):
    meta = plan['meta']
    grid = np.array(meta['grid'])
    tol = meta['base']['config']['localization']
    print('# Does subtracting a low-overlap comparison change the location?\n')
    print('D-311 · [Search](P6_arc_partner_ring.md) · [Archive](../../results/p6/'
          's3_arc_partner_ring_v2.json). Each score uses a single exposure. '
          'Contrast subtracts the low-overlap score from the high-overlap score before '
          f'selecting a template. Near means within {tol:g}″. Gap is best near minus best far. '
          'Sites ignore mass. The final columns show the two components at the winning injected template.\n')
    print('COSMOS | Stream | Ranking | Control site | Injected site | Control peak | Injected peak | Error (″) | Gap | High | Low')
    print('---|---|---|---:|---:|---:|---:|---:|---:|---:|---:')
    summary = dict(high=[], contrast=[])
    for galaxy, row in items.items():
        for stream in (0, 1):
            control, injected = [maps(row['views'][scene, stream]) for scene in (0, 1)]
            for key in summary:
                a, b, values = R.B.U.compare(control[key], injected[key], grid, row['position'], tol)
                ix = np.argmax(injected[key])
                summary[key].append((values[2] <= tol, a == b))
                numbers = [*values[:4], injected['high'][ix], injected['low'][ix]]
                print(f"{galaxy} | {'AB'[stream]} | {key} | {a} | {b} | "
                      + ' | '.join(f'{x:+.5f}' for x in numbers))
    print('\nRanking | Nearby guesses | Nearby in both streams | Same site with and without halo')
    print('---|---:|---:|---:')
    for key, rows in summary.items():
        near, repeat = np.array(rows).T
        print(f'{key} | {near.sum()}/{len(rows)} | {near.reshape(-1,2).all(1).sum()}/{len(items)} '
              f'| {repeat.sum()}/{len(rows)}')
    print('\nThese rankings have different scales. A large difference can arise from a poor low-overlap score. '
          'Dependent forced guesses on reused simulations, with no alarm threshold or independent validation.')


if __name__ == '__main__':
    report(*R.verified('ring'))
