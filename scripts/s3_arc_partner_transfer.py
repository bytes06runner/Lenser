"""D-310. Compare fixed candidate scores across paired development exposures."""
from pathlib import Path
import sys
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_arc_partner_report as R


def candidates(distance, tolerance, other_control):
    """Only the opposite stream control may nominate the distant competitor."""
    d, s = np.asarray(distance), np.asarray(other_control)
    if (d.ndim != 1 or s.shape != (2*d.size,) or not np.isfinite(s).all()
            or not np.isfinite(d).all() or (d < 0).any()
            or not (d <= tolerance).any() or not (d > tolerance).any()):
        raise ValueError('bad candidate grid')
    rival = np.argmax(np.where(np.tile(d > tolerance, 2), s, -np.inf))
    return int(d.size + np.argmin(d)), int(rival)


def terms(scores, energy):
    """Axes are scene (control, small) and template (near, distant)."""
    s, e = map(np.asarray, (scores, energy))
    if (s.shape != (2, 2) or e.shape != s.shape or not np.isfinite([s, e]).all()
            or (e < 0).any()):
        raise ValueError('bad paired candidate values')
    gaps = s[:, 0] - s[:, 1]
    gains = s[1] - s[0]
    change = gains[0] - gains[1]
    cost = -.5*e
    alignment = s - cost
    def shift(v):
        return (v[1, 0] - v[1, 1]) - (v[0, 0] - v[0, 1])
    np.testing.assert_allclose([shift(alignment)+shift(cost), gaps[1]-gaps[0]],
                               change, atol=1.e-10, rtol=1.e-10)
    return (*gaps, *gains, change, shift(alignment), shift(cost))


def report(plan, items):
    meta = plan['meta']
    grid = np.array(meta['grid'])
    cfg = meta['base']['config']
    print('# Do fixed small-halo scores gain on persistent rivals?\n')
    print('D-310 · [Search](P6_arc_partner_ring.md) · [Archive](../../results/p6/'
          's3_arc_partner_ring_v2.json). Previously examined simulations. '
          f'Near is the closest grid site to the injection at {cfg["scan"]["mass"]*meta["base"]["fraction"]:g} '
          f'solar masses. Rival is the highest high-overlap control score beyond {cfg["localization"]:g}″ '
          'in the opposite noise stream over both masses. Indices include mass. '
          'The listed stream is used for measurement only within that comparison.\n')
    print('Gap is near minus rival. Δ subtracts the matched control from the injection after refitting. '
          'Δ gap equals Δ near minus Δ rival, or Δ alignment plus Δ signed cost.\n')
    print('COSMOS | Stream | Near | Rival | Arm | Control gap | Injected gap | Δ near | Δ rival | Δ gap | Δ alignment | Δ signed cost')
    print('---|---|---:|---:|---|---:|---:|---:|---:|---:|---:|---:')
    summary = {arm: [] for arm in R.B.ARMS}
    for galaxy, row in items.items():
        views = row['views']
        dist = np.linalg.norm(grid-row['position'], axis=1)
        for stream in (0, 1):
            reference = R.B.P.average(views[0, 1-stream], 'high')
            i, j = candidates(dist, cfg['localization'], reference)
            for arm in R.B.ARMS:
                def pair(key):
                    return np.array([np.mean([np.asarray(d['arms'][arm][key])[[i, j]]
                                              for d in R.directions(views[scene, stream])], axis=0)
                                     for scene in (0, 1)])
                result = terms(pair('scores'), pair('energy'))
                summary[arm].append(result)
                print(f"{galaxy} | {'AB'[stream]} | {i} | {j} | {arm} | "
                      + ' | '.join(f'{x:+.5f}' for x in result))
    print('\nArm | Paired comparisons | Near score rose | Gap improved | Positive injected gap | Negative to positive gap')
    print('---|---:|---:|---:|---:|---:')
    for arm, rows in summary.items():
        ctrl, inj, near, _, delta, _, _ = np.asarray(rows).T
        print(f'{arm} | {len(rows)} | {sum(near>0)} | {sum(delta>0)} | {sum(inj>0)} | {sum((ctrl<0)&(inj>0))}')
    print('\nThe candidate uses the true position. The exposures share a galaxy and paired standardized noise. '
          'Shot amplitude, fits and selected donors can change. A positive gap only beats this fixed rival. '
          'Neither it nor its change measures detection probability.')


if __name__ == '__main__':
    report(*R.verified('ring'))
