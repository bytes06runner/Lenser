"""Validate paired folds against D-327 and compare predictions on identical pixels."""
import sys
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_sector_pairs as M, s3_arc_sector_error_report as R

D = M.D
ARMS = ('shared','restored')


def read():
    plan,items,seed = M.inputs()
    doc = D.read_results(M.PATH)
    if not doc['results']['complete'] or D.B.D.archive(doc,M.__file__,seed)!=plan:
        raise ValueError('wrong experiment')
    D.B.setup(plan['meta'])
    data = {arm:{} for arm in ('four',*ARMS)}
    counts = {arm:[] for arm in ARMS}
    for ((task,ref),old),row in zip(items,doc['results']['rows'],strict=True):
        _,src,j,s,digest,sites = task
        g = src['galaxy']
        for record in (old,row):
            if (g,j,s,digest)!=tuple(record[k] for k in ('galaxy','scene','stream','digest')):
                raise ValueError('changed exposure')
        for p,base,prev,z in zip(sites,ref['records'],old['records'],row['records'],strict=True):
            if p!=prev['site'] or p!=z['site'] or prev['fit']['failed']:
                raise ValueError('bad reference')
            cfg = D.B.settings
            args = D.B.S.model,D.B.grid[p],cfg['widths'],cfg['axes']
            exterior = D.P.aperture(*args)[0]
            keep,regions,n = M.S.layout(*args)
            if (np.flatnonzero(exterior).tolist()!=base['masks'][0] or
                    n!=prev['available'] or prev['kept']!=keep.sum() or
                    [np.flatnonzero(q).tolist() for q in regions]!=[f['held'] for f in prev['folds']]):
                raise ValueError('geometry changed')
            pair = data['four'].setdefault((g,s),{}).setdefault(p,{})
            if j in pair:
                raise ValueError('duplicate')
            pair[j] = prev
            for arm in ARMS:
                folds = [None]*len(regions)
                for a,r in zip(range(2),z[arm],strict=True):
                    mask = keep if arm=='shared' else M.pair_layout(args[0],exterior,regions[a::2])
                    if r['fit']['failed'] or n!=r['available'] or r['kept']!=mask.sum():
                        raise ValueError('invalid fit')
                    if arm=='restored' or not a:
                        counts[arm].append([r['kept']/n,r['fit']['final']['lens_bound']])
                    for i,f in zip(range(a,4,2),r['folds'],strict=True):
                        R.check(f)
                        ref_fold = prev['folds'][i]
                        if f['held']!=ref_fold['held']:
                            raise ValueError('changed window')
                        if arm=='shared':
                            np.testing.assert_allclose(np.array(f['residual'])[:,:2],
                                                       np.array(ref_fold['residual'])[:,:2])
                        if not j:
                            np.testing.assert_allclose(f['direct'],0.)
                        folds[i] = f
                data[arm].setdefault((g,s),{}).setdefault(p,{})[j] = dict(folds=folds)
    return data,counts


def raw(sites):
    return np.mean([np.mean(np.square(f['residual']),axis=0)
                    for pair in sites.values() for f in pair[0]['folds']],axis=0)


def main():
    data,counts = read()
    print('# Does returning unused sectors improve prediction?\n')
    print(f'D-328 · [Archive](../../results/p6/{M.PATH.name}) · [Method](../research/P6_arc_sector_error.md) · '
          '[Original screen](P6_arc_sector_error.md). Same selected development windows. '
          'Four learns from all other windows. Shared uses only the opposite one with the original fit. '
          'Restored uses the opposite one and refits on the expanded exterior.\n')
    for arm,values in counts.items():
        f,b = np.array(values).T
        print(f'- {arm.capitalize()} retained {min(f):.1%} to {max(f):.1%} of the exterior. '
              f'{int(b.sum())}/{len(b)} fits reached a lens bound.')
    print('\n## Observed error across fits\n')
    groups = list(data['four'])
    errors = np.array([[raw(table[g]) for g in groups] for table in data.values()])
    if not np.isfinite(errors).all():
        raise ValueError('nonfinite raw error')
    print('Mean squared residual on control windows in counts squared, equal weight per window then site. '
          'Lower is better. Compare shared and restored to isolate the change in fit.\n')
    print('Galaxy | Stream | Shared none | Shared self | Four learned | Shared learned | '
          'Restored none | Restored self | Restored learned')
    print('---|---|---:|---:|---:|---:|---:|---:|---:')
    for i,(g,s) in enumerate(groups):
        print(f"{g} | {'AB'[s]} | "+R.fmt([*errors[1,i,:2],errors[0,i,2],errors[1,i,2],*errors[2,i]]))
    for i,name in enumerate(('four','shared')):
        print(f"\nRestored learned beats {name} learned in {(errors[2,:,2]<errors[i,:,2]).sum()}/{len(groups)} groups.")
    for arm in ARMS:
        summaries = [R.summary(data[arm][g]) for g in groups]
        m = np.array([q[0] for q in summaries])
        wins = (m[:,2]<m[:,:2].min(1)).sum(0)
        print(f'\n## {arm.capitalize()} transfer — {"pass" if R.transfer(m).all() else "fail"}\n')
        print(f'Whitened control error beats both references in {wins[0]}/{len(groups)} observed, '
              f'{wins[1]}/{len(groups)} conditional and {wins[2]}/{len(groups)} smooth comparisons. '
              'Compare within a fit only. The screen requires all observed and conditional wins.\n')
        print('Galaxy | Stream | Observed none | Self | Learned | Conditional none | Self | Learned | '
              'Smooth none | Self | Learned')
        print('---|---|---:|---:|---:|---:|---:|---:|---:|---:')
        for (g,s),e in zip(groups,m):
            print(f"{g} | {'AB'[s]} | "+R.fmt(e.T.ravel()))
        print('\nMean signed alignment on controls and normalized injection projections. '
              'Refits include the change of reconstruction. Weak reference signals can inflate ratios.\n')
        print('Galaxy | Stream | Observed | Conditional | Smooth | Frozen response | Energy ratio | '
              'Paired none | Paired self | Paired learned')
        print('---|---|---:|---:|---:|---:|---:|---:|---:|---:')
        for (g,s),(_,signed,_,_,ratio,energy,paired) in zip(groups,summaries):
            print(f"{g} | {'AB'[s]} | "+R.fmt([*signed,ratio,energy,*paired]))
    print('\nNo blind search or detection rates. Windows and repeated fits are dependent.')


if __name__=='__main__':
    main()
