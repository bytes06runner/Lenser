"""D-359. Compare the frozen projected score with the projected optimum."""
from pathlib import Path
import sys
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_projection_gap as G

D = G.D


def budget(crop,support,projected,actual):
    values = np.asarray([crop,support,projected,actual])
    if not np.isfinite(values).all() or np.any(values<=0) or np.any(values[1:]>values[:-1]*(1+1e-8)):
        raise ValueError('invalid squared separation budget')
    ratios = (values/values[0])**2
    out = np.r_[ratios[:3]-ratios[1:],ratios[3]]
    np.testing.assert_allclose(out.sum(),1.)
    return out


def read():
    plan,jobs,seed = G.inputs()
    doc = D.read_results(G.PATH)
    if not doc['results']['complete'] or D.B.D.archive(doc,G.__file__,seed)!=plan:
        raise ValueError('wrong archive')
    tol = plan['meta']['meta']['base']['config']['localization']
    for ((_,parent),row) in zip(jobs,doc['results']['rows'],strict=True):
        p, = parent['records']
        z, = row['records']
        if (any(row[k]!=parent[k] for k in ('galaxy','stream','digest')) or
                any(z[k]!=p[k] for k in ('site','index'))):
            raise ValueError('changed selection')
        fixed = p['values']
        j,s = z['arms']['joint'],z['arms']['source']
        for o in (j,s):
            np.testing.assert_allclose(o['actual'],o['sd'])
            np.testing.assert_allclose(np.square(o['sd']),2*np.array(o['margin']))
        d = np.array(p['distances'])
        gap = np.sum([fixed[k] for k in ('margin','smooth','noise')],axis=0)
        ids = dict(null=len(d),nearest=int(d.argmin()))
        far = np.flatnonzero(d>tol)
        if far.size:
            ids.update(peak=int(far[gap[far].argmin()]),weakest=int(far[np.argmin(np.array(fixed['crop'])[far])]))
        for name,i in ids.items():
            crop,support,actual = (fixed[k][i] for k in ('crop','support','actual'))
            b = budget(crop,support,j['actual'][i],actual)
            info = [s['actual'][i],j['actual'][i],actual]
            for o in (fixed,j):
                info.extend(o[k][i]/o['sd'][i] for k in ('smooth','noise'))
                info.append(sum(o[k][i] for k in ('margin','smooth','noise'))>0)
            yield name,(row['galaxy'],'AB'[row['stream']],p['site']),b,info


def main():
    rows = list(read())
    print('# Does subtraction or weighting limit physical separation?\n')
    print('D-359 · [Archive](../../results/p6/'+G.PATH.name+') · [Method](../research/P6_arc_response.md) · '
          '[Rival definitions](P6_arc_separation.md)\n')
    print('Mean fractions of squared full-crop linear separation. Rows reuse selected simulated crops. '
          'Projection compares the best linear separation on the used support with the optimum after '
          'joint subtraction. Weighting compares that optimum with the actual score. '
          'Center wins include the observed offsets. No estimated detection probabilities.\n')
    print('Rival | Omitted pixels | Joint projection | Weighting | Retained | Projection gap larger than weighting | Center wins fixed | Center wins reweighted')
    print('---|---:|---:|---:|---:|---:|---:|---:')
    for name in ('null','nearest','peak','weakest'):
        sub = [(b,v) for k,_,b,v in rows if k==name]
        if not sub:
            continue
        b,v = map(np.asarray,zip(*sub))
        print(name,*(f'{x:.6g}' for x in b.mean(0)),
              *(f'{int(q.sum())}/{len(q)}' for q in (b[:,1]>b[:,2],v[:,5],v[:,8])),sep=' | ')
    print('\n## Noise units by site\n')
    print('Source and joint are best linear separations after each subtraction. '
          'Smooth and noise are signed contributions, positive toward the known center. '
          'Distant rivals stay fixed to the earlier selection.\n')
    print('Galaxy | Stream | Site | Rival | Source | Joint | Actual | Fixed smooth | Fixed noise | Reweighted smooth | Reweighted noise')
    print('---|---|---:|---|---:|---:|---:|---:|---:|---:|---:')
    for k,key,_,v in rows:
        print(*key,k,*(f'{v[i]:.5g}' for i in (0,1,2,3,4,6,7)),sep=' | ')


if __name__=='__main__':
    main()
