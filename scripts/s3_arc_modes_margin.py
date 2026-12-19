"""D-300. Post hoc paired score, cutoff and localization changes without rescoring."""
from pathlib import Path
import sys
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_modes_report as R


def details(a,b,near,cuts):
    """Both maps in residual gain units. Evaluate location before alarm."""
    scores = np.stack([a,b])
    if (scores.shape!=(2,len(near)) or not np.isfinite(scores).all() or
            not near.any() or near.all()):
        raise ValueError('invalid maps or masks')
    maximum = scores.max(1)
    peak = scores.argmax(1)
    close = scores[:,near].max(1)
    distant = scores[:,~near].max(1)
    gap = close-distant
    excess = maximum-cuts
    fixed = scores[:,peak[0]]
    change = fixed[1]-fixed[0]
    reselect = maximum[1]-fixed[1]
    threshold = cuts[0]-cuts[1]
    np.testing.assert_allclose(excess[1]-excess[0],change+reselect+threshold,atol=1.e-9)
    return dict(peak=peak,nearby=near[peak],gap=gap,maximum=maximum,
                excess=excess,hit=(excess>0)&near[peak],change=change,
                reselect=reselect,threshold=threshold)


def report():
    cfg,plan,groups,records = R.read()
    grid = np.asarray(plan['meta']['grid'])
    keys = ['original','expanded']
    cuts = np.array([records['cal']['cuts'][k] for k in keys])
    print('# Did the added hit come from better localization?\n')
    print('D-300 · [Main comparison](P6_arc_modes.md) · [Error types](P6_arc_modes_diagnose.md). '
          'Post hoc accounting of every galaxy with a nearby winner under either model. '
          'No decisions or thresholds changed.\n')
    print('COSMOS | Same site | Original peak | Expanded peak | At old template | Reselection | Cut change | Original excess | Expanded excess')
    print('---|---|---:|---:|---:|---:|---:|---:|---:')
    details_list = []
    for row,z in zip(groups['eval'],records['eval']['rows'],strict=True):
        near = np.tile(np.linalg.norm(grid-row['position'],axis=1)<=cfg['localization'],2)
        d = details(*(z['fits'][1][k] for k in keys),near,cuts)
        details_list.append(d)
        if d['nearby'].any():
            j,k = d['peak']%len(grid)
            vals = [*d['maximum'],d['change'],d['reselect'],d['threshold'],*d['excess']]
            print(f"{row['galaxy']} | {'yes' if j==k else 'no'} | "+' | '.join(f'{v:+.4f}' for v in vals))
    print('\nExcess is the best score minus the method’s own cutoff. Its change adds the score '
          'change at the old mass and site, the gain from selecting a new winner, and the old '
          'cutoff minus the new one. This identity is descriptive. Each cutoff belongs to a '
          'different distribution of control scores.\n')
    gap = np.stack([d['gap'] for d in details_list])
    close = np.stack([d['nearby'] for d in details_list])
    hits = np.stack([d['hit'] for d in details_list])
    print(f"Across all {len(gap)} pairs the best nearby minus best distant gap increased on "
          f"{sum(gap[:,1]>gap[:,0])}. New nearby winners {sum(close[:,1]&~close[:,0])}, "
          f"lost nearby winners {sum(close[:,0]&~close[:,1])}. New hits at already nearby "
          f"locations {sum(hits[:,1]&~hits[:,0]&close[:,0])}.")


if __name__=='__main__':
    report()
