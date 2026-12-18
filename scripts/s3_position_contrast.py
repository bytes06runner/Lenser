"""Simulation-only location check. An observed lens has no matched negative."""
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_strength_report as S


def contrast(grid, target, response, radius, draws):
    """Compare the maxima before and after subtraction. Positions enter only scoring."""
    grid, target, response = map(np.asarray, (grid, target, response))
    n = len(target)
    if (target.shape != (n, 2) or grid.shape != (len(grid), 2)
            or response.shape != (n, 2, len(grid)) or n < 2 or radius <= 0
            or not all(np.isfinite(v).all() for v in (grid, target, response))):
        raise ValueError('invalid paired maps')
    negative, injected = response[:,0], response[:,1]
    # Diagonal uses the inaccessible counterfactual. All off-diagonal
    # subtractions pair an injection with an unrelated negative.
    def best(z):
        return np.where(z.max(-1)>0, z.argmax(-1), -1)
    blind = best(injected)
    paired = best(injected[:,None,:]-negative[None,:,:])
    near = np.linalg.norm(grid[None,:,:]-target[:,None,:],axis=-1) <= radius
    def hit(idx):
        return (idx>=0) & near[np.arange(n),idx]
    original = hit(blind)
    matrix = (paired>=0) & near[np.arange(n)[:,None],paired]
    matched = np.diag(matrix)
    delta = matched.astype(float)-original
    lower,upper = np.quantile(delta[draws].mean(1),[.025,.975])
    return dict(blind=int(original.sum()), matched=int(matched.sum()),
                other=float((matrix.sum()-matched.sum())/(n*(n-1))),
                gain=int((delta>0).sum()), loss=int((delta<0).sum()),
                change=float(delta.mean()), lower=float(lower), upper=float(upper))


def results(old, run, cfg):
    n = cfg['groups']
    draws = np.random.default_rng(cfg['seed']+3).integers(n,size=(cfg['bootstrap'],n))
    grid = np.array(old['grid'])
    for key,label in S.VIEWS:
        target = [r[key]['scene']['position'] for r in old['rows']]
        for arm in S.ARMS:
            groups = ([r[key]['scores'] for r in old['rows']] if arm=='original'
                      else [r[key][arm] for r in run['rows']])
            maps = [[s['ranking'] for s in g] for g in groups]
            yield label,S.TITLE[arm],contrast(grid,target,maps,cfg['localization'],draws)


def report():
    old,run,meta = S.replay()
    cfg = meta['long']
    lines = ['# Is the small halo changing the position map?', '',
             'Simulation-only diagnostic from `scripts/s3_position_contrast.py`. '
             'The matched comparison requires a second image of exactly the same galaxy, '
             'foreground lens and noise draws with the injected halo removed. '
             'That image is unavailable for an observed lens.', '',
             f"Each row uses the same {cfg['groups']} simulated injections. A guess counts if the largest "
             f"response is positive and within {cfg['localization']} arcsec. No alarm threshold is applied. "
             'The maps are the preliminary lens-projected responses before candidate refitting. '
             'These counts are not detections.', '',
             '| Galaxy light | Fit | Blind | Matched subtraction | Unrelated subtraction | Gained | Lost | Paired change in percentage points, 95% interval |',
             '|---|---|---:|---:|---:|---:|---:|---:|']
    for label,arm,v in results(old,run,cfg):
        lines.append(f"| {label} | {arm} | {v['blind']} | {v['matched']} | {v['other']:.1%} | "
                     f"{v['gain']} | {v['loss']} | {100*v['change']:+.1f} "
                     f"[{100*v['lower']:+.1f}, {100*v['upper']:+.1f}] |")
    lines += ['', 'Blind uses only the injection image. Matched subtracts its own negative score map. '
              'Unrelated uses the mean success fraction over all off-diagonal pairings. '
              'Those pairings share galaxies and are descriptive. Intervals resample galaxy IDs '
              'for matched minus blind. They are exploratory and unadjusted. '
              'The template gradients and nuisance fits vary across the pair, so subtraction '
              'includes changes in the fit as well as the physical response.', '',
              'Sharing noise draws can cancel noise that would remain in a real observation. '
              'A gain here would motivate learning to suppress background structure. '
              'It cannot determine a physical sensitivity limit or validate a deployable detector.',
              '', '[Actual alarm and recovery counts](P6_strength.md)','']
    return '\n'.join(lines)


if __name__=='__main__':
    print(report(),end='')
