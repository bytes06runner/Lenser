"""D-358. Report per-view contrasts on original targets, no new selection."""
from pathlib import Path
import sys
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_separation as S
D = S.D


def read():
    plan,jobs,seed = S.inputs()
    doc = D.read_results(S.PATH)
    if not doc['results']['complete'] or D.B.D.archive(doc,S.__file__,seed)!=plan:
        raise ValueError('wrong separation archive')
    tol = plan['meta']['meta']['base']['config']['localization']
    for ((_,parent),row) in zip(jobs,doc['results']['rows'],strict=True):
        p, = parent['records']
        z, = row['records']
        if (any(row[k]!=parent[k] for k in ('galaxy','stream','digest')) or
                any(z[k]!=p[k] for k in ('site','index','distances'))):
            raise ValueError('changed parent')
        a = {k:np.array(v) for k,v in z['values'].items()}
        d = np.array(p['distances'])
        if any(v.shape!=(len(d)+1,) or not np.isfinite(v).all() for v in a.values()):
            raise ValueError('incomplete rivals')
        np.testing.assert_allclose(a['actual']*a['sd'],2*a['margin'])
        if np.any(a['actual']>a['support']*(1+1e-8)) or np.any(a['support']>a['crop']*(1+1e-8)):
            raise ValueError('invalid separation')
        t = p['arms']['true_profile']
        observed = np.sum(t['terms'],axis=0)-.5*np.array(t['energy'])
        gap = a['margin']+a['noise']+a['smooth']
        np.testing.assert_allclose(gap,observed[-1]-np.r_[observed[:-1],0.],atol=1e-7,rtol=1e-7)
        far = np.flatnonzero(d>tol)
        ids = dict(null=len(d),nearest=int(d.argmin()))
        if len(far):
            ids.update(peak=int(far[observed[far].argmax()]),weakest=int(far[a['crop'][far].argmin()]))
        for name,i in ids.items():
            values = [a[k][i] for k in ('crop','target','support','actual')]
            values += [a[k][i]/a['sd'][i] for k in ('margin','smooth','noise')]
            yield name,(row['galaxy'],'AB'[row['stream']],p['site']),i,values


def main():
    rows = list(read())
    print('# How much spatial information does the target score use?\n')
    print('D-358 · [Archive](../../results/p6/'+S.PATH.name+') · [Derivation](../research/P6_arc_response.md)\n')
    print('Supplied light, geometry and profile. Separations are in noise standard deviations '
          'under the injected mean. Crop, target and support are best linear comparisons on '
          'those pixels. Support includes the exterior. Actual is the frozen projected filter. '
          'Its signal margin is half its separation. Signed smooth and noise terms add to that '
          'margin. Positive favors the physical center. These are diagnostics, not significances.\n')
    print('Null compares against no halo. Nearest uses the closest grid point. Peak uses the '
          'highest observed score beyond tolerance. Weakest uses the lowest crop separation '
          'beyond tolerance. Both distant rows are omitted if no such trial exists. '
          'Different sites can reuse the same crop.\n')
    print('Rival | Views | Median crop | Median target | Median support | Median actual | Median actual / crop | Center wins')
    print('---|---:|---:|---:|---:|---:|---:|---:')
    for name in ('null','nearest','peak','weakest'):
        q = np.array([v for k,_,_,v in rows if k==name])
        if len(q):
            print(name,len(q),*(f'{x:.5g}' for x in np.median(q[:,:4],axis=0)),
                  f'{np.median(q[:,3]/q[:,0]):.5g}',f'{sum(q[:,4:].sum(1)>0)}/{len(q)}',sep=' | ')
    print('\nGalaxy | Stream | Site | Rival | Grid index | Crop | Target | Support | Actual | Signal margin | Smooth | Noise')
    print('---|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:')
    for k,identity,i,v in rows:
        print(*identity,k,'—' if k=='null' else i,*(f'{x:.5g}' for x in v),sep=' | ')


if __name__=='__main__':
    main()
