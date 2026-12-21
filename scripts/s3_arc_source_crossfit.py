"""D-397. Screen a single symmetric assignment of paired fit components."""
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_arc_source_transfer as T

X, W, P = T.X, T.W, T.A.T.P
line, fmt, count = W.line, W.fmt, W.count
ARMS = {'Native':frozenset(), 'Cross':frozenset('TL')}


def key_for(exchange):
    if not exchange <= set(X.FIELDS):
        raise ValueError('unknown component')
    return ''.join('B' if f in exchange else 'A' for f in X.FIELDS)


def measured(pair):
    scores = np.stack([v['scores'] for v in pair])
    costs = np.stack([v['terms'][-1] for v in pair])
    return X.combine(scores,costs)[1][-1]


def assess(pair,control,j,d,tol):
    v,c = measured(pair),measured(control)
    for cells,ref in ((pair,v),(control,c)):
        np.testing.assert_array_equal(measured(cells[::-1]),ref)
    off,on = T.replay(*pair)
    np.testing.assert_allclose(v,on,rtol=1e-10,atol=1e-10)
    m = W.measure(v,d,j,tol)
    m.update(T.outcome(v,c,j),direct=v[j]-off[j],paired=v[j]-c[j],control=c.max())
    return m


def records():
    locations = {r['label']:r for r in P.observations() if r['start']=='A'}
    pairs = {}
    for row in X.S.D.read_results(X.S.Y.PATH)['results']['rows']:
        z, = row['records']
        pairs[f"{row['galaxy']}/{z['site']}",row['scene']] = {
            ot+c:v for ot,group in z['maps'].items() for c,v in group.items()}
    for label,near,previous in T.records():
        loc = locations.pop(label)
        if near != loc['near']:
            raise ValueError('changed subset')
        old = {k:v for k,_,v in previous}
        data,ctrl = (pairs.pop((label,i)) for i in (1,0))
        site = dict(label=label,near=near,j=loc['j'],tol=loc['tol'])
        for arm,exchange in ARMS.items():
            k = key_for(exchange)
            keys = [k,X.flip(k)]
            r = assess([data[t] for t in keys],[ctrl[t] for t in keys],
                       loc['j'],loc['d'],loc['tol'])
            for f in ('win','clear','rivals'):
                if r[f]!=old[k][f]:
                    raise ValueError('changed profile result')
            for f in ('margin','gap'):
                np.testing.assert_allclose(r[f],old[k][f],rtol=1e-10,atol=1e-10)
            site[arm] = r
        yield site
    if pairs or locations:
        raise ValueError('incomplete site list')


def screen(rows):
    nearby = [r for r in rows if r['near']]
    if not nearby:
        raise ValueError('no nearby sites')
    def changes(group,k,sign):
        return [W.I.compare(r['Cross'][k],r['Native'][k])==sign for r in group]
    outcomes = [[r[arm][k] for r in nearby] for k in ('clear','win','inside') for arm in ARMS]
    harms = [[r['Native']['inside'] and not r['Cross']['inside'] for r in nearby],
             changes(rows,'control','+'),changes(nearby,'direct','-'),changes(nearby,'paired','-')]
    passed = sum(outcomes[1])>sum(outcomes[0]) and not any(map(any,harms))
    return outcomes+harms, passed


def report(rows):
    stats,ok = screen(rows)
    print('# D-397 · Screening one symmetric assignment of fit components\n')
    print('[Protocol](../research/P6_arc_source_crossfit.md) · [Direct signal](P6_arc_source_transfer.md) · '
          '[Inputs](../../results/p6/s3_arc_source_design_v1.json)\n')
    print(f"Exploratory screen **{'pass' if ok else 'fail'}**. Both rules fit one strength after averaging "
          'the two orders. Cross exchanges the template and incremental lens covariance together. '
          'Clear requires a unique nearest win above zero and the corresponding control maximum. '
          f"Inside requires a unique peak within {rows[0]['tol']} arcsec. Only the control veto uses all sites.\n")
    line('Clear native','Clear cross','Nearest native','Nearest cross','Inside native','Inside cross',
         'Lost inside','Raised controls','Weaker direct','Weaker paired')
    line(*(['---:']*len(stats)))
    line(*map(count,stats))
    W.title('Per-site measurements')
    print('Distance is undefined for tied peaks. Margin compares nearest to strongest other trial. '
          'Gap compares nearest to the control maximum. Direct is the nearest score change on adding '
          'the simulated signal term before profiling. Paired compares the nearest score with the '
          'same trial in the separately fitted control. Full precision determines all comparisons.\n')
    line('Site','Nearby','Rule','Nearest','Winners','Arcsec','Margin','Control max','Gap','Direct','Paired')
    line('---','---','---',*(['---:']*8))
    for r in rows:
        for arm in ARMS:
            m = r[arm]
            line(r['label'],r['near'],arm,r['j'],W.ids(m['winners']),
                 *[fmt(m[k]) for k in ('distance','margin','control','gap','direct','paired')])


if __name__=='__main__':
    report(list(records()))
