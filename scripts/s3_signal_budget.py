"""Post-hoc signal-only bounds using the fixed D-234 no-halo fits."""
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_direction_report as D


def bounds(rows):
    # An unconstrained amplitude maximises a*h - a^2/2 at a=h.
    full, projected, weighted, exact = np.array([
        (r['full'], r['norm'], r['actual']['response'], r['exact']['response'])
        for r in rows
    ]).T
    values = np.stack([full, projected, weighted, exact])**2 / 2
    # Both weighted filters are unit vectors perpendicular to the lens basis.
    # They have no assumed ordering relative to each other.
    if (not np.isfinite(values).all() or (values[1] > values[0]+1.e-7).any()
            or (values[2:] > values[1]+1.e-7).any()):
        raise ValueError('signal inconsistent with projection geometry')
    return values


def report():
    cfg, data = D.replay()
    lines = ['# How much signal can reach the original score?', '',
             'Post-hoc calculation by `scripts/s3_signal_budget.py` on the '
             '[previously used simulations](../../results/p6/s3_direction_v1.json). '
             '[Assumptions and derivation](../research/P6_direction.md).', '',
             f"Each placement uses {cfg['groups']} fixed no-halo fits. "
             f"The old whole-image cutoff was {data['cut']:.3f}. "
             'The table counts signal-only upper bounds above that reference. '
             'These are neither detections nor recalibrated tests.', '',
             '| Placement | Allowed direction | Median bound | Maximum bound | Above reference |',
             '|---|---|---:|---:|---:|']
    labels = ('Any', 'Orthogonal to lens changes', 'Source-adjusted true change',
              'Source-adjusted nominal halo at true location')
    for j, case in enumerate(D.D.S.CASES[1:]):
        vals = bounds([r['conditions'][j] for r in data['rows']])
        for label, x in zip(labels, vals, strict=True):
            lines.append(f"| {case} | {label} | {np.median(x):.2f} | {x.max():.2f} | "
                         f"{(x > data['cut']).sum()}/{len(x)} |")
    return '\n'.join(lines)+'\n'


if __name__ == '__main__':
    print(report(), end='')
