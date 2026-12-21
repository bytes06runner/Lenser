"""D-396. Remove the direct injection term before fitting a common strength."""
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_arc_source_exchange as X

A, W = X.A, X.W
line, fmt, count = W.line, W.fmt, W.count


def replay(a,b):
    terms = np.array([a['terms'],b['terms']])
    if terms.ndim!=3 or terms.shape[1]!=4 or not np.isfinite(terms).all():
        raise ValueError('invalid terms')
    smooth,signal,noise,cost = terms.mean(axis=0)
    q = np.mean([a['scores'],b['scores']],axis=0)-cost
    np.testing.assert_allclose(q-signal,smooth+noise,atol=1e-8,rtol=1e-8)
    return A.profile(smooth+noise,-2*cost), A.profile(q,-2*cost)


def outcome(v,control,j):
    win,clear,gap = X.evaluate(v,control,j)
    others = [i for i in range(len(v)) if i!=j]
    rivals = W.peaks(v,others)
    return dict(win=win,clear=clear,gap=gap,margin=v[j]-v[others].max(),rivals=rivals)


def records():
    previous = {r['label']:r for r in X.records()}
    index = {label:j for label,near,j,bounds in A.H.records()}
    inputs = {}
    for row in A.S.D.read_results(A.S.Y.PATH)['results']['rows']:
        z, = row['records']
        label = f"{row['galaxy']}/{z['site']}"
        inputs[label,row['scene']] = {ot+c:v for ot,g in z['maps'].items() for c,v in g.items()}
    for label,r in previous.items():
        source,control = (inputs.pop((label,i)) for i in (1,0))
        rows = []
        for key,(win,clear,gap) in r['sym']['Common'].items():
            keys = (key,X.flip(key))
            zero,check = replay(*(control[k] for k in keys))
            np.testing.assert_allclose(zero,check,atol=1e-8,rtol=1e-8)
            off,on = [outcome(v,check,index[label]) for v in replay(*(source[k] for k in keys))]
            if (on['win'],on['clear'])!=(win,clear):
                raise ValueError('D-395 win mismatch')
            np.testing.assert_allclose(gap,on['gap'],atol=1e-8,rtol=1e-8)
            rows.append((key,off,on))
        yield label,r['near'],rows
    if inputs:
        raise ValueError('unmatched scene')


def report(sites):
    print('# D-396 · Direct signal and common-strength wins\n')
    print('[Plan](../research/P6_arc_source_transfer.md) · [Observed](P6_arc_source_exchange.md) · '
          '[Terms](../../results/p6/s3_arc_source_design_v1.json)\n')
    print('Off removes the direct injection term before fitting strength. On uses the measured mean. '
          'Both retain the same fitted reconstruction. Clear wins require a unique nearest winner '
          'above zero and the matched control maximum. Gained and lost count transitions from off '
          'to on. The pairs within a site share the same data.\n')
    line('Site','Nearby','Wins off','Wins on','Gained','Lost','Clear off','Clear on',
         'Clear gained','Clear lost','Margin up','Margin down')
    line('---','---',*(['---:']*10))
    for label,near,rows in sites:
        stats = []
        for f in ('win','clear'):
            a,b = [[r[i][f] for r in rows] for i in (1,2)]
            stats.extend([count(a),count(b),count([y and not x for x,y in zip(a,b,strict=True)]),
                          count([x and not y for x,y in zip(a,b,strict=True)])])
        signs = [W.I.compare(y['margin'],x['margin']) for _,x,y in rows]
        line(label,near,*stats,*[count([x==s for x in signs]) for s in ('+','-')])
    W.title('Nearby winners with the signal on')
    print('Margins compare the nearest trial to the best other trial in each condition. '
          'Gaps compare it to the strongest spot in the separately fitted control. '
          'Keys use D-395 order and imply the complementary fit.\n')
    line('Site',X.FIELDS,'Rivals off','Rivals on','Margin off','Margin on','Gap off','Gap on',
         'Win off','Clear off','Clear on')
    line('---','---',*(['---:']*9))
    for label,near,rows in sites:
        if near:
            for k,x,y in rows:
                if y['win']:
                    line(label,k,W.ids(x['rivals']),W.ids(y['rivals']),
                         *[fmt(v[f]) for f in ('margin','gap') for v in (x,y)],
                         x['win'],x['clear'],y['clear'])


if __name__=='__main__':
    report(list(records()))
