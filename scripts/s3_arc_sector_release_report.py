"""D-330. Reconcile every paired release with its archived endpoints."""
from pathlib import Path
import sys
import numpy as np
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_sector_release as M
from scripts.s3_arc_sector_error_report import fmt
D = M.D


def effects(z,key):
    base = z['shot']
    lens = z['lens'+key]-base
    light = z['light'+key]-base
    interaction = z['joint'+key]-base-lens-light
    return [lens,light,interaction]


def contrast(z):
    parts = np.array([z['mean'],z['shot']-z['mean'],*effects(z,'_fixed'),
                      z['joint']-z['joint_fixed'],z['independent']-z['joint']])
    np.testing.assert_allclose(parts.sum(axis=0),z['independent'],rtol=1.e-9,atol=1.e-6)
    return np.vstack([parts,z['independent']])


def read():
    plan,pairs,seed = M.inputs()
    doc = D.read_results(M.PATH)
    if not doc['results']['complete'] or D.B.D.archive(doc,M.__file__,seed)!=plan:
        raise ValueError('invalid archive')
    for pair,r in zip(pairs,doc['results']['rows'],strict=True):
        a,b = pair[0][2],pair[1][2]
        if ((r['galaxy'],r['stream'])!=(a['galaxy'],a['stream'])
                or r['digests']!=[a['digest'],b['digest']]):
            raise ValueError('wrong exposures')
        folds,bounds = [],[]
        for c,i,site in zip(a['records'],b['records'],r['records'],strict=True):
            if site['site']!=c['site'] or site['site']!=i['site']:
                raise ValueError('wrong site')
            for j,(u,v,q) in enumerate(zip(c['restored'],i['restored'],site['results'],strict=True)):
                for key in M.RELEASES:
                    if len(q['fits'][key])!=2 or any(t['status'] for t in q['fits'][key]):
                        raise ValueError('bad fit')
                bounds.append([t['lens_bound'] for t in q['fits']['joint']])
                for k,(x,y,w) in enumerate(zip(u['folds'],v['folds'],q['folds'],strict=True)):
                    if x['held']!=y['held'] or y['held']!=w['held']:
                        raise ValueError('wrong validation')
                    t = np.asarray(y['direct'])
                    z = {key:np.array(num) for key,num in w['scores'].items()}
                    if not np.isfinite(list(z.values())).all():
                        raise ValueError('nonfinite')
                    np.testing.assert_allclose(w['energy'],t@t)
                    np.testing.assert_allclose(z['independent'],t@(np.array(y['residual'])-x['residual']),
                                               rtol=1.e-7,atol=1.e-6)
                    folds.append((site['site'],j+2*k,w['energy'],z))
        total = {key:sum(f[-1][key] for f in folds) for key in folds[0][-1]}
        yield f"{r['galaxy']} | {'AB'[r['stream']]}",sum(f[2] for f in folds),total,folds,bounds


def main():
    rows = list(read())
    print('# Which changes move the paired response?\n')
    print(f'D-330 · [Archive](../../results/p6/{M.PATH.name}) · [Method](../research/P6_arc_sector_release.md). '
          'Every contribution uses the same D-328 injection direction per window. '
          'The columns from mean to remainder sum to the independent response.\n')
    for col,name in enumerate(['Uncorrected','Self','Learned']):
        print(f'## {name} · normalized by group energy\n')
        print('Galaxy | Stream | Energy | Mean | Shot change | Lens | Light | Interaction | Variance | Remainder | Independent')
        print('---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:')
        for label,e,z,_,_ in rows:
            print(label+' | '+fmt([e,*(contrast(z)[:,col]/e)]))
        print()
    print('## Learned · alternate order and bounds\n')
    print('Update predictive variance within each release. Bound counts are for joint warm fits.\n')
    print('Galaxy | Stream | Lens | Light | Interaction | Control bounds | Injection bounds | Pairs')
    print('---|---|---:|---:|---:|---:|---:|---:')
    for label,e,z,_,bounds in rows:
        c,i = np.sum(bounds,axis=0)
        print(label+' | '+fmt(np.array(effects(z,''))[:,2]/e)+f' | {c} | {i} | {len(bounds)}')
    print('\n## Learned · raw contributions in counts squared\n')
    print('Galaxy | Stream | Site | Sector | Energy | Mean | Shot change | Lens | Light | Interaction | Variance | Remainder | Independent')
    print('---|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:')
    for label,_,_,folds,_ in rows:
        for site,j,e,z in folds:
            print(f'{label} | {site} | {j} | '+fmt([e,*contrast(z)[:,2]]))


if __name__=='__main__':
    main()
