"""Display the D-317 signed components and interactions on the locked disk selection."""
from pathlib import Path
import sys
import numpy as np
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_fixed as D


def records(plan,jobs,doc,producer,seed):
    if not doc['results']['complete'] or D.B.D.archive(doc,producer,seed)!=plan:
        raise ValueError('unexpected experiment')
    grid = np.array(plan['meta']['meta']['grid'])
    repeat = D.T.recurring(grid)
    base = plan['meta']['meta']['base']
    tol = base['config']['localization']
    for (task,ref),r in zip(jobs,doc['results']['rows'],strict=True):
        _,src,j,s,digest,sites = task
        gal = src['galaxy']
        if (gal,j,s,digest)!=(r['galaxy'],r['scene'],r['stream'],r['digest']):
            raise ValueError('wrong exposure')
        for site,old,z in zip(sites,ref['records'],r['records'],strict=True):
            if z['site']!=site or old['fit']!=z['fit']:
                raise ValueError('wrong site or lens')
            dist = np.linalg.norm(grid[site]-src['position'])
            group = 'repeat' if (gal,site) in repeat else ('near' if dist<=tol else 'other')
            if group=='repeat' and dist<=tol:
                raise ValueError('ambiguous group')
            yield (gal,site,j,s),group,z,old


def main():
    plan,jobs,seed = D.inputs()
    doc = D.read_results(D.PATH)
    base = plan['meta']['meta']['base']
    masses = [base['config']['scan']['mass']*f for f in [1.,base['fraction']]]
    selected = []
    rows = list(records(plan,jobs,doc,D.__file__,seed))
    for key,group,z,old in rows:
        terms = z['terms']
        np.testing.assert_allclose(terms['cut']['score'],old['directions'][0]['arms']['high']['scores'],atol=1.e-7)
        for arm,v in terms.items():
            np.testing.assert_allclose(np.sum([v[k] for k in ('smooth','signal','noise','cost')],axis=0),
                                       v['score'],atol=1.e-7)
            np.testing.assert_allclose(np.add(v['target_noise'],v['propagated_noise']),v['noise'],atol=1.e-6)
            if key[2]==0:
                np.testing.assert_allclose(v['signal'],0.)
        if group!='other':
            selected.append((key,group,z))
    print('# How do geometry and source light affect selected halo scores?\n')
    print(f'D-317 · [Archive](../../results/p6/{D.PATH.name}) · [Design](../research/P6_arc_fixed.md). '
          f'Replayed {len(rows)} D-307 disks. Showing {len(selected)} at recurrent or nearby sites. '
          f'Mass order {masses[0]:g}, {masses[1]:g} solar masses. '
          'The same galaxy, location and noise stream recur. A supplied mapping uses simulation truth.\n')
    print('## Observed signed contributions\n')
    print('Smooth includes all smooth prediction errors. Noise is split into direct target and propagated contributions. '
          'The fit itself depends on the noisy exposure. Cost is signed. No ranking across patches.\n')
    print('COSMOS | Site | Group | Stream | Scene | Mass | Smooth | Signal | Target noise | Propagated noise | Cost | Score')
    print('---|---:|---|---|---|---:|---:|---:|---:|---:|---:|---:')
    for (gal,site,j,s),group,z in selected:
        for i,m in enumerate(masses):
            vals = [z['terms']['cut'][k][i] for k in ('smooth','signal','target_noise','propagated_noise','cost','score')]
            print(f"{gal} | {site} | {group} | {'AB'[s]} | {D.B.U.W.KEYS[j]} | {m:g} | "+' | '.join(f'{v:+.5f}' for v in vals))
    print('\n## Control smooth contribution in the same direction\n')
    print('Cut replays the original. Fitted and supplied keep geometry fixed and refit brightness. '
          'Relaxed uses weaker source smoothing. Fine changes pixel integration. Padded adds border light. '
          'Projection uses the angular approximation to the supplied smooth lens on the padded grid.\n')
    print('COSMOS | Site | Stream | Mass | Cut | Fitted | Supplied | Fitted relaxed | Supplied relaxed | Fine | Padded | Projection | Supplied padded')
    print('---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:')
    for (gal,site,j,s),group,z in selected:
        if j: continue
        for i,m in enumerate(masses):
            vals = [z['terms'][k]['smooth'][i] for k in ('cut','fitted','truth','relaxed','supplied_relaxed','fine','padded','projection_padded','truth_padded')]
            print(f"{gal} | {site} | {'AB'[s]} | {m:g} | "+' | '.join(f'{v:+.5f}' for v in vals))
    print('\n## Smooth mapping contrast at padded sampling\n')
    print('Inferred minus supplied mapping on control patches. Known uses the simulated continuous source. '
          'Interaction is refitted minus known. SD is for the difference in refitted projections using the '
          'same noisy pixels, conditional on fixed operators. Mismatch is smooth whitened power per pixel.\n')
    print('COSMOS | Site | Stream | Mass | Known | Refitted | Interaction | SD | Fitted mismatch | Supplied mismatch | Projection outside bounds')
    print('---|---:|---|---:|---:|---:|---:|---:|---:|---:|---')
    for (gal,site,j,s),group,z in selected:
        if j: continue
        for i,m in enumerate(masses):
            vals = [z['contrast'][k][i] for k in ('known','refitted','interaction','paired_sd')]
            vals += [z['terms'][k]['mismatch'] for k in ('padded','truth_padded')]
            print(f"{gal} | {site} | {'AB'[s]} | {m:g} | "+' | '.join(f'{v:+.5f}' for v in vals)+f" | {z['projection']['outside']}")
    print('\nSimulation-only interventions. Conditional SD excludes changes to the fit. No calibration or independent recovery claim.')


if __name__=='__main__':
    main()
