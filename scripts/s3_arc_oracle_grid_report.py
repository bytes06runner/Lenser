"""D-357. Compare physical grid rankings, excluding the extra center from selection."""
import sys
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_oracle_grid as G

D = G.D
CASES = ('All terms','No direct noise','No smooth mismatch','Signal only')


def summarize(arm,d):
    m,s,n = np.asarray(arm['terms'])
    cost = .5*np.asarray(arm['energy'])
    scores = np.array([m+s+n,m+s,s+n,s])-cost
    if scores.shape!=(len(CASES),len(d)+1) or not np.isfinite(scores).all():
        raise ValueError('invalid maps')
    original = scores[:,:-1]
    winners = original.argmax(axis=1)
    if (np.sum(original==original.max(1,keepdims=True),axis=1)!=1).any():
        raise ValueError('tied grid winners')
    return dict(indices=winners,win=winners==d.argmin(),distance=d[winners],
                gap=scores[:,-1]-original.max(1),ideal=scores[-1,-1])


def read():
    plan,jobs,seed = G.inputs()
    doc = D.read_results(G.PATH)
    if not doc['results']['complete'] or D.B.D.archive(doc,G.__file__,seed)!=plan:
        raise ValueError('invalid producer')
    rows = {}
    for ((job,_),row) in zip(jobs,doc['results']['rows'],strict=True):
        task,site,records,j = job
        z, = row['records']
        d = np.linalg.norm(np.asarray(records[-1]['grid'])-task[1]['position'],axis=1)
        np.testing.assert_allclose(z['distances'],d)
        k = (row['galaxy'],row['stream'],z['site'])
        if (k in rows or (*k,row['digest'],z['index'])!=(task[1]['galaxy'],task[3],site,task[4],j)
                or j!=d.argmin() or set(z['arms'])!=set(G.ARMS)):
            raise ValueError('wrong pairing')
        values = {name:summarize(a,d) for name,a in z['arms'].items()}
        t = values['true_profile']
        np.testing.assert_allclose(t['ideal'],.5*z['arms']['true_profile']['power'],atol=1e-8)
        if t['gap'][-1]<-1e-8:
            raise ValueError('center failed the signal bound')
        rows[k] = d[j],values
    return rows


def main():
    rows = read()
    print('# Does the exact physical template win?\n')
    print('D-357 · [Archive](../../results/p6/'+G.PATH.name+') · [Design](../research/P6_arc_response.md)\n')
    print('Selected simulations. The supplied center is excluded from every grid ranking. '
          'Its score is checked separately against the best grid trial. '
          'Every arm uses the same fitted exterior, residual and metric. '
          'Removing direct noise leaves the fit noise dependent.\n')
    print('Template | Terms | Nearest grid wins | Median winner distance (arcsec) | Supplied center beats grid')
    print('---|---|---:|---:|---:')
    def count(x):
        return f'{sum(x)}/{len(x)}'
    for name in G.ARMS:
        arms = [v[name] for d,v in rows.values()]
        for i,case in enumerate(CASES):
            print(name,case,count([v['win'][i] for v in arms]),
                  f"{np.median([v['distance'][i] for v in arms]):.6g}",
                  count([v['gap'][i]>0 for v in arms]),sep=' | ')
    print('\n## Supplied light, rays and profile\n')
    print('Distances in arcseconds. Positive gap means the supplied center scores higher than the grid maximum.\n')
    print('Galaxy | Stream | Site | Nearest | All terms winner | Signal only winner | All terms gap | Signal only gap')
    print('---|---|---:|---:|---:|---:|---:|---:')
    for (g,s,p),(d,v) in rows.items():
        q = v['true_profile']
        print(g,'AB'[s],p,*(f'{a:.6g}' for a in (d,*q['distance'][[0,-1]],*q['gap'][[0,-1]])),sep=' | ')


if __name__=='__main__':
    main()
