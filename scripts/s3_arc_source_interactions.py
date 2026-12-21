"""D-389. Interactions in the conditional uncertainty of the reconstructed source."""
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_source_design_report as S

R, W, X = S.R, S.W, S.X
line, fmt = S.line,S.fmt


def factorial(v):
    """Peak, exterior weights in AA, AB, BA, BB order. Scaled finite differences."""
    a,b,c,d = v
    mean = (a+b+c+d)/4
    peak = (c+d-a-b)/2
    weight = (b+d-a-c)/2
    joint = d-c-b+a
    recovered = [mean+i*peak+j*weight+i*j*joint
                 for i in (-.5,.5) for j in (-.5,.5)]
    np.testing.assert_allclose(recovered,v,rtol=1e-8,atol=1e-8)
    return mean, np.stack([c-a,d-b,b-a,d-c,joint])


def changes(table):
    return np.stack([[np.stack([table[ot][m+'B'+pw+l]-table[ot][m+'A'+pw+l]
                               for pw in S.STATES])
                      for m,l in S.STATES] for ot in S.STATES])


def collapse(array):
    return S.average([S.average(v) for v in array])


def direction(values):
    signs = {W.I.compare(x,0.) for x in np.ravel(values)}
    if 'undefined' in signs:
        raise ValueError('nonfinite effect')
    if {'+','-'}<=signs:
        return 'reversal'
    return 'tie' if 'tie' in signs else next(iter(signs))


def metric(y, d, tol, scene):
    if not scene:
        return y.max()
    keep = d<=tol
    if not keep.any() or keep.all():
        return None
    return y[keep].max()-y[~keep].max()


def count_changes(scores,d,tol,scene):
    changed, better, worse, regional = [], [], [], []
    for ot in S.STATES:
        for m,l in S.STATES:
            for pw in S.STATES:
                a,b = [scores[ot][m+g+pw+l] for g in 'AB']
                changed.append(W.peaks(a,range(len(a)))!=W.peaks(b,range(len(b))))
                if scene:
                    i = int(np.argmin(d))
                    x,y = [W.I.rank(v,i,d)['rank'] for v in (a,b)]
                    better.append(y<x)
                    worse.append(y>x)
                left,right = [metric(v,d,tol,scene) for v in (a,b)]
                if left is not None:
                    regional.append(right-left)
    return (W.count(changed),W.count(better) if scene else 'N/A',W.count(worse) if scene else 'N/A',
            direction(regional) if regional else 'N/A')


def summary(v):
    """Directions at fixed outer context, after outer averaging and after inner averaging."""
    if v is None:
        return ['N/A']*5
    panel = v.reshape(-1,len(S.STATES))
    inner = [direction(line) for line in panel]
    return [direction(collapse(v)), direction(panel.mean(axis=1)), W.count([s=='reversal' for s in inner]),
            fmt(v.min()), fmt(v.max())]


def records():
    rows,tol = S.read(True)
    doc = S.D.read_results(S.Y.PATH)
    meta, _, previous = R.J.load()
    coords = {tuple(k[:2]):d for k,_,d,j,_ in previous if k[-1]==0}
    for (label,near,scene,rec), raw in zip(rows,doc['results']['rows'],strict=True):
        z, = raw['records']
        key = (raw['galaxy'],z['site'])
        if (label!=f'{key[0]}/{key[1]}' or (scene=='Injected')!=bool(raw['scene'])
                or meta['tolerance']!=tol):
            raise ValueError('mismatched geometry')
        d = coords[key]
        scores = rec['scores']
        delta = changes(scores)
        mu, effects = factorial(collapse(delta))
        np.testing.assert_allclose(mu,rec['effect'][0],rtol=1e-7,atol=1e-7)
        part = {ot:{code:np.asarray(v['terms']) for code,v in cells.items()}
                for ot,cells in z['maps'].items()}
        signed = changes(part)
        np.testing.assert_allclose(signed.sum(axis=-2),delta,rtol=1e-7,atol=2e-7)
        signed_mu,signed_interactions = factorial(collapse(signed))
        np.testing.assert_allclose(signed_mu,rec['signed'][:,0],rtol=1e-7,atol=1e-7)
        np.testing.assert_allclose(signed_interactions.sum(axis=1),effects,rtol=1e-7,atol=2e-7)
        local, variations = factorial(np.moveaxis(delta,2,0))
        np.testing.assert_allclose(collapse(local),mu,rtol=1e-7,atol=1e-7)
        for component, aggregate in zip(variations,effects,strict=True):
            np.testing.assert_allclose(collapse(component),aggregate,rtol=1e-7,atol=1e-7)
        n_large = W.count([mx>=value for mx,value in zip(R.rms(variations).max(0).flat,R.rms(local).flat)])
        region = None
        if rec['region'] is not None:
            region = changes({k:{c:metric(v,d,tol,raw['scene']) for c,v in values.items()}
                              for k,values in scores.items()})
            np.testing.assert_allclose(collapse(region).mean(),rec['region'][0],rtol=1e-7,atol=1e-7)
        pair = None
        if rec['gap'] is not None:
            a,b = rec['gap'][:2]
            pair = delta[...,b]-delta[...,a]
        yield dict(label=label,near=near,scene=scene,d=d,tol=tol,delta=delta,region=region,
                   pair=pair,terms=signed_mu,rec=rec,mu=mu,effects=effects,local_large=n_large)


