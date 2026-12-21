"""D-390. Single-coordinate reversals of the geometry response in the outer fit."""
from itertools import product
from pathlib import Path
import sys
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_source_interactions as I

W, R, S = I.W, I.R, I.S
NAMES = ('O','T','M','L')
CELLS = tuple(product((0,1),repeat=4))


def inspect(v):
    # C-order axes O,T,M,L follow the two lexicographic context keys.
    if v.shape[:2]!=(4,4) or not np.isfinite(v).all():
        raise ValueError('invalid context table')
    cube = v.reshape((2,)*4+v.shape[2:])
    signs = np.array([[np.prod([2*bit-1 for bit,keep in zip(cell,term) if keep])
                       for term in CELLS] for cell in CELLS])
    a = v.reshape(16,-1)
    coef = signs.T@a/len(a)
    np.testing.assert_allclose(signs@coef,a,rtol=1e-9,atol=1e-9)
    diffs,flips,ties = [],[],[]
    for i in range(4):
        x,y = np.moveaxis(cube,i,0)
        rms = np.sqrt(np.mean((y-x)**2))
        predicted = 2*np.sqrt(np.mean(np.sum(coef[np.array(CELLS)[:,i]==1]**2,axis=0)))
        np.testing.assert_allclose(rms,predicted,rtol=1e-9,atol=1e-9)
        diffs.append(rms)
        if v.ndim==2:
            outcomes = [I.direction([left,right]) for left,right in zip(x.flat,y.flat,strict=True)]
            flips.append(W.count([s=='reversal' for s in outcomes]))
            ties.append(W.count([s=='tie' for s in outcomes]))
    return diffs,flips,ties


def results(rows):
    for r in rows:
        v = r['delta'].mean(axis=2)
        np.testing.assert_allclose(I.collapse(v),r['mu'],rtol=1e-7,atol=1e-7)
        data = {'Grid':inspect(R.contrasts(v))}
        for name in ('region','pair'):
            if r[name] is None:
                data[name]=None
                continue
            z = r[name].mean(axis=2)
            if name=='region':
                expected = r['rec']['region'][0]
            else:
                x,y = r['rec']['gap'][:2]
                expected = r['mu'][y]-r['mu'][x]
            np.testing.assert_allclose(I.collapse(z),expected,rtol=1e-7,atol=1e-7)
            data[name] = inspect(z)
        yield r['label'],r['near'],r['scene'],data


def report(rows):
    print('# D-390 · Which setting reverses the effect of changing the ray map?\n')
    print('[Plan](../research/P6_arc_source_outer.md) · [Interactions](P6_arc_source_interactions.md) · '
          '[Archive](../../results/p6/s3_arc_source_design_v1.json)\n')
    print('O predicts held pixels, T is the raw halo pattern, M is fitted measurement variance '
          'and L is the incremental lens covariance including source coupling. '
          'Each edge exchanges one outer setting. The inner change is geometry B minus A, '
          'averaged over peak and exterior precision. Same development images throughout.\n')
    print('## Reversals of direction\n')
    print('Region compares best inside with best outside. Peak is the maximum on a control. '
          'Pair compares original B and A winners. Ties are counted separately. '
          'N/A means the region or pair is undefined. Edges share measurements.\n')
    line = W.line
    line('Site','Nearby','Scene','Readout',*NAMES,*['Tie '+k for k in NAMES])
    line('---','---','---','---',*(['---:']*8))
    for label,near,scene,data in rows:
        for k in ('region','pair'):
            name = 'Peak' if scene=='Control' and k=='region' else k.title()
            d = data[k]
            line(label,near,scene,name,*(['N/A']*8 if d is None else d[1]+d[2]))
    W.title('Size of the interaction')
    print('RMS of changes along edges. Grid uses all unordered location contrasts. '
          'Uniform over edges. The inherited nested weighting is checked separately.\n')
    line('Site','Nearby','Scene','Readout',*NAMES,'Largest')
    line('---','---','---','---',*(['---:']*4),'---')
    for label,near,scene,data in rows:
        for key,values in data.items():
            name = 'Peak' if scene=='Control' and key=='region' else key.title()
            if values is None:
                line(label,near,scene,name,*(['N/A']*5))
            else:
                rms = values[0]
                line(label,near,scene,name,*map(W.fmt,rms),R.leading(rms,NAMES))


if __name__=='__main__':
    report(list(results(I.records())))
