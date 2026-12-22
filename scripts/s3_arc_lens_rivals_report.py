"""D-412. Trace lens transfer at the target, old rival and moving maximum."""
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_arc_positive_response_report as A

P, line, fmt, ratio, table = A.P, A.line, A.fmt, A.ratio, A.table
PAIRS = ('A', 'B')
METHODS = ('joint', 'signed')


def rivals(x, j):
    ids = [i for i in range(len(x)) if i != j]
    return P.V.W.peaks(x, ids), max(x[ids])


def labels(indices, n):
    return ', '.join('zero' if k == n else str(k) for k in indices)


def switch(full, direct, control, j):
    """Both rows follow the same trial order. Last appended column is the null."""
    if (full.ndim != 2 or full.shape[0]!=2 or full.shape[1]<2 or
            full.shape!=direct.shape or full.shape!=control.shape or
            not 0<=j<full.shape[1] or not np.isfinite([full,direct,control]).all()):
        raise ValueError('incompatible maps')
    n = full.shape[1]
    x, d, c = [np.pad(m, ((0,0),(0,1))) for m in (full,direct,control)]
    k, u = rivals(x[0],j)
    l, v = rivals(x[1],j)
    penalty = v-x[1,k].mean()
    reverse = u-x[0,l].mean()
    gaps = x[:,j]-[u,v]
    def at(m, ids):
        return (m[1,ids]-m[0,ids]).mean()
    terms = np.array([[at(m,ids) for m in (x,d,x-d,c)] for ids in ([j],k)])
    target, old = terms[:,0]
    move = gaps[1]-gaps[0]
    if min(penalty,reverse)<-1e-10:
        raise ValueError('negative switching penalty')
    np.testing.assert_allclose([target-old-penalty,
                                target-at(x,l)+reverse],move,rtol=1e-10,atol=1e-10)
    np.testing.assert_allclose(terms[:,1:3].sum(axis=1),terms[:,0],rtol=1e-10,atol=1e-10)
    return dict(old=labels(k,n),new=labels(l,n),terms=terms,gaps=gaps,
                penalty=penalty,reverse=reverse,move=move,peaks=c.max(axis=1))


def replay(row, pair):
    maps = [[A.score(fit[pair],m) for m in METHODS] for fit in row['fits']]
    control,full = [np.stack([v[0] for v in scene]) for scene in maps]
    direct = np.stack([v[1] for v in maps[1]])
    j = row['j']
    z = switch(full,direct,control,j)
    for i,m in enumerate(METHODS):
        ref = A.assess(row,pair,m)
        np.testing.assert_allclose([z['gaps'][i],z['peaks'][i]],[ref['gap'],ref['control']])
    z['scores'] = [A.R.evaluate(v,row['d'],row['inside']) for v in full]
    return z


def metrics(z):
    a,b = z['terms']
    return np.r_[a[0],b[0],z['penalty'],z['move'],abs(a[0]),abs(b[0]),z['reverse'],
                 abs(a[1]),abs(a[2]),abs(b[1]),abs(b[2]),abs(a[3]),abs(b[3]),
                 a[0]-b[0],a[3]-b[3],(a[0]-a[3])-(b[0]-b[3]),z['peaks'][1]-z['peaks'][0]]


def pooled(items):
    groups = {}
    for r,pairs in items:
        groups.setdefault(r['galaxy'],[]).append(np.mean([metrics(v) for v in pairs],axis=0))
    return np.mean([np.mean(values,axis=0) for values in groups.values()],axis=0)


