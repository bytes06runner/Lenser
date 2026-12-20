"""D-363. Compare ranking statistics while leaving the presence map untouched."""
from pathlib import Path
import sys
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_common_mode as M, s3_arc_eligible_report as P

D = M.D
REFERENCES = ('original','cubic','wide_cubic')


def attach(ref,profile,size):
    score = np.asarray(profile['scores'])
    energy = np.asarray(profile['energy'])
    terms = np.asarray(profile['terms'])
    if (score.shape!=(size,) or energy.shape!=(size,) or terms.shape!=(3,size)
            or not all(np.isfinite(x).all() for x in (score,energy,terms))):
        raise ValueError('invalid projected map')
    np.testing.assert_allclose(score,terms.sum(0)-.5*energy,atol=1e-7,rtol=1e-7)
    lo,hi = (np.array(ref['maps'][k]['energy']) for k in REFERENCES[1:])
    if (np.any(energy<lo-1e-7) or np.any(energy>hi+1e-7)
            or np.any(terms[1]**2>ref['wide']*energy+1e-7*(1+ref['wide']*energy))):
        raise ValueError('projection power')
    return {**ref,'maps':{**ref['maps'],'profile':profile}}


def read():
    plan,jobs,seed = M.inputs()
    doc = D.read_results(M.PATH)
    if not doc['results']['complete'] or D.B.D.archive(doc,M.__file__,seed)!=plan:
        raise ValueError('invalid producer')
    pairs = {}
    for ((((task,site,records),_),prev),row) in zip(jobs,doc['results']['rows'],strict=True):
        ref, = prev['records']
        z, = row['records']
        identity = (task[1]['galaxy'],*task[2:5])
        if (any(tuple(r[k] for k in ('galaxy','scene','stream','digest'))!=identity
                for r in (row,prev)) or z['site']!=site or ref['site']!=site):
            raise ValueError('record mismatch')
        key = row['galaxy'],row['stream'],site
        pair = pairs.setdefault(key,{})
        grid = np.asarray(records[-1]['grid'])
        xy = np.asarray(task[1]['position'])
        dist = np.linalg.norm(grid-xy,axis=1)
        if row['scene'] in pair or (dist==dist.min()).sum()!=1:
            raise ValueError('duplicate or ambiguous nearest')
        pair[row['scene']] = attach(ref,z['profile'],len(grid)),grid,xy
    return pairs,plan['meta']['meta']['base']['config']['localization']


def count(v):
    return f'{int(np.sum(v))}/{len(v)}'


def main():
    pairs,tol = read()
    near = np.array([np.linalg.norm(p[1][1][0]-p[1][2])<=tol for p in pairs.values()])
    if not near.any() or any(set(p)!={0,1} for p in pairs.values()):
        raise ValueError('invalid pairs')
    a = {k:np.array([P.values(p,k) for p in pairs.values()]) for k in (*REFERENCES,'profile')}
    flags = {k:P.checks(a['profile'],a[k],near) for k in REFERENCES}
    passed = all(np.all(t) for q in flags.values() for t in q)
    print('# Ranking after removing a shared pattern from the added pixels\n')
    print('D-363 · [Archive](../../results/p6/'+M.PATH.name+') · [Parent](P6_arc_eligible.md) · '
          '[Method](../research/P6_arc_response.md)\n')
    print(f"Location screen **{'pass' if passed else 'fail'}**. The presence map remains wide cubic. "
          "Control peaks refer to ranking scores on all control disks. Other columns use nearby "
          "injections only. Fixed is the signed halo term at the nearest trial. Paired subtracts "
          "the separately fitted control score there. Reused sites and streams. "
          f"{len(set(g for g,s,d in pairs))} galaxies across all disks, "
          f"{len({g for (g,s,d),hit in zip(pairs,near,strict=True) if hit})} with nearby trials. No blind detection rate.\n")
    print('Profile versus | Control no higher | Closer | Fixed preserved | Paired preserved')
    print('---|---:|---:|---:|---:')
    for k,v in flags.items():
        print(k,*map(count,v),sep=' | ')
    print('\nMethod | Median distance (arcsec) | Nearest wins | Inside tolerance')
    print('---|---:|---:|---:')
    for k,v in a.items():
        print(k,f'{np.median(v[near,1]):.6g}',count(v[near,4]),count(v[near,1]<=tol),sep=' | ')
    print('\nGalaxy | Stream | Site | Method | Control | Distance (arcsec) | Fixed | Paired')
    print('---|---|---:|---|---:|---:|---:|---:')
    for i,(g,s,site) in enumerate(pairs):
        if near[i]:
            for k in ('wide_cubic','profile'):
                print(g,'AB'[s],site,k,*(f'{x:.6g}' for x in a[k][i,:4]),sep=' | ')


if __name__=='__main__':
    main()