def report(rows):
    print('# D-389 · Does the effect of changing geometry reverse?\n')
    print('[Design](../research/P6_arc_source_interactions.md) · [Parent](P6_arc_source_scale.md) · '
          '[Score archive](../../results/p6/s3_arc_source_design_v1.json)\n')
    print('Switch only the fitted ray map inside the conditional source covariance from A to B. '
          'Keep predictor, template, measurement and lens terms fixed within each context. '
          'These are repeated comparisons on the same development images. No alarm threshold.\n')
    print('## Nearby comparisons\n')
    print('Count sites with reversals across outer contexts after averaging peak and precision. '
          'The winner contrast requires distinct unique parent winners. For controls use peak in place of region.\n')
    line('Scene','Sites','Winner reversals','Region or peak reversals','Interaction at least as large as mean')
    line('---',*(['---:']*4))
    for kind in ('Injected','Control'):
        group = [r for r in rows if r['near'] and r['scene']==kind]
        def reversals(name):
            v = [summary(r[name])[1]=='reversal' for r in group if r[name] is not None]
            return W.count(v) if v else 'N/A'
        line(kind,len(group),reversals('pair'),reversals('region'),
             W.count([R.rms(r['effects']).max()>=R.rms(r['mu']) for r in group]))
    W.title('Mapping sensitivity at observed peak and precision settings')
    print('RMS over all unordered score contrasts after averaging signed effects over outer contexts. '
          'Peak and W are maximum RMS finite differences across the other input. Joint is the mixed '
          'difference. Local counts contexts where any interaction matches or exceeds the local mean RMS.\n')
    line('Site','Scene','Near','Mean','Peak','W','Joint','Local','Smooth','Signal','Noise','Penalty')
    line('---','---','---',*(['---:']*9))
    for r in rows:
        v = R.rms(r['effects'])
        line(r['label'],r['scene'],r['near'],fmt(R.rms(r['mu'])),fmt(v[:2].max()),fmt(v[2:4].max()),
             fmt(v[-1]),r['local_large'],*map(fmt,R.rms(r['terms'])))
    W.title('Signs of the geometry change')
    print('Pair is the B winner score minus A winner score. Region is the best inside minus best '
          'outside. Peak is the control maximum. Recompute maxima in every cell. Inner compares '
          'peak and W after outer averaging. Outer compares outer settings after inner averaging. '
          'Local counts outer settings with opposite signs across inner choices. Range includes '
          'all cells. N/A denotes an undefined pair or empty region.\n')
    line('Site','Scene','Quantity','Inner','Outer','Local','Min','Max')
    line('---','---','---','---','---','---:','---:','---:')
    for r in rows:
        for k,q in [('pair','Pair'),('region','Region' if r['scene']=='Injected' else 'Peak')]:
            line(r['label'],r['scene'],q,*summary(r[k]))
    W.title('All conditional switches')
    print('Changed counts winner-set changes. Better and worse compare the rank of the nearest '
          'trial. Direction compares regional gaps or control maxima across the full crossing.\n')
    line('Site','Scene','Changed','Better','Worse','Direction')
    line('---','---','---:','---:','---:','---')
    for r in rows:
        line(r['label'],r['scene'],*count_changes(r['rec']['scores'],r['d'],r['tol'],r['scene']=='Injected'))


if __name__=='__main__':
    report(list(records()))
