"""D-398. Compare matched native and cubic fits on the archived development images."""
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_arc_source_terms as T
from scripts import s3_arc_source_crossfit as F, s3_arc_source_cubic as C

X, W, D = F.X, F.W, C.D
fmt, count, line = W.fmt, W.count, W.line
PIN = 'da2f7d47d430330b59dee89cadf6af47d9a8b01f'


def unit(pair,control,j,d,tol):
    v,c = (np.mean([m['scores'] for m in cells],axis=0) for cells in (pair,control))
    m = W.measure(v,d,j,tol)
    signal = np.mean([r['terms'][1] for r in pair],axis=0)
    m.update(F.T.outcome(v,c,j),direct=signal[j],paired=v[j]-c[j],control=c.max())
    return m


def records():
    _,seed,_ = X.S.R.J.load()
    rows = X.S.pinned(C,PIN,seed)
    anchors = X.S.pinned(C.A,C.X.PIN,seed)
    cfg = D.B.D.archive(D.read_results(C.PATH),C.__file__,seed)
    if cfg['anchor_sha256']!=D.file_sha256(C.A.PATH) or cfg['local_bases']!=list(C.ARMS):
        raise ValueError('changed inputs')
    locations = {r['label']:r for r in F.P.observations() if r['start']=='A'}
    pairs = {}
    for row,prior in zip(rows,anchors,strict=True):
        z, = row['records']
        old, = prior['records']
        if (any(row[k]!=prior[k] for k in ('galaxy','scene','digests')) or
                any(z[k]!=old[k] for k in ('site','identity','mean'))):
            raise ValueError('changed exposure or grid')
        label = f"{row['galaxy']}/{z['site']}"
        key = label,row['scene']
        if key in pairs or not np.all(np.array(z['errors'])<1e-6):
            raise ValueError('duplicate scene or derivative failure')
        for arm in C.ARMS:
            for tag,cell in zip(('AAA','BBB'),z['scores'][arm],strict=True):
                T.components(cell,row['scene'])
                if arm=='Native':
                    for field in ('terms','scores'):
                        np.testing.assert_allclose(cell[field],old['arms'][tag][field],rtol=1e-7,atol=1e-7)
        pairs[key] = z
    for label,r in locations.items():
        yes,no = (pairs.pop((label,i)) for i in (1,0))
        out = dict(label=label,near=r['near'],j=r['j'],tol=r['tol'],
                   err=max(yes['errors']+no['errors']))
        for arm in C.ARMS:
            pair,control = [z['scores'][arm] for z in (yes,no)]
            args = pair,control,r['j'],r['d'],r['tol']
            out[arm] = dict(Profile=F.assess(*args),Unit=unit(*args))
            for scene,items in [('injected',pair),('control',control)]:
                for k in ('smooth','observed'):
                    rms = np.array([v[k] for v in items])
                    if not np.isfinite(rms).all() or (rms<0).any():
                        raise ValueError('invalid errors')
                    out[arm][scene,k] = np.sqrt(np.mean(rms**2))
        yield out
    if pairs:
        raise ValueError('unmatched sites')


def report(rows):
    print('# D-398 · Cubic reconstruction and halo search\n')
    print('[Protocol](../research/P6_arc_source_cubic.md) · [Archive](../../results/p6/s3_arc_source_cubic_v1.json) · '
          '[Reference](P6_arc_source_crossfit.md)\n')
    print('Primary rule fits a common strength on the mean of two score functions. Unit keeps strength fixed. '
          'Clear requires a unique nearest win above zero and the matched no-halo maximum. '
          f"Inside requires a unique winner within {rows[0]['tol']} arcsec. "
          'Only the control veto uses every site. These are reused simulations.\n')
    line('Rule','Screen','Clear native','Clear cubic','Nearest native','Nearest cubic','Inside native',
         'Inside cubic','Lost inside','Raised controls','Weaker direct','Weaker paired')
    line('---','---',*(['---:']*10))
    for method in ('Profile','Unit'):
        data = [dict(near=r['near'],Native=r['Native'][method],Cross=r['Cubic'][method]) for r in rows]
        stats,passed = F.screen(data)
        line(method,'pass' if passed else 'fail',*map(count,stats))
    W.title('Reconstruction and nearest margin')
    print('Counts use strict improvement over native. The margin comparison uses nearby injected '
          'sites. Pixel errors include matched controls.\n')
    line('Lower smooth RMS','Lower observed RMS','Profile margin up','Unit margin up')
    line(*(['---:']*4))
    lower = [count([W.I.compare(r['Cubic'][s,k],r['Native'][s,k])=='-' for r in rows
                    for s in ('control','injected')]) for k in ('smooth','observed')]
    higher = [count([W.I.compare(r['Cubic'][m]['margin'],r['Native'][m]['margin'])=='+'
                     for r in rows if r['near']]) for m in ('Profile','Unit')]
    line(*lower,*higher)
    W.title('Prediction errors')
    print('Root mean square in detector counts over held pixels and both fits to the same mean. '
          'Smooth uses the simulated smooth image at the fitted operator. Observed includes noise '
          'and any injection. Derivative error is the largest relative directional residual '
          'across both exposures and both scenes at the site.\n')
    line('Site','Nearby','Scene','Native smooth','Cubic smooth','Native observed','Cubic observed','Derivative error')
    line('---','---','---',*(['---:']*5))
    for r in rows:
        for scene in ('control','injected'):
            line(r['label'],r['near'],scene,
                 *[fmt(r[a][scene,k]) for k in ('smooth','observed') for a in C.ARMS],fmt(r['err']))
    W.title('Full search')
    print('Margin compares the nearest to the strongest other trial. Gap compares it to the '
          'control maximum. Direct adds the injection projection back at fixed fit and recomputes '
          'the score. Paired compares the nearest against the same trial on its separately fitted '
          'control. Distance is undefined for ties.\n')
    line('Site','Nearby','Rule','Basis','Nearest','Winners','Arcsec','Margin','Control max','Gap','Direct','Paired')
    line('---','---','---','---',*(['---:']*8))
    for r in rows:
        for method in ('Profile','Unit'):
            for a in C.ARMS:
                m = r[a][method]
                line(r['label'],r['near'],method,a,r['j'],W.ids(m['winners']),
                     *[fmt(m[k]) for k in ('distance','margin','control','gap','direct','paired')])


if __name__=='__main__':
    report(list(records()))

