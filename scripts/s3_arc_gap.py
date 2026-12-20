"""D-324. Attribute the local winner's margin using the matched archive."""
from pathlib import Path
import sys
import numpy as np
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_neighborhood_report as R


def split(first,second):
    """Axis order: control/injected, target/joint/mixture, near/winner."""
    scores = np.stack([first,second])
    if scores.shape!=(2,3,2) or not np.isfinite(scores).all():
        raise ValueError('invalid paired margin')
    gaps = scores[:,:,1]-scores[:,:,0]
    target = gaps[:,0]
    exterior = gaps[:,1]-target
    ctrl = gaps[0,1]
    paired = gaps[1,1]-ctrl
    changes = [target[0],exterior[0],target[1]-target[0],exterior[1]-exterior[0]]
    np.testing.assert_allclose([sum(changes),ctrl+paired], gaps[1,1],atol=1.e-10)
    return [float(x) for x in [*changes,ctrl,paired,gaps[1,1],gaps[1,2]-gaps[1,1]]]


def analyze(rows,jobs,plan):
    grid = np.array(plan['meta']['meta']['grid'])
    positions = {task[1]['galaxy']:np.array(task[1]['position']) for task,_ in jobs}
    by = {r['key']:r for r in rows}
    out = []
    for (g,p,j,s),c in by.items():
        if j or c['group']!='near':
            continue
        i = by[g,p,1,s]
        ids = c['locations']
        np.testing.assert_array_equal(i['locations'],ids)
        dist = np.linalg.norm(grid[ids]-positions[g],axis=1)
        near = int(np.argmin(dist))
        def scores(z):
            return np.array([z['terms'][arm] for arm in ('base','joint_base','joint')])[:,:,1]
        first,second = scores(c),scores(i)
        win,old = np.argmax(second[1]),np.argmax(first[1])
        pair = [near,win]
        detail = split(first[:,pair],second[:,pair])
        out.append((g,p,s,ids[near],ids[win],dist[old]<=plan['radius'],dist[win]<=plan['radius'],*detail))
    if not out:
        raise ValueError('missing pairs')
    return out


def main():
    out = analyze(*R.checked_data())
    n = len(out)
    print('# How much of the local ranking was already present without an injection?\n')
    print('D-324 · [Archive](../../results/p6/s3_arc_neighborhood_v1.json) · '
          '[Nearest template check](P6_arc_proximity.md). Hold the injected joint_base winner and '
          'nearest position fixed in each disk. Positive margins favour that winner. Use the smaller mass.\n')
    print(f'The control already favoured that position over the nearest in {sum(r[-4]>0 for r in out)}/{n}. '
          f'The injection narrowed the margin in {sum(r[-3]<0 for r in out)}/{n}. '
          f'Adding the lens mixture narrowed the injected margin in {sum(r[-1]<0 for r in out)}/{n}.\n')
    print(f'The local winner was within the original radius in {sum(int(r[6]) for r in out)}/{n} '
          f'injected images and {sum(int(r[5]) for r in out)}/{n} controls. Each uses its own winner. '
          'Control distances refer to the paired injection coordinate. The disks were selected near that coordinate. '
          'There is no alarm threshold here. These counts cannot measure recovery.\n')
    print('Galaxy | Site | Stream | Nearest | Winner | Control in radius | Injected in radius | '
          'Control target | Control exterior | Paired target | Paired exterior | Control gap | '
          'Paired change | Injected gap | Lens mixture change')
    print('---|---:|---|---:|---:|---|---|---:|---:|---:|---:|---:|---:|---:|---:')
    for g,p,s,near,win,a,b,*vals in out:
        print(f"{g} | {p} | {'AB'[s]} | {near} | {win} | {a} | {b} | "+' | '.join(f'{x:+.6f}' for x in vals))
    print('\nControl target plus control exterior gives the control gap. Adding the paired changes gives '
          'the injected gap. Lens mixture change is a separate comparison. Shared control structure '
          'includes reconstruction error, noise and template penalties.')


if __name__=='__main__':
    main()
