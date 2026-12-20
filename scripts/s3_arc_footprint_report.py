"""D-360. Locate the omitted contrast on the earlier fixed rivals."""
from pathlib import Path
import sys
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_footprint as G

D = G.D


def read():
    plan,jobs,seed = G.inputs()
    doc = D.read_results(G.PATH)
    if not doc['results']['complete'] or D.B.D.archive(doc,G.__file__,seed)!=plan:
        raise ValueError('invalid partition archive')
    tol = plan['meta']['meta']['base']['config']['localization']
    for ((_,parent),row) in zip(jobs,doc['results']['rows'],strict=True):
        p, = parent['records']
        z, = row['records']
        if (any(row[k]!=parent[k] for k in ('galaxy','stream','digest')) or
                any(z[k]!=p[k] for k in ('site','index'))):
            raise ValueError('changed selection')
        q,r = p['values'],z['regions']
        full = np.square(q['crop'])
        np.testing.assert_allclose(sum(np.asarray(v['total']) for v in r.values()),full)
        np.testing.assert_allclose(np.add(r['target']['total'],r['exterior']['total']),np.square(q['support']))
        for k,v in r.items():
            if not 0<=v['eligible']<=v['count'] or np.any(np.array(v['available'])>np.array(v['total'])+1e-8):
                raise ValueError('invalid subset')
            if k in ('target','opposite','sides') and v['eligible']!=v['count']:
                raise ValueError('held pixels overlap exterior')
        d = np.array(p['distances'])
        gap = np.sum([q[k] for k in ('margin','smooth','noise')],axis=0)
        ids = dict(null=len(d),nearest=int(d.argmin()))
        far = np.flatnonzero(d>tol)
        if far.size:
            ids.update(peak=int(far[gap[far].argmin()]),weakest=int(far[np.argmin(full[far])]))
        for name,i in ids.items():
            def shares(field):
                return {k:v[field][i]/full[i] for k,v in r.items()}
            total,eligible = shares('total'),shares('available')
            all_guards = sum(v for k,v in total.items() if k.endswith('_guard'))
            extra = sum(v for k,v in eligible.items() if k.endswith('_guard'))
            metrics = [total[k] for k in ('target','exterior','opposite','sides')]
            metrics.extend([all_guards,extra,extra+total['opposite']+total['sides']])
            yield name,(row['galaxy'],'AB'[row['stream']],p['site']),metrics,total


def main():
    rows = list(read())
    print('# Where is the unused physical contrast?\n')
    print('D-360 · [Archive](../../results/p6/'+G.PATH.name+') · [Method](../research/P6_arc_response.md) · '
          '[Rivals](P6_arc_separation.md)\n')
    print('Mean shares of squared full-crop linear separation before subtraction. '
          'Target through guards sum to one before rounding. Eligible guards are a subset of guards. '
          'Eligible extra combines them with the opposite and side sectors. Eligibility checks only '
          'the original exterior blur footprint. The supplied templates are simulation diagnostics.\n')
    print('Rival | Target | Exterior | Opposite | Sides | Guards | Eligible guards | Eligible extra')
    print('---|---:|---:|---:|---:|---:|---:|---:')
    for k in ('null','nearest','peak','weakest'):
        vals = [v for n,_,v,_ in rows if n==k]
        if vals:
            print(k,*(f'{v:.6g}' for v in np.mean(vals,axis=0)),sep=' | ')
    print('\n## Guard shares by site\n')
    print('Galaxy | Stream | Site | Rival | Target guard | Opposite guard | Side guard | Shared guard | Eligible extra')
    print('---|---|---:|---|---:|---:|---:|---:|---:')
    for n,key,v,r in rows:
        print(*key,n,*(f"{r[k+'_guard']:.6g}" for k in ('target','opposite','sides','shared')),
              f'{v[-1]:.6g}',sep=' | ')


if __name__=='__main__':
    main()
