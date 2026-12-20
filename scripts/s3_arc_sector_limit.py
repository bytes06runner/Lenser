"""D-332. Is any fixed shrinkage possible? Validation oracle for diagnosis only."""
from pathlib import Path
import sys
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_sector_pairs_report as P


def bounds(base,align,power):
    a,b,c = np.asarray([base,align,power],dtype=float)
    if not np.isfinite([a,b,c]).all() or np.any(c<0) or np.any((c==0)&(b!=0)):
        raise ValueError('invalid quadratic')
    u = np.divide(b,c,out=np.zeros_like(b),where=c>0)
    w = np.clip(u,0.,1.)
    best = np.mean(a-2*w*b+w*w*c)
    endpoint = min(a.mean(),np.mean(a-2*b+c))
    if not c.mean()>0:
        return (0.,0.,endpoint,best)
    root = 2*b.sum()/c.sum()
    return max(0.,root-1),min(1.,root),endpoint,best


def main():
    data,_ = P.read()
    print('# Can a constant fraction of the self correction work?\n')
    print('D-332 · [D-328 restored controls](../../results/p6/s3_arc_sector_pairs_v1.json). '
          'Intervals are open. The oracle sees the validation errors separately for every '
          'window and metric. It cannot be used for prediction. Lower error is better.\n')
    print('Galaxy | Stream | Metric | Common fraction within group | Better endpoint MSE | Oracle MSE')
    print('---|---|---|---|---:|---:')
    intervals = []
    for (g,s),sites in data['restored'].items():
        if len({len(pair[0]['folds']) for pair in sites.values()})!=1:
            raise ValueError('unequal windows per site')
        stats = [f['stats'] for pair in sites.values() for f in pair[0]['folds']]
        for j,n in enumerate(('observed','conditional')):
            lo,hi,a,b = bounds([q['none']['mse'][j] for q in stats],
                               [q['self']['alignment'][j] for q in stats],
                               [q['self']['power'] for q in stats])
            intervals.append((lo,hi))
            interval = f'({lo:.7f}, {hi:.7f})' if hi>lo else 'empty'
            print(f"{g} | {'AB'[s]} | {n} | {interval} | {a:.7f} | {b:.7f}")
    lo,hi = max(x for x,_ in intervals),min(y for _,y in intervals)
    print('\nIntersection across all requirements is '+(f'({lo:.7f}, {hi:.7f}).' if hi>lo else 'empty.'))


if __name__=='__main__':
    main()