def report(rows):
    data = {r['site']:[replay(r,pair) for pair in PAIRS] for r in rows}
    print('# D-412 · What moves when the lens response is removed?\n')
    print('[Protocol](../research/P6_arc_lens_rivals.md) · [D-411 input report](P6_arc_positive_response.md)\n')
    print('J uses the original signed joint template. S removes the lens adjustment in the '
          'template. The fitted lens geometry and scoring covariance stay fixed. Changes '
          'are S minus J. Targets come from the simulated positions after scoring.\n')
    table('Equal-galaxy comparison',
          'Average fresh pairs within each disk and disks within each galaxy. Margin change '
          'is target minus original rival minus switching penalty. Absolute movements '
          'show size and need not add. Reverse penalty uses the S rival on J.',
          ['Group','Omission','Target','Old rival','Penalty','Margin change',
           'Absolute target','Absolute old rival','Reverse penalty'])
    groups = []
    for group,sub in P.Q.strata(rows):
        for g in [None]+sorted({r['galaxy'] for r in sub}):
            items = [(r,data[r['site']]) for r in sub if r['galaxy']!=g]
            if items:
                z = pooled(items)
                groups.append((group,g or 'None',z))
                line(group,g or 'None',*(fmt(v) for v in z[:7]))
    table('Component movement',
          'Absolute changes at fixed points with the same averaging. Smooth includes the '
          'frozen residual reprojected by each filter. Control uses the paired no-halo '
          'map at those trial indices.',
          ['Group','Omission','Target direct','Target smooth','Rival direct','Rival smooth',
           'Target control','Rival control'])
    for group,g,z in groups:
        line(group,g,*(fmt(v) for v in z[7:13]))
    table('Matched controls at fixed locations',
          'Fixed gain compares the nearest position with its original J rival. '
          'Control applies that same contrast at the same indices. Paired gain subtracts '
          'the control change from the injection change. Peak change compares free clipped '
          'control maxima. All columns use equal galaxy weights.',
          ['Group','Omission','Fixed gain','Control','Paired gain','Peak change'])
    for group,g,z in groups:
        line(group,g,*(fmt(v) for v in z[13:]))
    table('Search safeguards',
          'Each ratio counts selected disks within one pair. Changed rival compares sets. To or from zero includes any changed set involving zero. '
          'Nearest and inside require a unique positive winner. The disks share galaxies.',
          ['Group','Pair','Margin better','Margin worse','Changed rival','Between locations','To or from zero','Higher control',
           'J nearest','S nearest','J inside','S inside'])
    for group,sub in P.Q.strata(rows):
        for i,name in enumerate(PAIRS):
            zz = [data[r['site']][i] for r in sub]
            line(group,name,ratio(P.V.compare(v['move'],0.)=='+' for v in zz),
                 ratio(P.V.compare(v['move'],0.)=='-' for v in zz),
                 ratio(v['old']!=v['new'] for v in zz),
                 ratio(v['old']!=v['new'] and 'zero' not in v['old']+v['new'] for v in zz),
                 ratio(v['old']!=v['new'] and 'zero' in v['old']+v['new'] for v in zz),
                 ratio(P.V.compare(*v['peaks'][::-1])=='+' for v in zz),
                 *(ratio(v['scores'][k][key] for v in zz)
                   for key in ('nearest','win') for k in (0,1)))
    table('Every margin',
          'Rivals exclude the nearest trial but include zero. Offsets in arcseconds refer '
          'to the overall leader. No unique positive peak gives N/A.',
          ['Site','Nearby','Pair','Target','J rival','S rival','J gap','S gap','Penalty','Reverse',
           'J offset','S offset','J control','S control'])
    for r in rows:
        for name,z in zip(PAIRS,data[r['site']],strict=True):
            line(r['site'],r['near'],name,r['j'],z['old'],z['new'],
                 *(fmt(v) for v in (*z['gaps'],z['penalty'],z['reverse'])),
                 *(A.R.value(v['offset']) for v in z['scores']),*(fmt(v) for v in z['peaks']))
    table('Fixed locations',
          'Changes are signed and refer to the target and the original J rival. '
          'A tie uses the mean over the tied set. Lift change subtracts the same control change.',
          ['Site','Pair','Location','Total','Direct','Smooth','Control','Lift change'])
    for r in rows:
        for name,z in zip(PAIRS,data[r['site']],strict=True):
            for label,v in zip(('Target','Original rival'),z['terms'],strict=True):
                line(r['site'],name,label,*(fmt(a) for a in v),fmt(v[0]-v[3]))


if __name__=='__main__':
    report(A.records())
