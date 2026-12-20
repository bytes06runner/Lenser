"""D-355. Compare changed response maps at fixed development sites."""
from pathlib import Path
import sys
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_spline as S

D = S.D


def read():
    plan,jobs,seed = S.inputs()
    doc = D.read_results(S.PATH)
    if not doc['results']['complete'] or D.B.D.archive(doc,S.__file__,seed)!=plan:
        raise ValueError('different spline run')
    pairs = {}
    for (task,site,records),row in zip(jobs,doc['results']['rows'],strict=True):
        g,j,s,digest = (row[k] for k in ('galaxy','scene','stream','digest'))
        z, = row['records']
        if (g,j,s,digest,site)!=(task[1]['galaxy'],*task[2:5],z['site']):
            raise ValueError('wrong exposure')
        fine = records[-1]
        a = z['maps']['original']
        D.B.D.check(dict(terms=a['terms'],energy=a['energy'],power=z['power']),fine['diagnostics']['none'])
        D.B.D.check(S.F.evidence(np.asarray(a['scores'])),fine['arms']['none'])
        grid = np.asarray(fine['grid'])
        if set(z['maps'])!=set(S.ARMS) or (z['power']>0)!=bool(j):
            raise ValueError('incomplete maps or missing injection')
        for arm in z['maps'].values():
            scores = np.asarray(arm['scores'])
            if len(grid)!=len(scores) or not np.isfinite(scores).all():
                raise ValueError('invalid scores')
            np.testing.assert_allclose(np.sum(arm['terms'],axis=0)-.5*np.array(arm['energy']),
                                       scores,rtol=1e-7,atol=1e-7)
        pair = pairs.setdefault((g,s,site),{})
        if j in pair:
            raise ValueError('duplicate')
        pair[j] = z,grid,np.asarray(task[1]['position'])
    return pairs,plan['meta']['meta']['base']['config']['localization']


def compare(pair,k):
    (c,grid,xy),(i,b,pos) = pair[0],pair[1]
    np.testing.assert_array_equal(grid,b)
    np.testing.assert_array_equal(xy,pos)
    dist = np.linalg.norm(grid-xy,axis=1)
    j = dist.argmin()
    a,t = c['maps'][k],i['maps'][k]
    signal = t['terms'][1][j]
    error = 1+(t['energy'][j]-2*signal)/i['power']
    if error < -1e-8:
        raise ValueError('impossible negative error')
    w = np.argmax(t['scores'])
    return [max(a['scores']),error,dist[w],signal,t['scores'][j]-a['scores'][j],w==j]


def checks(x,y,near):
    return [x[:,0]<=y[:,0], x[near,1]<y[near,1], x[near,2]<y[near,2],
            x[near,3]>=y[near,3], x[near,4]>=y[near,4]]


def main():
    pairs,tol = read()
    near = np.array([np.linalg.norm(p[1][1][0]-p[1][2])<=tol for p in pairs.values()])
    if not near.any():
        raise ValueError('no eligible comparisons')
    table = {k:np.array([compare(p,k) for p in pairs.values()]) for k in S.ARMS}
    def frac(x):
        return f'{int(x.sum())}/{len(x)}'
    flags = {k:checks(table['cubic'],table[k],near) for k in ('original','linear')}
    passed = all(np.all(v) for group in flags.values() for v in group)
    print('# Can a smoother light basis locate the halo?\n')
    print('D-355 · [Archive](../../results/p6/'+S.PATH.name+') · [Method](../research/P6_arc_response.md)\n')
    print(f"Cubic screen **{'pass' if passed else 'fail'}**. Peak checks use all matched controls. "
          "Other comparisons use nearby injections at previously examined locations. "
          "A closer local peak does not count as a blind detection.\n")
    print('Cubic compared with | Control peak no higher | Lower error | Closer | Frozen preserved | Paired preserved')
    print('---|---:|---:|---:|---:|---:')
    for k,v in flags.items():
        print(k,*map(frac,v),sep=' | ')
    print('\nMethod | Median relative squared error | Median distance (arcsec) | Nearest trial wins')
    print('---|---:|---:|---:')
    for k,v in table.items():
        print(k,*(f'{x:.6g}' for x in np.median(v[near,1:3],axis=0)),frac(v[near,5]),sep=' | ')
    print('\n## Nearby injections by site\n')
    print('Galaxy | Stream | Site | Method | Control peak | Error | Distance (arcsec) | Fixed signal | Paired score change')
    print('---|---|---:|---|---:|---:|---:|---:|---:')
    for idx,(g,s,site) in enumerate(pairs):
        if near[idx]:
            for k,v in table.items():
                print(g,'AB'[s],site,k,*(f'{x:.6g}' for x in v[idx,:5]),sep=' | ')


if __name__=='__main__':
    main()
