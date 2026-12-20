"""D-329. Signed matched changes from the unmodified development archive."""
from pathlib import Path
import sys
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_sector_pairs_report as P


def split(c,i):
    if c['held']!=i['held']:
        raise ValueError('pixel order')
    t = np.asarray(i['direct'])
    a,b = (np.asarray(x['residual']) for x in (c,i))
    if a.shape!=b.shape or a.shape!=(len(t),3) or len(t)!=len(c['held']):
        raise ValueError('dimensions')
    delta = b-a
    parts = np.column_stack([t,delta[:,0],np.diff(b,axis=1)-np.diff(a,axis=1),delta[:,2]])
    if not np.isfinite(parts).all():
        raise ValueError('nonfinite')
    np.testing.assert_allclose(parts[:,1:4].sum(1),parts[:,4],atol=1.e-9)
    return t@parts


def ratio(z):
    return z[-1]/z[0] if z[0]>0 else None


def show(z):
    v = ratio(z)
    return P.R.fmt(z)+' | '+('N/A' if v is None else f'{v:.7f}')


def main():
    data,_ = P.read()
    print('# Where does the paired change disappear?\n')
    print('D-329 · [D-328 archive](../../results/p6/s3_arc_sector_pairs_v1.json). '
          'Restored fits only. Inner products in counts squared, pooled before division. '
          'None + self increment + learning increment = learned. Signed increments include subtraction. '
          'Omission ranges remove one window or one site in turn, without refitting.\n')
    print('Galaxy | Stream | Energy | None | Self increment | Learning increment | Learned | Ratio | '
          'Omit window min | Max | Omit site min | Max')
    print('---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:')
    details = []
    for (g,s),sites in data['restored'].items():
        grid = np.array([[split(c,i) for c,i in zip(pair[0]['folds'],pair[1]['folds'],strict=True)]
                         for pair in sites.values()])
        total = grid.sum((0,1))
        np.testing.assert_allclose(np.cumsum(total[1:4])/total[0],P.R.summary(sites)[-1],atol=1.e-9)
        label = f"{g} | {'AB'[s]}"
        spans = []
        for arr in [grid.reshape(-1,grid.shape[-1]),grid.sum(1)]:
            omit = [ratio(total-z) for z in arr]
            spans.append('N/A | N/A' if None in omit else P.R.fmt([min(omit),max(omit)]))
        print(label+' | '+show(total)+' | '+' | '.join(spans))
        for site,rows in zip(sites,grid,strict=True):
            for j,z in enumerate(rows):
                details.append(f'{label} | {site} | {j} | '+show(z))
            details.append(f'{label} | {site} | all | '+show(rows.sum(0)))
    print('\n## Contributions by site and original sector index\n')
    print('Galaxy | Stream | Site | Sector | Energy | None | Self increment | Learning increment | Learned | Ratio')
    print('---|---|---|---|---:|---:|---:|---:|---:|---:')
    print(*details,sep='\n')


if __name__=='__main__':
    main()
