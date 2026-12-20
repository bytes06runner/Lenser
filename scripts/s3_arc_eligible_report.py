"""D-361. Paired controls, signed transfer and distances in the extended aperture."""
from pathlib import Path
import sys
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_eligible as E
D = E.D


def read():
    plan,jobs,seed = E.inputs()
    doc = D.read_results(E.PATH)
    if not doc['results']['complete'] or D.B.D.archive(doc,E.__file__,seed)!=plan:
        raise ValueError('invalid producer')
    pairs = {}
    for (((task,site,records),prev),row) in zip(jobs,doc['results']['rows'],strict=True):
        z, = row['records']
        ref, = prev['records']
        if ((task[1]['galaxy'],*task[2:5])!=tuple(row[k] for k in ('galaxy','scene','stream','digest'))
                or z['site']!=site or site!=ref['site'] or set(z['maps'])!=set(E.ARMS)):
            raise ValueError('wrong record')
        for k in ('original','cubic'):
            D.B.D.check(z['maps'][k],ref['maps'][k])
        grid = np.asarray(records[-1]['grid'])
        for k in E.ARMS:
            m = z['maps'][k]
            if len(m['scores'])!=len(grid) or not np.isfinite(m['scores']).all():
                raise ValueError('wrong grid')
            np.testing.assert_allclose(np.sum(m['terms'],axis=0)-.5*np.array(m['energy']),
                                       m['scores'],rtol=1e-7,atol=1e-7)
        pair = pairs.setdefault((row['galaxy'],row['stream'],site),{})
        if row['scene'] in pair:
            raise ValueError('duplicate')
        pair[row['scene']] = z,grid,np.asarray(task[1]['position'])
    return pairs,plan['meta']['meta']['base']['config']['localization']


def values(pair,k):
    (c,grid,pos),(i,g,xy) = pair[0],pair[1]
    np.testing.assert_array_equal(grid,g)
    np.testing.assert_array_equal(pos,xy)
    for name in ('target_pixels','wide_pixels'):
        if c[name]!=i[name]:
            raise ValueError('unmatched areas')
    d = np.linalg.norm(grid-xy,axis=1)
    j = d.argmin()
    a = c['maps'][k]['scores']
    b = i['maps'][k]
    curve = np.asarray(b['scores'])
    if (curve==curve.max()).sum()!=1:
        raise ValueError('tied peak')
    return [max(a),d[curve.argmax()],b['terms'][1][j],curve[j]-a[j],int(curve.argmax()==j)]


def checks(x,y,near):
    return [x[:,0]<=y[:,0],x[near,1]<y[near,1],x[near,2]>=y[near,2],x[near,3]>=y[near,3]]


def main():
    pairs,tol = read()
    near = np.array([np.linalg.norm(p[1][1][0]-p[1][2])<=tol for p in pairs.values()])
    if not near.any():
        raise ValueError('no nearby disks')
    table = {k:np.array([values(p,k) for p in pairs.values()]) for k in E.ARMS}
    flags = {k:checks(table['wide_cubic'],v,near) for k,v in table.items() if k!='wide_cubic'}
    passed = all(np.all(t) for q in flags.values() for t in q)
    power = np.array([[p[1][0][k] for k in ('power','wide')] for p in pairs.values()])[near]
    def count(x):
        return f'{int(sum(x))}/{len(x)}'
    print('# Use every eligible pixel in a single score\n')
    print('D-361 · [Archive](../../results/p6/'+E.PATH.name+') · [Method](../research/P6_arc_response.md)\n')
    print(f"Enlarged cubic screen **{'pass' if passed else 'fail'}**. All control peaks checked. "
          "The remaining columns use only nearby injections. Fixed transfer is the signed signal "
          "term at the nearest trial. Paired transfer subtracts the control score there. "
          "The injected and control exposures are fit separately.\n")
    print('Enlarged cubic versus | Control no higher | Closer | Fixed preserved | Paired preserved')
    print('---|---:|---:|---:|---:')
    for k,v in flags.items():
        print(k,*map(count,v),sep=' | ')
    print('\nMethod | Median distance (arcsec) | Nearest wins | Inside tolerance')
    print('---|---:|---:|---:')
    for k,v in table.items():
        print(k,f'{np.median(v[near,1]):.6g}',count(v[near,4]),count(v[near,1]<=tol),sep=' | ')
    print(f'\nMedian enlarged / target projected signal power ratio {np.median(power[:,1]/power[:,0]):.6g}. '
          'Power can only increase for nested pixels. This is not a detection gain.\n')
    print('Galaxy | Stream | Site | Method | Control | Distance (arcsec) | Fixed | Paired')
    print('---|---|---:|---|---:|---:|---:|---:')
    for i,(g,s,site) in enumerate(pairs):
        if near[i]:
            for k,v in table.items():
                print(g,'AB'[s],site,k,*(f'{x:.6g}' for x in v[i,:4]),sep=' | ')


if __name__=='__main__':
    main()
